from flask import Flask, request, jsonify
import torch
import cv2
import numpy as np
from PIL import Image
import torchvision.transforms as transforms
import sys, os
from flask_cors import CORS   # ★★★ 解决跨域

# ---------------- YOLOv5 路径导入 ----------------
ROOT = os.path.dirname(os.path.abspath(__file__))
YOLOV5_PATH = os.path.join(ROOT, "../yolov5")

if YOLOV5_PATH not in sys.path:
    sys.path.append(YOLOV5_PATH)

from yolov5.models.common import DetectMultiBackend
from yolov5.utils.general import non_max_suppression, scale_boxes
from yolov5.models.yolo import ClassificationModel
from yolov5.utils.torch_utils import select_device

# ---------------- 配置 ----------------
CLASS_NAMES = ['metal', 'cardboard', 'plastic', 'paper', 'glass', 'trash']

DETECT_WEIGHTS = os.path.join(YOLOV5_PATH, "yolov5s.pt")
CLS_WEIGHTS = os.path.join(YOLOV5_PATH,
    r"runs/train-cls/exp_new_resume/weights/best.pt"
)

# ---------------- 加载模型 ----------------
print("加载设备…")
device = select_device("cpu")

print("加载检测模型 YOLOv5s…")
detect_model = DetectMultiBackend(DETECT_WEIGHTS, device=device)
detect_model.eval()

print("加载分类模型 YOLOv5-Cls…")
torch.serialization.add_safe_globals([ClassificationModel])
ckpt = torch.load(CLS_WEIGHTS, map_location=device, weights_only=False)
cls_model = ckpt["model"].float().fuse().eval()

# ---------------- 分类预处理 ----------------
transform = transforms.Compose([
    transforms.Resize((128, 128)),
    transforms.ToTensor()
])

# ---------------- Flask ----------------
app = Flask(__name__)
CORS(app)   # ★★★ 启用跨域，允许前端 http://localhost:5173 调用

# =====================================================
# ① 上传图片识别接口（前端仪表盘使用）
# =====================================================
@app.route("/predict", methods=["POST"])
def predict():
    file = request.files["image"]
    img = Image.open(file.stream).convert("RGB")
    frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

    return run_detect_and_classify(frame)


# =====================================================
# ② 实时识别接口（前端 Realtime.vue 调用）
# =====================================================
@app.route("/realtime", methods=["POST"])
def realtime():
    file = request.files["frame"]
    img = Image.open(file.stream).convert("RGB")
    frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

    return run_detect_and_classify(frame)


# =====================================================
# 核心：检测 + 分类（两个接口都复用）
# =====================================================
def run_detect_and_classify(frame):
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    tensor = torch.from_numpy(img_rgb).permute(2, 0, 1).unsqueeze(0).float().to(device) / 255

    pred = detect_model(tensor)
    dets = non_max_suppression(pred, 0.25, 0.45)[0]

    results = []

    if dets is not None and len(dets):
        dets[:, :4] = scale_boxes(tensor.shape[2:], dets[:, :4], frame.shape).round()

        for *xyxy, conf, cls in dets:
            x1, y1, x2, y2 = map(int, xyxy)
            crop = frame[y1:y2, x1:x2]
            if crop.size == 0:
                continue

            crop_tensor = transform(Image.fromarray(crop)).unsqueeze(0).to(device)

            probs = torch.softmax(cls_model(crop_tensor), dim=1)[0]
            idx = int(torch.argmax(probs))

            results.append({
                "label": CLASS_NAMES[idx],
                "confidence": float(probs[idx]),
                "box": [x1, y1, x2, y2]
            })

    return jsonify({
        "count": len(results),
        "objects": results
    })


# =====================================================
# 启动后端
# =====================================================
if __name__ == "__main__":
    app.run(debug=True, port=5000)
