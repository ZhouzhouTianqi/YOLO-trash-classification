import cv2
import torch
import numpy as np
from pathlib import Path
import sys

# --------------- 将 YOLOv5 加入 Python 搜索路径 ----------------
# 保证你可以正确从本地 yolov5 文件夹加载模块
FILE = Path(__file__).resolve()
ROOT = FILE.parents[0]  # F:/VariousProjects/trash-classification/
YOLOV5_ROOT = ROOT / "yolov5"
if str(YOLOV5_ROOT) not in sys.path:
    sys.path.append(str(YOLOV5_ROOT))

# --------------- 导入 YOLOv5 分类模型 ----------------
from models.common import DetectMultiBackend
from utils.general import Profile
from utils.torch_utils import select_device

# --------------- 加载模型 ----------------
weights = "yolov5/runs/train-cls/exp10/weights/best.pt"
device = select_device("0")  # GPU
model = DetectMultiBackend(weights, device=device, dnn=False, fp16=False)

stride, names = model.stride, model.names

# 类别名称与你训练的定义一致
class_names = ['cardboard', 'glass', 'metal', 'paper', 'plastic']

print("模型加载成功！")

# --------------- 打开摄像头 ----------------
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("无法打开摄像头")
    exit()

print("摄像头已开启，按 Q 退出")

# 推理尺寸
imgsz = 224

# --------------- 实时分类循环 ----------------
while True:
    ret, frame = cap.read()
    if not ret:
        print("无法读取摄像头帧")
        break

    # 转换为模型输入格式
    img = cv2.resize(frame, (imgsz, imgsz))
    img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR → RGB → CHW
    img = np.ascontiguousarray(img)
    img = torch.from_numpy(img).float().to(device)
    img /= 255.0
    img = img.unsqueeze(0)

    # 推理
    pred = model(img, augment=False, visualize=False)
    prob = torch.softmax(pred, dim=1)[0]  # 转换为概率

    top1_id = int(torch.argmax(prob))
    top1_conf = float(prob[top1_id])

    label = f"{class_names[top1_id]}: {top1_conf:.2f}"

    # 显示结果
    cv2.putText(frame, label, (30, 60), cv2.FONT_HERSHEY_SIMPLEX,
                1.2, (0, 255, 0), 3)
    cv2.imshow("Trash Classification (press Q to exit)", frame)

    # 退出
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
