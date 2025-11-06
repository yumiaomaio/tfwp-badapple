# -*- coding: utf-8 -*-
"""
步骤三：同步游戏录屏，生成与原始视频匹配的帧序号列表。

功能：
1. 读取游戏录屏视频和一张手动截取的参考帧图片。
2. 监控录屏画面中的两个指定区域（区域A和区域B）。
3. 区域A是主要内容显示区，区域B是状态信号区。
4. 通过计算区域图像与参考帧对应区域的PSNR值来判断内容是否变化。
5. 结合区域A的色彩特征（可选），精确捕捉内容出现的帧。
6. 当区域B内容变化时，重置检测逻辑，允许再次捕捉区域A的变化。
7. 最终输出一个 .npy 文件，其中包含一系列帧序号，这些序号对应的是
   在游戏录屏中检测到内容变化时，应该显示的**原始视频**的帧。
"""

import cv2
import numpy as np
from tqdm import tqdm
import os

# 导入中央配置
from config import STEP3_CONFIG

def normalize_bbox(x1, y1, x2, y2):
    """确保边界框坐标是 (min_x, min_y, max_x, max_y) 格式。"""
    return min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)

def resize_to_long_side(img, long_side=200):
    """将图像按长边等比缩放到指定大小，用于加速比较。"""
    h, w = img.shape[:2]
    if h == 0 or w == 0:
        raise ValueError("无法缩放一个空图像区域。")
    scale = long_side / max(h, w)
    new_w, new_h = int(w * scale), int(h * scale)
    return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

def has_enough_hue_in_range(img_bgr, h_low, h_high, min_pixels):
    """检查BGR图像中指定HSV色调范围内的像素数量是否足够。"""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h_channel = hsv[:, :, 0]
    mask = (h_channel >= h_low) & (h_channel <= h_high)
    return np.count_nonzero(mask) >= min_pixels

def main():
    """主函数，执行同步流程"""
    # --- 从配置中获取参数 ---
    video_path = STEP3_CONFIG["game_recording_video"]
    ref_image_path = STEP3_CONFIG["reference_image"]
    output_npy = STEP3_CONFIG["output_npy_path"]
    regionA_coords = STEP3_CONFIG["region_a_coords"]
    regionB_coords = STEP3_CONFIG["region_b_coords"]
    psnr_threshold = STEP3_CONFIG["psnr_threshold"]
    long_side = STEP3_CONFIG["long_side_for_compare"]
    enable_hue_filter = STEP3_CONFIG["enable_hue_filter"]
    hue_low = STEP3_CONFIG["hue_low"]
    hue_high = STEP3_CONFIG["hue_high"]
    min_hue_pixels = STEP3_CONFIG["min_hue_pixels"]

    # --- 准备工作 ---
    print("\n--- 步骤 3: 开始同步游戏录屏以生成帧序号列表 ---")
    # 检查文件是否存在
    if not os.path.isfile(video_path):
        print(f"❌ 错误: 游戏录屏文件未找到 -> {video_path}")
        print("请检查 config.py 文件中的 STEP3_CONFIG['game_recording_video'] 配置项。")
        return
    if not os.path.isfile(ref_image_path):
        print(f"❌ 错误: 参考帧图片未找到 -> {ref_image_path}")
        print("请检查 config.py 文件中的 STEP3_CONFIG['reference_image'] 配置项。")
        return

    # 1. 加载参考图像并裁剪出A、B区域的参考部分
    ref_img = cv2.imread(ref_image_path)
    bboxA = normalize_bbox(*regionA_coords)
    bboxB = normalize_bbox(*regionB_coords)

    ref_A = ref_img[bboxA[1]:bboxA[3], bboxA[0]:bboxA[2]]
    ref_B = ref_img[bboxB[1]:bboxB[3], bboxB[0]:bboxB[2]]

    # 缩放参考区域以加速PSNR计算
    ref_A_resized = resize_to_long_side(ref_A, long_side)
    ref_B_resized = resize_to_long_side(ref_B, long_side)

    # 2. 打开录屏视频
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ 错误: 无法打开视频文件 -> {video_path}")
        return

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    pbar = tqdm(total=total_frames, desc="Syncing video", unit="frame")

    # --- 核心检测逻辑 ---
    can_record_A = True  # 锁，防止在B区域变化前重复记录A区域
    recorded_frames = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 从当前视频帧中裁剪出A和B区域
        cur_A = frame[bboxA[1]:bboxA[3], bboxA[0]:bboxA[2]]
        cur_B = frame[bboxB[1]:bboxB[3], bboxB[0]:bboxB[2]]

        psnr_A, psnr_B = float('inf'), float('inf')
        cur_A_resized = None

        # 3. 计算当前帧区域与参考帧区域的PSNR值
        if cur_A.size > 0 and cur_B.size > 0:
            try:
                cur_A_resized = resize_to_long_side(cur_A, long_side)
                cur_B_resized = resize_to_long_side(cur_B, long_side)
                psnr_A = cv2.PSNR(cur_A_resized, ref_A_resized)
                psnr_B = cv2.PSNR(cur_B_resized, ref_B_resized)
            except Exception:
                # 如果裁剪或缩放失败，则跳过此帧
                pass

        # 4. 应用检测逻辑
        # 首先检查B区域（重置条件）：当B区域内容变回参考状态时，解锁A区域的记录能力
        if psnr_B < psnr_threshold:
            can_record_A = True

        # 仅当A区域可记录时，才检查A区域
        if can_record_A and psnr_A < psnr_threshold and cur_A_resized is not None:
            # 检查色彩条件是否满足
            hue_condition_met = not enable_hue_filter or has_enough_hue_in_range(
                cur_A_resized, hue_low, hue_high, min_hue_pixels
            )
            
            if hue_condition_met:
                recorded_frames.append(frame_idx)
                can_record_A = False  # 锁定，直到B区域再次变化

        frame_idx += 1
        pbar.update(1)
        if recorded_frames:
            pbar.set_postfix({"Last detected frame": recorded_frames[-1]})

    # --- 收尾工作 ---
    pbar.close()
    cap.release()
    
    # 5. 保存结果
    np.save(output_npy, np.array(recorded_frames, dtype=np.int32))
    print(f"\n✅ 步骤 3 完成！")
    print(f"   - 检测到 {len(recorded_frames)} 个符合条件的目标帧。")
    print(f"   - 帧序号列表已保存至: {output_npy}")

if __name__ == "__main__":
    main()
