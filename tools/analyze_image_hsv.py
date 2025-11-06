# -*- coding: utf-8 -*-
"""
图像HSV色调(Hue)分析工具

功能：
- 加载一张图片。
- 将其从 BGR 色彩空间转换为 HSV 色彩空间。
- 提取 Hue（色调）通道的数据。
- 计算并打印出 0-179 每个 Hue 值的像素数量和占比。
- （可选）使用 matplotlib 绘制一个彩色的 Hue 分布直方图。
- （可选）将原始数据保存为 CSV 文件。

使用方法：
python tools/analyze_image_hsv.py [path_to_your_image]
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
import argparse
import csv

def analyze_hsv(image_path, save_csv=False, show_plot=True):
    """分析单张图片的HSV色调分布。"""
    # 1. 加载图像
    img = cv2.imread(image_path)
    if img is None:
        print(f"❌ 无法加载图像: {image_path}")
        return

    # 2. 转换为 HSV，提取 Hue
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hue = hsv[:, :, 0]  # OpenCV Hue 范围: 0-179

    # 3. 计算每个 Hue 值的像素数量
    hist = np.bincount(hue.ravel(), minlength=180)[:180]
    total_pixels = int(hist.sum())
    if total_pixels == 0:
        print("图片中没有像素数据。")
        return

    # 4. 打印原始数据
    print(f"📊 图像 '{image_path}' 的 HSV 色调分布数据")
    print("=" * 60)
    print(f"{'Hue':>4} | {'Pixel_Count':>12} | {'Proportion':>10}")
    print("-" * 60)
    for h in range(180):
        count = hist[h]
        proportion = count / total_pixels
        print(f"{h:>4} | {count:>12,} | {proportion:>9.6f}")
    print("-" * 60)
    print(f"总像素数: {total_pixels:,}")

    # 5. (可选) 保存到 CSV
    if save_csv:
        csv_path = 'hue_distribution.csv'
        try:
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Hue', 'Pixel_Count', 'Proportion'])
                for h in range(180):
                    count = hist[h]
                    prop = count / total_pixels
                    writer.writerow([h, count, f"{prop:.10f}"])
            print(f"\n✅ 原始数据已保存为 '{csv_path}'")
        except Exception as e:
            print(f"\n❌ 保存CSV文件时出错: {e}")

    # 6. (可选) 可视化直方图
    if show_plot:
        try:
            plt.figure(figsize=(12, 6))
            # 使用 bar chart 更能精确控制颜色
            bins = np.arange(181)
            plt.bar(bins[:-1], hist, width=1, alpha=0.9)

            # 给每个柱子上对应 Hue 的颜色
            for i in range(180):
                rgb_color = plt.cm.hsv(i / 180.0)
                plt.bar(i, hist[i], color=rgb_color, width=1)

            plt.xlabel('Hue (0–179)', fontsize=12)
            plt.ylabel('Pixel Count', fontsize=12)
            plt.title('HSV Hue Distribution', fontsize=14)
            plt.xlim(0, 180)
            plt.grid(axis='y', linestyle='--', alpha=0.5)
            plt.tight_layout()
            print("\n📈 正在显示 Hue 分布直方图... (关闭图片窗口以继续)")
            plt.show()
        except Exception as e:
            print(f"\n❌ 无法显示绘图窗口: {e}")
            print("请确保您安装了 matplotlib 并且在支持GUI的环境中运行。")

def main():
    parser = argparse.ArgumentParser(description="分析单张图片的HSV色调(Hue)分布。")
    parser.add_argument(
        "image_path",
        help="要分析的图片文件路径。"
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="不显示matplotlib绘图窗口。"
    )
    parser.add_argument(
        "--save-csv",
        action="store_true",
        help="将分析结果保存到 hue_distribution.csv 文件。"
    )
    args = parser.parse_args()

    analyze_hsv(args.image_path, args.save_csv, not args.no_plot)

if __name__ == "__main__":
    main()
