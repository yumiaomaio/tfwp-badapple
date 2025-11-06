# -*- coding: utf-8 -*-

"""
================================================================================
项目中央配置文件
================================================================================
说明：
- 请在使用前根据您的实际情况修改此文件中的路径和参数。
- 所有路径建议使用绝对路径，以避免潜在的相对路径问题。
- 路径分隔符在Windows上建议使用'/'或'\\'，例如 'C:/path/to/file' 或 'C:\\path\\to\\file'。
"""

import os

# --- 全局设置 ---
# 项目根目录 (通常不需要修改)
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


# ==============================================================================
# 工作流步骤配置
# ==============================================================================

# --- Step 1: 视频 -> 标准化黑白帧 ---
# 对应脚本: step1_process_video_to_frames.py
STEP1_CONFIG = {
    # 输入的原始视频，推荐为高分辨率、高帧率的 "Bad Apple!!" 视频
    "input_video": r"C:/path/to/your/original_bad_apple.mp4",
    # 处理后帧的输出目录
    "output_dir": os.path.join(PROJECT_DIR, "workspace/step1_bw_frames"),
    # 目标宽度（像素），高度将根据原始视频宽高比自动计算
    "target_width": 32,
    # 二值化阈值 (0-255)。如果 use_otsu 为 True，此项无效。
    "threshold": 127,
    # 是否使用 Otsu's 方法自动确定最佳阈值
    "use_otsu": False,
    # 每个 .npy 文件包含的帧数（用于分批处理）
    "frames_per_npy": 1000,
    # 从视频的第几帧开始处理
    "start_frame": 0,
    # 总共处理多少帧 (-1 表示处理到视频结束)
    "max_frames": -1,
}

# --- Step 2: 帧数据 -> 压缩为可嵌入代码 ---
# 对应脚本: step2_frames_to_compressed_data.py
STEP2_CONFIG = {
    # 输入目录，应与 STEP1_CONFIG["output_dir"] 一致
    "input_dir": STEP1_CONFIG["output_dir"],
    # .npy 文件的前缀
    "npy_filename_prefix": "frames_",
    # 输出的 Python 字面量 (.py) 文件目录
    "output_dir": os.path.join(PROJECT_DIR, "workspace/step2_compressed_data"),
    # 处理的最大帧数（用于测试，<=0 表示全部）
    "max_frames_to_process": 7000,
    # 目标宽度，应与 STEP1_CONFIG["target_width"] 一致
    "target_width": STEP1_CONFIG["target_width"],
    # 从第几帧开始处理（相对于 .npy 文件中的数据）
    "start_frame_offset": 30,
    # 是否按列内像素逆序打包位 (False: 自上而下；True: 自下而上)
    "reverse_column_bits": True,
}

# --- Step 3: 同步游戏录屏 -> 获取帧序号列表 ---
# 对应脚本: step3_sync_game_recording.py
STEP3_CONFIG = {
    # 游戏录屏文件路径
    "game_recording_video": r"C:/path/to/your/game_recording.mp4",
    # 用于识别区域的参考帧图片（需要手动从录屏中截取一张清晰的图片）
    "reference_image": r"C:/path/to/your/reference_screenshot.jpg",
    # 输出的 .npy 文件路径，其中包含与游戏画面同步的原始视频帧序号
    "output_npy_path": os.path.join(PROJECT_DIR, "workspace/step3_detected_frame_indices.npy"),
    
    # --- 区域与检测参数 ---
    # 区域A：主要内容显示区 (左上x, 左上y, 右下x, 右下y)
    "region_a_coords": (750, 1800, 3440, 2160),
    # 区域B：用于重置检测逻辑的信号区 (左上x, 左上y, 右下x, 右下y)
    "region_b_coords": (1450, 25, 3040, 210),
    # PSNR 阈值，低于此值表示图像内容发生变化
    "psnr_threshold": 30.0,
    # 图像缩放后的长边大小，用于加速比较
    "long_side_for_compare": 200,
    # --- 色彩过滤 (仅对区域A生效) ---
    # 是否启用色彩过滤
    "enable_hue_filter": True,
    # HSV 色调范围的下限 (0-179)
    "hue_low": 160,
    # HSV 色调范围的上限 (0-179)
    "hue_high": 179,
    # 区域内满足色调范围的最小像素数，用于确认检测有效
    "min_hue_pixels": 50,
}

# --- Step 4: 过滤原始视频帧 ---
# 对应脚本: step4_filter_video_frames.py
STEP4_CONFIG = {
    # 输入的原始高清视频 (与 Step 1 使用的应为同一个)
    "input_video": STEP1_CONFIG["input_video"],
    # 包含目标帧序号的 .npy 文件路径，应与 STEP3_CONFIG["output_npy_path"] 一致
    "frame_indices_npy": STEP3_CONFIG["output_npy_path"],
    # 过滤后帧的输出目录
    "output_dir": os.path.join(PROJECT_DIR, "workspace/step4_filtered_frames"),
    # 输出帧文件名的前缀
    "output_prefix": "frame",
}

# --- Step 5: 重命名帧使其连续 ---
# 对应脚本: step5_rename_frames_sequentially.py
STEP5_CONFIG = {
    # 待重命名帧所在的目录，应与 STEP4_CONFIG["output_dir"] 一致
    "frames_dir": STEP4_CONFIG["output_dir"],
    # 输入文件前缀，应与 STEP4_CONFIG["output_prefix"] 一致
    "input_prefix": STEP4_CONFIG["output_prefix"],
    # 输出文件前缀
    "output_prefix": "frame",
}

# --- Step 6: 使用 ffmpeg 合成最终视频 ---
# 此步骤需要手动在命令行中执行 ffmpeg 命令
# 以下参数可用于构建命令
STEP6_CONFIG = {
    # 包含连续帧的目录，应与 STEP5_CONFIG["frames_dir"] 一致
    "frames_dir": STEP5_CONFIG["frames_dir"],
    # 帧图片的文件名格式 (例如 "frame_%06d.png")
    "frame_pattern": f'{STEP5_CONFIG["output_prefix"]}_%06d.png',
    # 输出视频的路径和文件名
    "output_video_path": os.path.join(PROJECT_DIR, "final_output_video.mp4"),
    # 输出视频的帧率
    "fps": 30,
    # ffmpeg 的视频编码器，例如 'libx264' (高质量), 'h264_nvenc' (Nvidia GPU), 'h264_amf' (AMD GPU)
    "codec": "libx264",
}

