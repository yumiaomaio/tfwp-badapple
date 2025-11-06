# -*- coding: utf-8 -*-
"""
步骤二：将黑白帧的 .npy 数据压缩为可嵌入的 Python 代码格式。

功能：
1. 读取 `step1` 生成的 .npy 文件。
2. 将每一帧图像的每一列像素数据进行“位打包”，即将一列的黑白像素（如24个）
   压缩成一个整数。
3. 统计所有帧的所有列中，每个整数出现的频率。
4. 根据频率生成一个全局的“码本”（`global_map`），高频出现的整数排在前面。
5. 将每一帧的每一列的整数值，替换成它在码本中的索引。
6. 将码本和每一列的索引数据分别保存为 .py 文件，实现数据的高度压缩。
"""

import numpy as np
from pathlib import Path
from collections import Counter
from tqdm import tqdm

# 导入中央配置
from config import STEP2_CONFIG

def convert_and_pack_column(column_data, reverse_bits=False):
    """
    将一列 (H 个像素) 的二值数据按位打包成一个十进制整数。

    Args:
        column_data (np.array): 单列的像素数据 (H, 1)。
        reverse_bits (bool): 是否逆序处理列中的像素。

    Returns:
        int: 打包后的整数。
    
    约定:
    - 黑色 (0) -> 1 (前景/数据)
    - 白色 (255) -> 0 (背景)
    - 默认从上到下 (高位到低位) 进行打包。
    - 当 reverse_bits=True 时，从下到上 (高位到低位) 进行打包。
    """
    integer_value = 0
    # 如果逆序，则翻转迭代器
    data_iter = column_data[::-1] if reverse_bits else column_data

    for pixel_value in data_iter:
        integer_value <<= 1
        bit = 1 if pixel_value == 0 else 0
        integer_value |= bit

    return integer_value

def _format_list_to_py_literal(int_list, items_per_line=10):
    """将整数列表格式化为排版优美的 Python 列表字面量文本。"""
    if not int_list:
        return "[]"
    
    lines = []
    for i in range(0, len(int_list), items_per_line):
        chunk = int_list[i:i + items_per_line]
        lines.append("    " + ", ".join(str(v) for v in chunk) + ",")
        
    return "[\n" + "\n".join(lines) + "\n]"

