# -*- coding: utf-8 -*-
"""
步骤五：重命名帧文件，使其序号从0开始连续。

功能：
1. 读取 `step4` 生成的、包含稀疏编号的帧图片的目录。
2. 提取所有文件的原始帧号并进行排序。
3. 将文件按排序后的顺序重命名为 `前缀_000000.png`, `前缀_000001.png`...
4. 这是生成最终视频前的最后一步准备工作，确保 `ffmpeg` 能够正确地
   将图片序列合成为视频。
"""

import os
import re
from pathlib import Path
from tqdm import tqdm

# 导入中央配置
from config import STEP5_CONFIG

def main():
    """主函数，执行重命名流程"""
    # --- 从配置中获取参数 ---
    frames_dir = STEP5_CONFIG["frames_dir"]
    input_prefix = STEP5_CONFIG["input_prefix"]
    output_prefix = STEP5_CONFIG["output_prefix"]

    # --- 准备工作 ---
    print("\n--- 步骤 5: 开始将过滤后的帧重命名为连续序号 ---")
    frames_path = Path(frames_dir)
    
    if not frames_path.is_dir():
        print(f"❌ 错误: 帧目录不存在 -> {frames_dir}")
        print("请确保已成功运行步骤4。")
        return
        
    # 1. 查找所有符合命名规则的帧文件
    # 使用正则表达式匹配如 "frame_000123.png" 的文件名
    pattern = re.compile(rf"{re.escape(input_prefix)}_(\d+)\.png$")
    frame_files = []
    
    print("🔍 正在扫描帧文件...")
    for file in frames_path.glob("*.png"):
        match = pattern.match(file.name)
        if match:
            # 将 (原始帧号, 文件路径) 元组存入列表
            frame_num = int(match.group(1))
            frame_files.append((frame_num, file))
    
    if not frame_files:
        print("⚠️ 警告: 在目录中未找到匹配的帧文件。")
        return

    # 2. 按照原始帧号进行升序排序
    frame_files.sort(key=lambda x: x[0])
    
    print(f"找到了 {len(frame_files)} 个帧文件，开始重命名...")
    
    # 3. 重命名文件
    # 为了避免在原地重命名时出现文件名冲突（例如 a->b, c->a），
    # 我们需要一个临时方案。一个简单的方法是先重命名到一个临时名字，再改回最终名字。
    # 但更稳妥的方法是，如果新旧名字不同，就直接重命名。
    # 因为我们是按顺序重命名（0, 1, 2...），新名字永远不会与列表中还未处理的旧名字冲突。
    
    temp_files = []
    # 先全部重命名为临时名字，防止覆盖
    for index, (original_num, file_path) in enumerate(frame_files):
        temp_name = f"temp_rename_{index}.png"
        temp_path = frames_path / temp_name
        file_path.rename(temp_path)
        temp_files.append(temp_path)

    # 再从临时名字重命名为最终名字
    for index, temp_path in enumerate(tqdm(temp_files, desc="Renaming frames")):
        new_filename = f"{output_prefix}_{index:06d}.png"
        new_filepath = frames_path / new_filename
        temp_path.rename(new_filepath)
        
    print(f"\n✅ 步骤 5 完成！")
    print(f"   - {len(frame_files)} 个文件已在目录 {frames_dir} 中被重命名为连续序号。")

if __name__ == "__main__":
    main()
