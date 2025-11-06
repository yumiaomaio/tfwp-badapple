# -*- coding: utf-8 -*-
"""
NPY帧列表分析工具

功能：
- 加载一个由 `step3` 生成的包含帧序号的 .npy 文件。
- 分析文件的基本统计信息（总帧数、唯一帧数、重复帧）。
- 分析帧序号的数值范围和间隔模式（平均间隔、最大/最小间隔）。
- 检测并报告异常大的间隔。
- 预览文件的开头和结尾数据。

使用方法：
python tools/analyze_npy_file.py [path_to_your_npy_file]
"""

import numpy as np
import argparse
from collections import Counter

def analyze_single_npy(file_path):
    """分析单个NPY文件。"""
    try:
        data = np.load(file_path)
        # 确保数据是排序的，这对于间隔分析至关重要
        data = sorted(data.tolist())
    except Exception as e:
        print(f"❌ 加载文件 {file_path} 时出错: {e}")
        return

    if not data:
        print(f"无法加载文件 {file_path} 或文件为空")
        return

    print(f"🔍 文件 '{file_path}' 分析结果:")
    print("=" * 60)
    print(f"总帧数: {len(data)}")

    # 去重统计
    unique_data = list(set(data))
    print(f"唯一帧数: {len(unique_data)}")
    if len(data) != len(unique_data):
        print(f"发现 {len(data) - len(unique_data)} 个重复帧")

    # 数值范围分析
    print(f"\n📈 数值范围:")
    print(f"  最小帧索引: {min(data)}")
    print(f"  最大帧索引: {max(data)}")

    # 间隔模式分析
    if len(data) > 1:
        diffs = [data[i] - data[i-1] for i in range(1, len(data))]
        mean_diff = np.mean(diffs)
        std_diff = np.std(diffs)
        print(f"\n📊 间隔模式分析:")
        print(f"  平均间隔: {mean_diff:.2f}")
        print(f"  间隔标准差: {std_diff:.2f}")
        print(f"  最小间隔: {min(diffs)}")
        print(f"  最大间隔: {max(diffs)}")

        # 查找异常间隔
        threshold = mean_diff + 2 * std_diff
        large_gaps = [(i, diff) for i, diff in enumerate(diffs) if diff > threshold]
        if large_gaps:
            print(f"\n❗ 检测到 {len(large_gaps)} 个异常大间隔 ( > {threshold:.2f} ):")
            for idx, (gap_idx, gap_size) in enumerate(large_gaps[:5]):
                print(f"  - 在帧 {data[gap_idx]} 和 {data[gap_idx+1]} 之间，间隔: {gap_size}")
                if idx >= 4 and len(large_gaps) > 5:
                    print(f"    ... 还有 {len(large_gaps) - 5} 个")
                    break

    # 显示预览
    print(f"\n📑 帧索引预览:")
    if len(data) <= 20:
        print(f"  所有帧: {data}")
    else:
        print(f"  前10帧: {data[:10]}")
        print(f"  后10帧: {data[-10:]}")

def main():
    parser = argparse.ArgumentParser(description="分析单个NPY帧列表文件。")
    parser.add_argument(
        "file_path",
        nargs='?',
        default="workspace/step3_detected_frame_indices.npy",
        help="要分析的 .npy 文件路径。默认为 config.py 中 step3 的输出文件。"
    )
    args = parser.parse_args()

    try:
        analyze_single_npy(args.file_path)
        print("\n✅ 文件分析完成!")
    except Exception as e:
        print(f"❌ 分析过程中出现错误: {e}")

if __name__ == "__main__":
    main()