def main():
    """主函数，执行帧数据到压缩代码的转换流程"""
    # --- 从配置中获取参数 ---
    input_dir = STEP2_CONFIG["input_dir"]
    npy_prefix = STEP2_CONFIG["npy_filename_prefix"]
    output_dir = STEP2_CONFIG["output_dir"]
    max_frames = STEP2_CONFIG["max_frames_to_process"]
    target_width = STEP2_CONFIG["target_width"]
    start_frame_offset = STEP2_CONFIG["start_frame_offset"]
    reverse_bits = STEP2_CONFIG["reverse_column_bits"]

    # --- 准备工作 ---
    print("\n--- 步骤 2: 开始将帧数据压缩为嵌入式代码 ---")
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # 1. 查找并加载 .npy 文件
    npy_files = sorted(Path(input_dir).glob(f"{npy_prefix}*.npy"))
    if not npy_files:
        print(f"❌ 错误: 在目录 {input_dir} 中未找到 .npy 文件。")
        print("请确保已成功运行步骤1。")
        return

    print(f"🔍 找到 {len(npy_files)} 个 .npy 文件，将按需加载。")

    frames_list = []
    loaded_frames_count = 0
    for npy_file in npy_files:
        if max_frames > 0 and loaded_frames_count >= max_frames:
            break
        try:
            arr = np.load(npy_file)
            frames_to_take = arr.shape[0]
            if max_frames > 0:
                frames_to_take = min(frames_to_take, max_frames - loaded_frames_count)
            
            frames_list.append(arr[:frames_to_take])
            loaded_frames_count += frames_to_take
        except Exception as e:
            print(f"⚠️ 警告: 加载 NPY 文件时出错: {npy_file} -> {e}")
            continue

    if not frames_list:
        print("❌ 错误: 未能加载任何有效的帧数据。")
        return

    all_frames = np.concatenate(frames_list, axis=0)
    num_frames, frame_height, frame_width = all_frames.shape
    print(f"✅ 成功加载 {num_frames} 帧数据 (H={frame_height}, W={frame_width})。")

    # 2. 应用起始帧偏移量
    if start_frame_offset >= num_frames:
        print(f"❌ 错误: 起始帧偏移量 {start_frame_offset} 超出总帧数 {num_frames}。")
        return
    
    processed_frames = all_frames[start_frame_offset:]
    num_frames = processed_frames.shape[0]
    print(f"✂️  应用偏移量后，将处理 {num_frames} 帧。")

    if target_width > frame_width:
        print(f"❌ 错误: 目标宽度 {target_width} 超出帧实际宽度 {frame_width}。")
        return

    # 3. 遍历所有帧和列，进行位打包，并暂存结果
    print("📦 正在对所有帧的每一列进行位打包...")
    col_packed_values = [[] for _ in range(target_width)]
    for frame_idx in tqdm(range(num_frames), desc="Packing columns"):
        frame = processed_frames[frame_idx, :, :]
        for col_idx in range(target_width):
            column_data = frame[:, col_idx]
            packed_integer = convert_and_pack_column(column_data, reverse_bits=reverse_bits)
            col_packed_values[col_idx].append(packed_integer)

    # 4. 构建全局码本 (Global Codebook)
    print("📊 正在统计频率并构建全局码本...")
    all_packed_integers = [val for col_list in col_packed_values for val in col_list]
    
    if not all_packed_integers:
        print("⚠️ 警告: 没有可供处理的数据。")
        global_codebook = []
        global_index_map = {}
    else:
        # 按频次降序，频次相同按数值升序，以保证码本稳定
        freq_counter = Counter(all_packed_integers)
        sorted_items = sorted(freq_counter.items(), key=lambda kv: (-kv[1], kv[0]))
        global_codebook = [val for val, freq in sorted_items]
        global_index_map = {val: idx for idx, val in enumerate(global_codebook)}

    # 5. 保存全局码本
    bit_order_note = "自下而上 (列内逆序)" if reverse_bits else "自上而下"
    global_map_content = f"""# 全局码本 (Global Codebook)
#
# 存储了所有帧的所有列中出现过的、经过位打包的整数值。
# 按出现频率由高到低排序，用于后续的数据压缩。
#
# 位约定： 0 (黑/前景) -> 1, 255 (白/背景) -> 0
# 列内位顺序：{bit_order_note}
# 帧的时间顺序保持原始顺序。
"""
    global_map_content += f"global_map = {_format_list_to_py_literal(global_codebook)}\n"
    
    global_map_path = Path(output_dir) / "global_map.py"
    with open(global_map_path, "w", encoding="utf-8") as f:
        f.write(global_map_content)
    print(f"💾 已保存全局码本到: {global_map_path}")

    # 6. 使用码本生成每一列的索引数据并保存
    print(f"✍️ 正在为 {target_width} 列生成索引数据文件...")
    for i in tqdm(range(target_width), desc="Generating column files"):
        packed_values = col_packed_values[i]
        # 将原始打包整数值替换为其在全局码本中的索引
        indices = [global_index_map[v] for v in packed_values] if packed_values else []
        
        file_content = f"""# 第 {i} 列的压缩数据
#
# `col_{i}_data` 列表存储了该列在每一帧的打包值的索引。
# 需要配合 `global_map.py` 文件来解码。
#
# 示例：要获取第 N 帧的第 i 列的原始打包值，使用 `global_map[col_{i}_data[N]]`。
"""
        file_content += f"col_{i}_data = {_format_list_to_py_literal(indices)}\n"
        
        output_path = Path(output_dir) / f"col_data_{i:02d}.py"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(file_content)

    print(f"\n✅ 步骤 2 完成！")
    print(f"   - {target_width} 个列数据文件已保存至: {output_dir}")

if __name__ == "__main__":
    main()
