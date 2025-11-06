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

def analyze_single_npy(file_path):
    """
    分析单个NPY文件
    """
    # 加载数据
    data = load_npy_file(file_path)
    if not data:
        print(f"无法加载文件 {file_path} 或文件为空")
        return
    
    print(f"文件 {file_path} 分析结果:")
    print("=" * 60)
    print(f"总帧数: {len(data)}")
    
    # 去重统计
    unique_data = list(set(data))
    print(f"唯一帧数: {len(unique_data)}")
    
    if len(data) != len(unique_data):
        print(f"发现 {len(data) - len(unique_data)} 个重复帧")
    
    # 数值范围分析
    print(f"\n数值范围:")
    print(f"  最小帧索引: {min(data)}")
    print(f"  最大帧索引: {max(data)}")
    
    # 间隔模式分析
    if len(data) > 1:
        diffs = [data[i] - data[i-1] for i in range(1, len(data))]
        print(f"\n间隔模式分析:")
        print(f"  平均间隔: {np.mean(diffs):.2f}")
        print(f"  间隔标准差: {np.std(diffs):.2f}")
        print(f"  最小间隔: {min(diffs)}")
        print(f"  最大间隔: {max(diffs)}")
        
        # 查找异常间隔（大于平均间隔+2倍标准差的间隔）
        mean_diff = np.mean(diffs)
        std_diff = np.std(diffs)
        threshold = mean_diff + 2 * std_diff
        large_gaps = [(i, diff) for i, diff in enumerate(diffs) if diff > threshold]
        if large_gaps:
            print(f"\n检测到异常大间隔 ({len(large_gaps)} 个):")
            for idx, (gap_idx, gap_size) in enumerate(large_gaps[:5]):  # 只显示前5个
                print(f"  在帧 {data[gap_idx]} 和 {data[gap_idx+1]} 之间，间隔: {gap_size}")
                if idx >= 4 and len(large_gaps) > 5:
                    print(f"  ... 还有 {len(large_gaps) - 5} 个异常间隔")
                    break
    
    # 显示前10帧和后10帧
    print(f"\n帧索引预览:")
    if len(data) <= 20:
        print(f"  所有帧: {data}")
    else:
        print(f"  前10帧: {data[:10]}")
        print(f"  后10帧: {data[-10:]}")
    
    # 频次分析（检查是否有帧特别频繁出现）
    freq_dict = {}
    for frame in data:
        freq_dict[frame] = freq_dict.get(frame, 0) + 1
    
    max_freq = max(freq_dict.values())
    if max_freq > 1:
        frequent_frames = [frame for frame, freq in freq_dict.items() if freq == max_freq]
        print(f"\n出现频率最高的帧 (出现 {max_freq} 次):")
        print(f"  {frequent_frames[:10]}{'...' if len(frequent_frames) > 10 else ''}")
    
    return {
        'data': data,
        'unique_count': len(unique_data),
        'min_frame': min(data),
        'max_frame': max(data),
        'mean_gap': np.mean(diffs) if len(data) > 1 else 0,
        'std_gap': np.std(diffs) if len(data) > 1 else 0
    }

def main():
    file_path = "detected_frames5.npy"
    
    try:
        results = analyze_single_npy(file_path)
        print("\n✅ 文件分析完成!")
    except Exception as e:
        print(f"❌ 分析过程中出现错误: {e}")

if __name__ == "__main__":
    main()