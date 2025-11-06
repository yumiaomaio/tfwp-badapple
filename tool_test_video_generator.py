import cv2
import numpy as np
import os


def extract_frames_to_video(video_path, frame_indices_path, output_video_path, output_fps=15, codec='mp4v', target_height=1080):
    """
    从原视频中提取指定帧序号的帧，生成新视频。

    Args:
        video_path (str): 原始视频路径
        frame_indices_path (str): .npy 文件路径，包含要提取的帧索引（从0开始）
        output_video_path (str): 输出视频路径（如 'output.mp4'）
        output_fps (float): 输出视频帧率，默认 15
        codec (str): 视频编码器选择 ('mp4v', 'avc1', 'x264', 'mjpg', 'vp80', 'h264')
        target_height (int): 目标高度，默认1080，保持宽高比
    """
    # 1. 加载帧索引
    frame_indices = np.load(frame_indices_path)
    if len(frame_indices) == 0:
        print("⚠️ 无帧可提取，跳过生成。")
        return

    frame_indices = np.sort(frame_indices)  # 确保顺序（虽然你已按序记录）
    print(f"📄 将提取 {len(frame_indices)} 帧，目标帧率: {output_fps} FPS")

    # 2. 打开原视频
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise IOError(f"无法打开原视频: {video_path}")

    # 获取原视频属性
    orig_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    orig_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"📏 原视频分辨率: {orig_width}x{orig_height}")

    # 3. 计算目标分辨率（保持宽高比）
    if target_height and target_height != orig_height:
        aspect_ratio = orig_width / orig_height
        target_width = int(target_height * aspect_ratio)
        # 确保宽度是偶数（某些编码器要求）
        target_width = target_width if target_width % 2 == 0 else target_width + 1
        # 确保高度是偶数（某些编码器要求）
        target_height = target_height if target_height % 2 == 0 else target_height + 1
        print(f"📐 调整分辨率至: {target_width}x{target_height} (保持宽高比)")
    else:
        target_width = orig_width
        target_height = orig_height
        print(f"📐 使用原始分辨率: {target_width}x{target_height}")

    # 4. 设置视频写入器，根据系统和需求选择合适的编码器
    codecs = {
        'mp4v': cv2.VideoWriter_fourcc(*'mp4v'),  # 默认，兼容性好
        'xvid': cv2.VideoWriter_fourcc(*'XVID'),  # 较快的编码
        'mjpg': cv2.VideoWriter_fourcc(*'MJPG'),  # 最快但文件大
        'h264': cv2.VideoWriter_fourcc(*'H264'),  # 高压缩比
    }
    
    # 选择编码器，如果指定的编码器不可用则回退到mp4v
    fourcc = codecs.get(codec, codecs['mp4v'])
    print(f"🔤 使用编码器: {codec}")
    
    # 设置视频写入器参数以提高编码速度
    out = cv2.VideoWriter(output_video_path, fourcc, output_fps, (target_width, target_height))

    if not out.isOpened():
        # 如果首选编码器失败，回退到mp4v
        print(f"⚠️ 编码器 {codec} 不可用，回退到 mp4v")
        fourcc = codecs['mp4v']
        out = cv2.VideoWriter(output_video_path, fourcc, output_fps, (target_width, target_height))
        if not out.isOpened():
            raise RuntimeError("无法初始化视频写入器，请检查编码器或路径权限。")

    # 5. 按需读取帧（跳帧优化）
    current_idx = 0  # 当前处理到 frame_indices 的第几个
    target_frame = frame_indices[current_idx]

    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_count == target_frame:
            # 如果需要调整大小，则进行缩放
            if target_width != orig_width or target_height != orig_height:
                frame = cv2.resize(frame, (target_width, target_height), interpolation=cv2.INTER_AREA)
            
            out.write(frame)
            current_idx += 1
            if current_idx >= len(frame_indices):
                break
            target_frame = frame_indices[current_idx]

        frame_count += 1

    # 6. 释放资源
    cap.release()
    out.release()
    print(f"✅ 新视频已保存: {output_video_path}")
    print(f"  - 总帧数: {len(frame_indices)}")
    print(f"  - 时长: {len(frame_indices) / output_fps:.2f} 秒")
    print(f"  - 使用编码器: {codec}")
    print(f"  - 输出分辨率: {target_width}x{target_height}")


# ============ 使用示例 ============
if __name__ == "__main__":
    # 配置路径
    original_video = R"C:\Downloads\2025.mp4"  # 原视频
    frame_indices_file = "detected_frames.npy"  # 之前保存的帧索引
    output_video = "extracted_events.mp4"  # 输出视频

    # 执行提取 - 使用更快的MJPG编码器，并调整到1080p
    extract_frames_to_video(
        video_path=original_video,
        frame_indices_path=frame_indices_file,
        output_video_path=output_video,
        output_fps=15,      # 目标帧率
        codec='mjpg',       # 使用更快的编码器
        target_height=1080  # 调整到1080p高度
    )