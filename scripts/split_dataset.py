import os
import random
import shutil

# 原始数据路径
src = r"F:\VariousProjects\trash-classification\data\trashnet_images"
# 输出路径
root = r"F:\VariousProjects\trash-classification\data"
train_dir = os.path.join(root, "train")
val_dir = os.path.join(root, "val")

split_ratio = 0.8  # 80% 训练，20% 验证

os.makedirs(train_dir, exist_ok=True)
os.makedirs(val_dir, exist_ok=True)

for cls in os.listdir(src):
    src_path = os.path.join(src, cls)
    if not os.path.isdir(src_path):
        continue

    imgs = os.listdir(src_path)
    random.shuffle(imgs)

    split_idx = int(len(imgs) * split_ratio)
    train_imgs = imgs[:split_idx]
    val_imgs = imgs[split_idx:]

    os.makedirs(os.path.join(train_dir, cls), exist_ok=True)
    os.makedirs(os.path.join(val_dir, cls), exist_ok=True)

    for img in train_imgs:
        shutil.copy(os.path.join(src_path, img), os.path.join(train_dir, cls, img))
    for img in val_imgs:
        shutil.copy(os.path.join(src_path, img), os.path.join(val_dir, cls, img))

print("✅ 数据集已自动划分完成！")
