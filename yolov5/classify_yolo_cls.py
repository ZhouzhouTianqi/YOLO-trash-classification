import torch
from PIL import Image
from torchvision import transforms

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# 加载 YOLOv5 分类模型
model = torch.hub.load('.', 'custom', path='yolov5s-cls.pt', source='local')
model.to(device)
model.eval()

# YOLOv5 分类预处理
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

def classify(image_path):
    img = Image.open(image_path).convert('RGB')

    # PIL → Tensor
    img_tensor = transform(img).unsqueeze(0).to(device)  # 放到 GPU

    # 推理
    with torch.no_grad():
        pred = model(img_tensor)[0]

    probs = pred.softmax(0)
    conf, cls = probs.max(0)

    print(f"类别：{model.names[cls.item()]}")
    print(f"置信度：{conf.item():.4f}")

if __name__ == "__main__":
    classify(r"F:\VariousProjects\trash-classification\data\train\plastic\plastic_1941.jpg")
