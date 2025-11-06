# -*- coding: utf-8 -*-
"""
步骤一：将视频转换为标准化的黑白帧图像和 .npy 数据。

功能：
1. 读取指定的视频文件。
2. 将每一帧转换为灰度图。
3. 对灰度图进行二值化处理（可选择固定阈值或Otsu's自动阈值）。
4. 将二值化后的图像按固定宽度（如32px）进行缩放，高度等比缩放。
5. 将处理后的每一帧保存为 .png 图片。
6. 将处理后的帧数据分批打包成 .npy 文件，方便后续处理。
"""

import cv2
import numpy as np
import os
from pathlib import Path
from tqdm import tqdm

# 导入中央配置
from config import STEP1_CONFIG

def main():
    """主函数，执行视频到帧的处理流程"""
    # --- 从配置中获取参数 ---
    input_video = STEP1_CONFIG["input_video"]
    output_dir = STEP1_CONFIG["output_dir"]
    target_width = STEP1_CONFIG["target_width"]
    threshold = STEP1_CONFIG["threshold"]
    use_otsu = STEP1_CONFIG["use_otsu"]
    frames_per_npy = STEP1_CONFIG["frames_per_npy"]
    start_frame = STEP1_CONFIG["start_frame"]
    max_frames = STEP1_CONFIG["max_frames"]

    # --- 准备工作 ---
    print("--- 步骤 1: 开始将视频转换为黑白帧 ---")
    # 创建输出目录
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # 检查视频文件是否存在
    if not os.path.isfile(input_video):
        print(f"❌ 错误: 输入视频文件未找到 -> {input_video}")
        print("请检查 config.py 文件中的 STEP1_CONFIG['input_video'] 配置项。")
        return

    # 打开视频
    cap = cv2.VideoCapture(input_video)
    if not cap.isOpened():
        print(f"❌ 错误: 无法打开视频文件 -> {input_video}")
        return

    # 获取视频信息
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    orig_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    orig_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    print(f"📹 视频信息: {os.path.basename(input_video)}")
    print(f"   - 分辨率: {orig_width}x{orig_height}")
    print(f"   - 帧率: {fps:.2f} FPS")
    print(f"   - 总帧数: {total_frames}")

    # --- 帧处理循环 ---
    # 跳转到起始帧
    if start_frame > 0:
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    # 确定要处理的总帧数
    frames_to_process = total_frames - start_frame
    if max_frames > 0:
        frames_to_process = min(frames_to_process, max_frames)

    # 初始化进度条
    pbar = tqdm(total=frames_to_process, desc="Processing frames", unit="frame")

    saved_count = 0
    current_batch = []
    batch_index = 0

    while saved_count < frames_to_process:
        ret, frame = cap.read()
        if not ret:
            print("\n⚠️ 视频流读取完毕或发生错误。")
            break

        # 1. 转灰度
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 2. 二值化
        if use_otsu:
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        else:
            _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)

        # 3. 计算目标高度（保持宽高比）
        h, w = binary.shape
        if w == 0 or h == 0:
            # 如果帧为空（例如，全黑边被裁剪后），则跳过
            target_height = max(1, round(target_width * orig_height / orig_width))
            resized = np.full((target_height, target_width), 255, dtype=np.uint8)
        else:
            target_height = max(1, round(target_width * h / w))
            # 4. 最近邻插值缩放
            resized = cv2.resize(binary, (target_width, target_height), interpolation=cv2.INTER_NEAREST)

        # 5. 保存为 .png (可选，如果只需要.npy可以注释掉)
        # png_path = os.path.join(output_dir, f"frame_{saved_count:06d}.png")
        # cv2.imwrite(png_path, resized)

        # 6. 累积到当前批次 (用于 .npy)
        current_batch.append(resized)

        # 7. 每达到指定数量，保存一个 .npy 文件
        if len(current_batch) == frames_per_npy:
            npy_path = os.path.join(output_dir, f"frames_{batch_index:04d}.npy")
            batch_array = np.stack(current_batch, axis=0)
            np.save(npy_path, batch_array)
            # print(f"💾 Saved batch: {npy_path} (shape={batch_array.shape})")
            current_batch = []
            batch_index += 1

        saved_count += 1
        pbar.update(1)

    # ---收尾工作 ---
    # 保存最后一批不足数量的帧
    if current_batch:
        npy_path = os.path.join(output_dir, f"frames_{batch_index:04d}.npy")
        batch_array = np.stack(current_batch, axis=0)
        np.save(npy_path, batch_array)
        # print(f"💾 Saved final batch: {npy_path} (shape={batch_array.shape})")

    pbar.close()
    cap.release()
    print(f"\n✅ 步骤 1 完成！")
    print(f"   - 总共处理并保存了 {saved_count} 帧。")
    print(f"   - 输出目录: {output_dir}")

if __name__ == "__main__":
    main()
