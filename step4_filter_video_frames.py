# -*- coding: utf-8 -*-
"""
步骤四：根据帧序号列表，从原始视频中过滤出目标帧。

功能：
1. 启动一个后台线程来执行 `ffmpeg` 命令，该命令会将原始视频的每一帧
   都解压成 .png 图片到指定目录。
2. 同时，主线程使用 `watchdog` 库来实时监控该输出目录。
3. 当新文件（即新的帧图片）被创建时，检查其帧序号是否在 `step3` 生成的
   目标帧序号列表 (`.npy` 文件) 中。
4. 如果帧序号**不**在列表中，则立即删除该图片文件。
5. 如果在列表中，则保留。
6. `ffmpeg` 执行完毕后，输出目录中将只剩下所有需要的帧。

这种方法的优点是利用了 `ffmpeg` 的高效解码能力，并通过实时删除
不需要的文件来节省磁盘空间，避免了先全部解压再筛选的巨大开销。
"""

import os
import re
import sys
import time
import subprocess
import threading
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import numpy as np
from tqdm import tqdm

# 导入中央配置
from config import STEP4_CONFIG

class FrameFilterHandler(FileSystemEventHandler):
    """处理文件系统事件，根据目标帧列表决定保留或删除文件。"""
    def __init__(self, target_frames_set, output_prefix):
        super().__init__()
        self.target_frames = target_frames_set
        self.output_prefix = output_prefix
        self.deleted_count = 0
        
        # 初始化进度条
        # 进度条的最大值是目标帧列表中的最大帧号
        max_target_frame = max(target_frames_set) if target_frames_set else 0
        self.progress_bar = tqdm(total=max_target_frame, desc="Filtering frames", unit="frame")

    def on_created(self, event):
        """当目录中有新文件创建时被调用。"""
        if event.is_directory:
            return

        filepath = Path(event.src_path)
        # 只处理 .png 文件
        if filepath.suffix.lower() == '.png':
            # 从文件名中解析帧序号
            match = re.search(rf"{re.escape(self.output_prefix)}_(\d+)\.png$", filepath.name)
            if not match:
                return

            frame_num = int(match.group(1))
            
            # 更新进度条到当前处理的最大帧号
            self.progress_bar.n = min(frame_num, self.progress_bar.total)
            self.progress_bar.refresh()

            # 如果当前帧不在目标列表中，则删除
            if frame_num not in self.target_frames:
                # 使用重试机制以应对文件可能被ffmpeg占用的情况
                for attempt in range(3):
                    try:
                        os.remove(filepath)
                        self.deleted_count += 1
                        # print(f"[DEL] {filepath.name}") # 调试时可取消注释
                        break
                    except OSError as e:
                        if attempt == 2:
                            print(f"[ERR] Failed to delete {filepath.name}: {e}", file=sys.stderr)
                        time.sleep(0.05) # 短暂等待后重试

    def close_progress_bar(self):
        """确保进度条被正确关闭。"""
        self.progress_bar.close()

def run_ffmpeg_extractor(input_video, output_dir, output_prefix):
    """在后台运行 ffmpeg 命令来解压视频帧。"""
    os.makedirs(output_dir, exist_ok=True)
    
    # 构建 ffmpeg 命令
    # -hwaccel auto: 尝试使用硬件加速，如果不支持则自动回退到CPU
    # -y: 覆盖已存在的文件
    # -f image2: 指定输出格式为图片序列
    # -start_number 0: 帧编号从0开始
    cmd = [
        "ffmpeg", "-y",
        "-hwaccel", "auto",
        "-i", input_video,
        "-f", "image2",
        "-start_number", "0",
        f"{output_dir}/{output_prefix}_%06d.png"
    ]
    
    print(f"🚀 Starting FFmpeg in background: {' '.join(cmd)}")
    # 使用 subprocess.run 来执行命令。它会等待命令完成。
    # 将 stdout 和 stderr 重定向到 DEVNULL 可以隐藏 ffmpeg 的大量输出。
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print("\n❌ FFmpeg failed with errors:", file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        # 在某些情况下，即使ffmpeg报错，也可能已经处理了一部分，所以不直接退出
    else:
        print("\n✅ FFmpeg finished successfully.")

def main():
    """主函数，执行帧过滤流程"""
    # --- 从配置中获取参数 ---
    input_video = STEP4_CONFIG["input_video"]
    npy_path = STEP4_CONFIG["frame_indices_npy"]
    output_dir = STEP4_CONFIG["output_dir"]
    output_prefix = STEP4_CONFIG["output_prefix"]

    # --- 准备工作 ---
    print("\n--- 步骤 4: 开始根据序号列表过滤视频帧 ---")
    # 检查文件是否存在
    if not os.path.isfile(input_video):
        print(f"❌ 错误: 输入视频文件未找到 -> {input_video}")
        return
    if not os.path.isfile(npy_path):
        print(f"❌ 错误: 帧序号列表文件未找到 -> {npy_path}")
        print("请确保已成功运行步骤3。")
        return

    # 1. 从 .npy 文件加载目标帧序号，并转换为 set 以提高查找效率
    try:
        target_frames_array = np.load(npy_path)
        target_frames_set = set(int(frame) for frame in target_frames_array)
        print(f"🎯 成功加载 {len(target_frames_set)} 个目标帧序号。")
    except Exception as e:
        print(f"❌ 错误: 无法从 NPY 文件加载目标帧: {e}")
        sys.exit(1)

    # 2. 初始化文件监控处理器
    event_handler = FrameFilterHandler(target_frames_set, output_prefix)

    # 3. 启动监控
    observer = Observer()
    observer.schedule(event_handler, path=output_dir, recursive=False)
    observer.start()
    print(f"👀 正实时监控目录: {output_dir}")

    # 4. 在一个独立的线程中启动 FFmpeg，避免阻塞主线程的监控
    ffmpeg_thread = threading.Thread(
        target=run_ffmpeg_extractor,
        args=(input_video, output_dir, output_prefix),
        daemon=True
    )
    ffmpeg_thread.start()

    # 等待 FFmpeg 线程结束
    try:
        while ffmpeg_thread.is_alive():
            ffmpeg_thread.join(timeout=0.5) # 使用超时join允许响应Ctrl+C
    except KeyboardInterrupt:
        print("\n🛑 用户中断... 正在停止...")
        # 这里可以添加停止ffmpeg的逻辑，但通常daemon线程会随主程序退出
        observer.stop()
        event_handler.close_progress_bar()
        sys.exit(0)

    # 5. FFmpeg 结束后，停止监控
    observer.stop()
    observer.join()
    event_handler.close_progress_bar()

    print(f"\n📊 过滤摘要: 删除了 {event_handler.deleted_count} 个非目标帧。")
    print(f"\n✅ 步骤 4 完成！")
    print(f"   - 目标帧已保存至: {output_dir}")

if __name__ == "__main__":
    main()
