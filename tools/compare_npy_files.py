# -*- coding: utf-8 -*-
"""
多个NPY帧列表比较工具

功能：
- 同时加载并分析多个 .npy 文件。
- 统计每个文件的基本信息（总帧数、唯一帧数）。
- 分析文件之间的交集、并集和差集。
- 计算两两文件之间的 Jaccard 相似度。

使用方法：
python tools/compare_npy_files.py [file1.npy] [file2.npy] [file3.npy] ...
"""
import numpy as np
import argparse
from itertools import combinations

def load_npy_file_as_set(file_path):
    """加载NPY文件并返回一个集合。"""
    try:
        data = np.load(file_path)
        return set(data.tolist())
    except Exception as e:
        print(f"❌ 加载文件 {file_path} 时出错: {e}")
        return None

def analyze_multiple_npy(files):
    """分析多个NPY文件的异同。"""
    if len(files) < 2:
        print("错误：请提供至少两个 .npy 文件用于比较。")
        return

    # 加载所有数据为集合
    sets = {}
    for file in files:
        dataset = load_npy_file_as_set(file)
        if dataset is not None:
            sets[file] = dataset

    if len(sets) < 2:
        print("未能成功加载足够的文件进行比较。")
        return

    files_list = list(sets.keys())

    # 基本统计
    print("🔍 基本统计信息")
    print("=" * 60)
    for file, data_set in sets.items():
        print(f"- {file}: {len(data_set)} 唯一帧")

    # 交集分析
    print("\n🔗 交集分析")
    print("=" * 60)
    all_intersection = set.intersection(*sets.values())
    print(f"所有文件共同的帧数: {len(all_intersection)}")

    for file1, file2 in combinations(files_list, 2):
        intersection = sets[file1].intersection(sets[file2])
        print(f"- '{os.path.basename(file1)}' 和 '{os.path.basename(file2)}' 的交集: {len(intersection)} 帧")

    # 差异分析
    print("\n⭕️ 差异分析 (每个文件独有的帧)")
    print("=" * 60)
    for file in files_list:
        other_sets = [sets[f] for f in files_list if f != file]
        unique_to_this = sets[file].difference(*other_sets)
        print(f"- '{os.path.basename(file)}' 独有的帧数: {len(unique_to_this)}")

    # 相似度分析
    print("\n📐 相似度分析 (Jaccard Similarity)")
    print("=" * 60)
    for file1, file2 in combinations(files_list, 2):
        intersection_len = len(sets[file1].intersection(sets[file2]))
        union_len = len(sets[file1].union(sets[file2]))
        jaccard = intersection_len / union_len if union_len > 0 else 0
        print(f"- '{os.path.basename(file1)}' vs '{os.path.basename(file2)}': {jaccard:.4f}")

    # 并集
    all_union = set.union(*sets.values())
    print("\n🌍 所有文件的并集总帧数: " + str(len(all_union)))


import os

def main():
    parser = argparse.ArgumentParser(description="比较多个NPY帧列表文件。")
    parser.add_argument(
        "file_paths",
        nargs='+',
        help="要比较的多个 .npy 文件的路径。"
    )
    args = parser.parse_args()

    try:
        analyze_multiple_npy(args.file_paths)
        print("\n✅ 多文件比较分析完成!")
    except Exception as e:
        print(f"❌ 分析过程中出现错误: {e}")

if __name__ == "__main__":
    main()
