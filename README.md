# 在《我的世界》里播放“Bad Apple!!”——视频重编码与同步项目

这是一个极具创意的视频处理项目，其目标并非简单地播放视频，而是将一个视频（以经典的“Bad Apple!!”为例）数据化、压缩并嵌入到另一个环境（如《我的世界》游戏）中，再通过对游戏画面的录屏进行智能分析，最终将游戏中的表现与原始高清视频的帧进行精确同步，生成一个看起来像是在游戏里播放但实际上是高清画质的最终视频。

## 工作流程

本项目通过一系列脚本，将整个复杂的过程自动化。流程分为以下几个主要步骤：

**[ 视频 ] -> [ Step 1: 转换为黑白帧 ] -> [ Step 2: 压缩为游戏可用数据 ] -> [ 在游戏中植入并录制 ] -> [ Step 3: 同步录屏获取帧列表 ] -> [ Step 4: 过滤原始视频帧 ] -> [ Step 5: 重命名序列 ] -> [ Step 6: FFmpeg合成 ] -> [ 最终高清视频 ]**

---

## 环境配置

1.  **安装 Python**: 确保您已安装 Python 3.6 或更高版本。

2.  **安装 FFmpeg**: 这是一个核心依赖，用于视频的解帧和最终合成。请从 [FFmpeg官网](https://ffmpeg.org/download.html) 下载并安装，确保将其添加到系统的环境变量中，使得在命令行可以直接调用 `ffmpeg` 命令。

3.  **安装 Python 依赖库**: 本项目的所有 Python 依赖都记录在 `requirements.txt` 文件中。通过以下命令一键安装：

    ```bash
    pip install -r requirements.txt
    ```

---

## 使用指南

### 1. 修改中央配置

在执行任何脚本之前，请务必打开 `config.py` 文件，根据您的实际情况，仔细修改里面的文件路径和参数。**特别是视频文件的路径**，需要您手动指定。

```python
# 示例：修改 Step 1 的输入视频路径
STEP1_CONFIG = {
    "input_video": r"D:/MyVideos/BadApple.mp4", # <--- 修改这里
    # ... 其他配置
}

# 示例：修改 Step 3 的游戏录屏路径
STEP3_CONFIG = {
    "game_recording_video": r"D:/MyVideos/Minecraft_BadApple_Recording.mp4", # <--- 修改这里
    "reference_image": r"D:/MyVideos/Minecraft_Ref_Frame.jpg", # <--- 修改这里
    # ... 其他配置
}
```

### 2. 按顺序执行脚本

请严格按照以下顺序，在项目根目录下通过命令行执行脚本：

1.  **步骤一：处理视频为标准帧**

    ```bash
    python step1_process_video_to_frames.py
    ```
    *该脚本会读取原始视频，并将其转换为低分辨率的黑白图像序列，保存在 `workspace/step1_bw_frames` 目录中。*

2.  **步骤二：压缩帧数据为代码**

    ```bash
    python step2_frames_to_compressed_data.py
    ```
    *该脚本会将上一步生成的帧数据进行高度压缩，并输出为一系列 `.py` 文件，保存在 `workspace/step2_compressed_data` 目录中。这些数据可被植入到游戏中。*

3.  **步骤三：同步游戏录屏**

    *在执行此步骤前，您需要完成在游戏中的数据植入、播放和录制。*

    ```bash
    python step3_sync_game_recording.py
    ```
    *该脚本会分析您的游戏录屏，并生成一个 `.npy` 文件，其中包含了与游戏画面精确同步的原始视频帧序号。*

4.  **步骤四：过滤原始视频帧**

    ```bash
    python step4_filter_video_frames.py
    ```
    *该脚本利用上一步生成的帧序号列表，通过 `ffmpeg` 从原始高清视频中筛选出所有目标帧，并保存到 `workspace/step4_filtered_frames` 目录。*

5.  **步骤五：重命名帧序列**

    ```bash
    python step5_rename_frames_sequentially.py
    ```
    *该脚本会将上一步输出的、编号不连续的帧图片重命名为从0开始的连续序列，为最后合成做准备。*

### 3. 手动执行 FFmpeg 合成最终视频

所有脚本执行完毕后，您将在 `workspace/step4_filtered_frames` 目录中得到一个完美的、连续的图片序列。现在，打开命令行，使用 `ffmpeg` 将它们合成为最终的视频。

以下是一个推荐的 `ffmpeg` 命令示例（参数可从 `config.py` 的 `STEP6_CONFIG` 中获取参考）：

```bash
ffmpeg -r 30 -f image2 -i workspace/step4_filtered_frames/frame_%06d.png -vcodec libx264 -crf 18 -pix_fmt yuv420p final_output_video.mp4
```

**命令解释:**
*   `-r 30`: 指定视频帧率为30 FPS。
*   `-f image2`: 指定输入格式为图片序列。
*   `-i workspace/step4_filtered_frames/frame_%06d.png`: 指定输入的图片序列路径和格式。
*   `-vcodec libx264`: 使用 H.264 编码器。
*   `-crf 18`: 设置视频质量（Constant Rate Factor），数值越低，质量越高，文件越大。18是一个很好的高质量选择。
*   `-pix_fmt yuv420p`: 指定像素格式，以确保在所有播放器上的兼容性。
*   `final_output_video.mp4`: 输出文件名。

---

## 测试工具

项目中还包含了两个用于测试的脚本：
*   `tool_test_video_generator.py`: 可以用 Python 的 OpenCV 库直接合成视频，速度和质量不佳，仅用于快速预览。
*   `tool_test_frame_extractor.py`: 另一个提取帧的测试脚本，已被主流程取代。

这些脚本不参与正式的制作流程。

---

## 分析工具

项目 `tools` 目录下提供了一些用于分析和调试的辅助脚本：

### 1. `analyze_npy_file.py`

分析单个 `.npy` 帧列表文件的详细信息。

**使用方法:**
```bash
# 分析默认的 step3 输出文件
python tools/analyze_npy_file.py

# 分析指定路径的文件
python tools/analyze_npy_file.py path/to/your/file.npy
```

### 2. `compare_npy_files.py`

比较两个或多个 `.npy` 帧列表文件的异同，并计算相似度。

**使用方法:**
```bash
python tools/compare_npy_files.py path/to/file1.npy path/to/file2.npy
```

### 3. `analyze_image_hsv.py`

分析单张图片的 HSV 色调（Hue）分布，对于确定 `step3` 中的色彩过滤参数非常有用。

**使用方法:**
```bash
# 分析图片并显示图表
python tools/analyze_image_hsv.py path/to/your/image.png

# 不显示图表，只打印数据
python tools/analyze_image_hsv.py path/to/your/image.png --no-plot

# 将结果保存到 CSV 文件
python tools/analyze_image_hsv.py path/to/your/image.png --save-csv
```

