import numpy as np

def load_npy_file(file_path):
    """
    加载NPY文件
    """
    try:
        data = np.load(file_path)
        return sorted(data.tolist())
    except Exception as e:
        print(f"加载文件 {file_path} 时出错: {e}")
        return []

def analyze_multiple_npy(files):
    """
    分析多个NPY文件的异同
    """
    # 加载所有数据
    datasets = {}
    for file in files:
        datasets[file] = load_npy_file(file)
        print(f"{file}: {len(datasets[file])} 帧")
    
    # 转换为集合
    sets = {file: set(data) for file, data in datasets.items()}
    
    # 基本统计
    print("\n" + "=" * 60)
    print("基本统计信息")
    print("=" * 60)
    for file, data in datasets.items():
        print(f"{file}: {len(data)} 帧 (唯一: {len(sets[file])})")
    
    # 交集分析
    print("\n" + "=" * 60)
    print("交集分析")
    print("=" * 60)
    
    # 所有文件的交集
    common_frames = set.intersection(*sets.values())
    print(f"所有文件共同的帧数: {len(common_frames)}")
    
    # 两两之间的交集
    files_list = list(files)
    for i in range(len(files_list)):
        for j in range(i+1, len(files_list)):
            file1, file2 = files_list[i], files_list[j]
            intersection = sets[file1].intersection(sets[file2])
            print(f"{file1} 和 {file2} 的交集: {len(intersection)} 帧")
    
    # 差异分析
    print("\n" + "=" * 60)
    print("差异分析")
    print("=" * 60)
    
    # 各文件独有的帧
    for file in files:
        # 计算该文件独有的帧（不在其他任何文件中）
        other_files_sets = [sets[f] for f in files if f != file]
        if other_files_sets:
            unique_to_this = sets[file].difference(*other_files_sets)
            print(f"{file} 独有的帧数: {len(unique_to_this)}")
    
    # 并集
    all_frames = set.union(*sets.values())
    print(f"\n所有文件的并集总数: {len(all_frames)}")
    
    # 相似度分析
    print("\n" + "=" * 60)
    print("相似度分析")
    print("=" * 60)
    
    for i in range(len(files_list)):
        for j in range(i+1, len(files_list)):
            file1, file2 = files_list[i], files_list[j]
            intersection = len(sets[file1].intersection(sets[file2]))
            union = len(sets[file1].union(sets[file2]))
            jaccard = intersection / union if union > 0 else 0
            print(f"{file1} 和 {file2} 的 Jaccard 相似度: {jaccard:.4f}")
    
    # 间隔模式分析
    print("\n" + "=" * 60)
    print("间隔模式分析")
    print("=" * 60)
    
    for file, data in datasets.items():
        if len(data) > 1:
            diffs = [data[i] - data[i-1] for i in range(1, len(data))]
            print(f"{file}:")
            print(f"  平均间隔: {np.mean(diffs):.2f}")
            print(f"  间隔标准差: {np.std(diffs):.2f}")
            print(f"  最小间隔: {min(diffs)}")
            print(f"  最大间隔: {max(diffs)}")
    
    # 数值范围分析
    print("\n" + "=" * 60)
    print("数值范围分析")
    print("=" * 60)
    
    for file, data in datasets.items():
        if len(data) > 0:
            print(f"{file}: {min(data)} ~ {max(data)}")
    
    return {
        'datasets': datasets,
        'sets': sets,
        'common_frames': common_frames,
        'all_frames': all_frames
    }

def main():
    files = [
        "detected_frames0.npy",
        "detected_frames1.npy", 
        "detected_frames3.npy"
    ]
    
    try:
        results = analyze_multiple_npy(files)
        print("\n✅ 多文件比较分析完成!")
    except Exception as e:
        print(f"❌ 分析过程中出现错误: {e}")

if __name__ == "__main__":
    main()