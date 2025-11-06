import cv2
import numpy as np
import os

# 硬编码配置
VIDEO_PATH = R"C:\Downloads\yunb.mp4"
NPY_PATH = R"C:\Users\luokeke\PycharmProjects\badapple\detected_frames5.npy"
OUTPUT_DIR = R"C:\Users\luokeke\PycharmProjects\badapple\output_frames5"
START_INDEX = 30
END_INDEX = None  # None表示提取到最后一帧

def extract_frames():
    """
    从视频中提取指定范围的结果帧并保存为图片（使用硬编码配置）
    """
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 加载帧索引
    frame_indices = np.load(NPY_PATH)
    
    # 处理范围参数
    end_index = END_INDEX if END_INDEX is not None else len(frame_indices)
    
    # 确保索引在有效范围内
    start_index = max(0, START_INDEX)
    end_index = min(len(frame_indices), end_index)
    
    if start_index >= end_index:
        print("❌ 无效的范围参数")
        return
    
    # 显示将要提取的帧信息
    print(f"📄 总共有 {len(frame_indices)} 个目标帧")
    print(f"🔍 将提取从第 {start_index} 到第 {end_index-1} 个目标帧")
    print(f"📊 共计 {end_index - start_index} 帧")
    
    # 获取要提取的帧索引切片
    target_frames = frame_indices[start_index:end_index]
    
    # 打开视频文件
    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        raise IOError(f"无法打开视频: {VIDEO_PATH}")
    
    # 提取并保存每一帧
    success_count = 0
    for i, frame_number in enumerate(target_frames):
        # 跳转到指定帧
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        
        # 读取帧
        ret, frame = cap.read()
        if not ret:
            print(f"⚠️ 无法读取第 {frame_number} 帧")
            continue
        
        # 构造输出文件名
        output_filename = f"result_frame_{start_index + i:05d}_video_{frame_number:05d}.png"
        output_filepath = os.path.join(OUTPUT_DIR, output_filename)
        
        # 保存帧为图片
        cv2.imwrite(output_filepath, frame)
        print(f"✅ 已保存: {output_filename}")
        success_count += 1
    
    # 释放资源
    cap.release()
    
    print(f"\n🎉 完成! 成功提取并保存了 {success_count} 帧图片到 '{OUTPUT_DIR}'")


def main():
    try:
        extract_frames()
    except Exception as e:
        print(f"❌ 发生错误: {e}")


if __name__ == "__main__":
    main()