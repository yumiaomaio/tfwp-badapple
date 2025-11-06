import cv2
import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# 1. 加载图像
# -----------------------------
image_path = R"C:\Users\luokeke\Desktop\4848.png"  # 👈 请替换为你的图片路径
img = cv2.imread(image_path)

if img is None:
    raise FileNotFoundError(f"无法加载图像: {image_path}")

# -----------------------------
# 2. 转换为 HSV，提取 Hue
# -----------------------------
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
hue = hsv[:, :, 0]  # OpenCV 中 Hue 范围是 0~180（整数，0 到 179）

# -----------------------------
# 3. 计算每个 Hue 值的像素数量（原始数据）
# -----------------------------
# 使用 bincount，确保 0~179 全部覆盖
hist = np.bincount(hue.ravel(), minlength=180)[:180]  # 只取 0~179
total_pixels = hist.sum()

# -----------------------------
# 4. 打印完整原始数据（Hue 0 到 179）
# -----------------------------
print("📊 HSV 色调（Hue）原始分布数据（Hue = 0 到 179）")
print("=" * 60)
print(f"{'Hue':>4} | {'Pixel_Count':>12} | {'Proportion':>10}")
print("-" * 60)

for h in range(180):
    count = hist[h]
    proportion = count / total_pixels if total_pixels > 0 else 0.0
    print(f"{h:>4} | {count:>12,} | {proportion:>9.6f}")

print("-" * 60)
print(f"总像素数: {total_pixels:,}")
print(f"数据范围: Hue ∈ [0, 179]（OpenCV 格式）")

# -----------------------------
# 5. 可视化彩色直方图（可选）
# -----------------------------
plt.figure(figsize=(12, 5))
n, bins, patches = plt.hist(hue.ravel(), bins=180, range=(0, 180), alpha=0.9)

# 给每个柱子上对应 Hue 的颜色
bin_centers = (bins[:-1] + bins[1:]) / 2
for patch, hue_val in zip(patches, bin_centers):
    rgb_color = plt.cm.hsv(hue_val / 180.0)[:3]
    patch.set_facecolor(rgb_color)
    patch.set_edgecolor(rgb_color)

plt.xlabel('Hue (0–179)', fontsize=12)
plt.ylabel('Pixel Count', fontsize=12)
plt.title('HSV Hue Distribution (Raw Data, Colored)', fontsize=14)
plt.xlim(0, 180)
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()

# -----------------------------
# 6. （可选）保存原始数据到 CSV 文件
# -----------------------------
import csv
with open('hue_raw_distribution.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['Hue', 'Pixel_Count', 'Proportion'])
    for h in range(180):
        count = hist[h]
        prop = count / total_pixels if total_pixels > 0 else 0.0
        writer.writerow([h, count, f"{prop:.10f}"])
print("\n✅ 原始数据已保存为 'hue_raw_distribution.csv'")