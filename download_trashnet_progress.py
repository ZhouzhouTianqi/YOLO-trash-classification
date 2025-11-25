from datasets import load_dataset
import os
from tqdm import tqdm

print("🔄 正在加载 TrashNet 数据集...")
dataset = load_dataset("garythung/trashnet")

save_dir = "trashnet_images"
os.makedirs(save_dir, exist_ok=True)

label_names = dataset["train"].features["label"].names

print(f"✅ 数据集加载完成，共 {len(dataset['train'])} 张图片")
print("📂 正在保存图片到本地...")

for i, item in enumerate(tqdm(dataset["train"], desc="保存图片")):
    image = item["image"]
    label = item["label"]
    label_name = label_names[label]

    label_dir = os.path.join(save_dir, label_name)
    os.makedirs(label_dir, exist_ok=True)

    image_path = os.path.join(label_dir, f"{label_name}_{i}.jpg")
    image.save(image_path)

print("🎉 所有图片已成功保存到 trashnet_images 文件夹中！")
