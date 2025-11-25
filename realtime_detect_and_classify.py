import sys
import os

# -----------------------
# 让 Python 找到 yolov5 目录
# -----------------------
FILE = os.path.abspath(__file__)
ROOT = os.path.dirname(FILE)
YOLOV5_PATH = os.path.join(ROOT, "yolov5")

if YOLOV5_PATH not in sys.path:
    sys.path.append(YOLOV5_PATH)

import cv2
import torch
import numpy as np
from yolov5.models.common import DetectMultiBackend
from yolov5.utils.general import non_max_suppression, scale_boxes
from yolov5.models.yolo import ClassificationModel
from yolov5.utils.torch_utils import select_device
import torchvision.transforms as transforms
from PIL import Image

class_names = ['metal', 'cardboard', 'plastic', 'paper', 'glass', 'trash']


def load_yolo_classifier(weights):
    torch.serialization.add_safe_globals([ClassificationModel])
    print("加载 YOLOv5 分类模型…")
    ckpt = torch.load(weights, map_location="cpu", weights_only=False)
    model = ckpt["model"].float().fuse().eval()
    return model


def preprocess_crop(img):
    img = Image.fromarray(img)
    transform = transforms.Compose([
        transforms.Resize((128, 128)),
        transforms.ToTensor(),
    ])
    return transform(img).unsqueeze(0)


def main():
    device = select_device('0')

    print("加载目标检测模型…")
    detect_model = DetectMultiBackend("yolov5s.pt", device=device)
    detect_model.eval()

    cls_model = load_yolo_classifier(
        r"F:\VariousProjects\trash-classification\yolov5\runs\train-cls\exp_new_resume\weights\best.pt"
    )

    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img_tensor = torch.from_numpy(img).permute(2, 0, 1).unsqueeze(0).float().to(device) / 255.0

        pred = detect_model(img_tensor)
        pred = non_max_suppression(pred, 0.25, 0.45)[0]

        if pred is not None:
            pred[:, :4] = scale_boxes(img_tensor.shape[2:], pred[:, :4], frame.shape).round()

            for *xyxy, conf, cls in pred:
                x1, y1, x2, y2 = map(int, xyxy)

                crop = frame[y1:y2, x1:x2]
                if crop.size == 0:
                    continue

                cls_input = preprocess_crop(crop)
                out = cls_model(cls_input)
                probs = torch.softmax(out, dim=1)
                idx = probs.argmax().item()
                name = class_names[idx]
                confidence = probs[0][idx].item()

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
                cv2.putText(frame, f"{name} {confidence:.2f}",
                            (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX,
                            0.8, (0,255,0), 2)

        cv2.imshow("YOLO Detect + Classify", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
