import sys
import os
import cv2
import torch
import numpy as np
from PIL import Image
import torchvision.transforms as transforms

from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QProgressBar
)
from PyQt5.QtGui import QPixmap, QImage, QFont
from PyQt5.QtCore import Qt, QTimer

# ----------------------- 路径 & YOLO 导入 -----------------------
FILE = os.path.abspath(__file__)
ROOT = os.path.dirname(FILE)
YOLOV5_ROOT = os.path.join(ROOT, "yolov5")

if YOLOV5_ROOT not in sys.path:
    sys.path.append(YOLOV5_ROOT)

# 尝试两种导入方式，防止路径问题
try:
    from models.common import DetectMultiBackend
    from utils.general import non_max_suppression, scale_boxes
    from models.yolo import ClassificationModel
    from utils.torch_utils import select_device
except ImportError:
    from yolov5.models.common import DetectMultiBackend
    from yolov5.utils.general import non_max_suppression, scale_boxes
    from yolov5.models.yolo import ClassificationModel
    from yolov5.utils.torch_utils import select_device

# ----------------------- 配置区域（按需修改） -----------------------
# 类别标签（你自己的垃圾6类）
CLASS_NAMES = ['metal', 'cardboard', 'plastic', 'paper', 'glass', 'trash']

# 检测模型权重（yolov5s.pt）
DETECT_WEIGHTS = os.path.join(YOLOV5_ROOT, "yolov5s.pt")

# 分类模型权重（你训练好的 best.pt）
CLS_WEIGHTS = r"F:\VariousProjects\trash-classification\yolov5\runs\train-cls\exp_new_resume\weights\best.pt"


# ----------------------- 分类模型加载 & 预处理 -----------------------
def load_yolo_classifier(weights_path):
    """
    加载 YOLOv5 分类 best.pt（由 classify/train.py 训练出来的）
    """
    torch.serialization.add_safe_globals([ClassificationModel])
    print(f"加载 YOLOv5 分类模型: {weights_path}")
    ckpt = torch.load(weights_path, map_location="cpu", weights_only=False)
    model = ckpt["model"].float().fuse().eval()   # 保持在 CPU，避免多设备问题
    return model


def preprocess_crop(crop_bgr):
    """
    将检测框内的 BGR 小图像转换为分类模型输入的 Tensor
    """
    img = Image.fromarray(cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB))
    transform = transforms.Compose([
        transforms.Resize((128, 128)),
        transforms.ToTensor(),       # [0,1]
    ])
    return transform(img).unsqueeze(0)   # [1, 3, 128, 128]


# ----------------------- PyQt 主界面 -----------------------
class TrashClassifierApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('垃圾智能识别系统（YOLO 实时摄像头版）')
        self.setFixedSize(1280, 800)
        self.setStyleSheet("background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, "
                           "stop:0 #1e3c72, stop:1 #2a5298);")

        # ---------- 标题 ----------
        self.title_label = QLabel('🌍 基于 YOLOv5 的垃圾分类智能识别系统 - 实时检测')
        self.title_label.setFont(QFont('微软雅黑', 22, QFont.Bold))
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("""
            QLabel {
                color: white;
                padding: 15px;
                border-bottom: 3px solid #BBDEFB;
                background: rgba(0,0,0,0.2);
            }
        """)

        # ---------- 摄像头显示区域 ----------
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                border-radius: 20px;
                background-color: black;
                min-width: 750px;
                min-height: 480px;
                border: 3px solid #90CAF9;
            }
        """)

        # ---------- 右侧信息卡片 ----------
        info_card = QWidget()
        info_card.setStyleSheet("""
            QWidget {
                background: rgba(255,255,255,0.15);
                border-radius: 20px;
                padding: 20px;
            }
        """)
        info_layout = QVBoxLayout(info_card)
        info_layout.setSpacing(25)

        self.result_text = QLabel('等待识别...')
        self.result_text.setFont(QFont('微软雅黑', 20, QFont.Bold))
        self.result_text.setAlignment(Qt.AlignCenter)
        self.result_text.setStyleSheet("color: #E3F2FD;")

        self.confidence_bar = QProgressBar()
        self.confidence_bar.setRange(0, 100)
        self.confidence_bar.setTextVisible(True)
        self.confidence_bar.setStyleSheet("""
            QProgressBar {
                height: 35px;
                border-radius: 18px;
                background: rgba(0,0,0,0.25);
                text-align: center;
                color: white;
                font: bold 14px '微软雅黑';
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #00C9FF, stop:1 #92FE9D);
                border-radius: 18px;
            }
        """)

        self.coord_label = QLabel('坐标: (x, y)')
        self.coord_label.setFont(QFont('微软雅黑', 16))
        self.coord_label.setAlignment(Qt.AlignCenter)
        self.coord_label.setStyleSheet("""
            QLabel {
                color: #FFECB3;
                background: rgba(0,0,0,0.3);
                border-radius: 12px;
                padding: 12px;
            }
        """)

        self.object_count_label = QLabel('检测到的物体: 0')
        self.object_count_label.setFont(QFont('微软雅黑', 16))
        self.object_count_label.setAlignment(Qt.AlignCenter)
        self.object_count_label.setStyleSheet("""
            QLabel {
                color: #BBDEFB;
                background: rgba(0,0,0,0.3);
                border-radius: 12px;
                padding: 12px;
            }
        """)

        info_layout.addWidget(self.result_text)
        info_layout.addWidget(self.confidence_bar)
        info_layout.addWidget(self.coord_label)
        info_layout.addWidget(self.object_count_label)

        # ---------- 按钮 ----------
        button_layout = QHBoxLayout()

        self.camera_button = QPushButton('▶ 打开摄像头')
        self.camera_button.setFont(QFont('微软雅黑', 16))
        self.camera_button.setFixedSize(200, 65)
        self.camera_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #00C6FF, stop:1 #0072FF);
                color: white;
                border-radius: 32px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #0072FF, stop:1 #00C6FF);
                border: 2px solid white;
            }
            QPushButton:pressed {
                background-color: #004ba0;
            }
        """)
        self.camera_button.clicked.connect(self.toggle_camera)

        self.reset_button = QPushButton('🔄 重置')
        self.reset_button.setFont(QFont('微软雅黑', 16))
        self.reset_button.setFixedSize(200, 65)
        self.reset_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #FFB74D, stop:1 #FF9800);
                color: white;
                border-radius: 32px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #FF9800, stop:1 #FFB74D);
                border: 2px solid white;
            }
            QPushButton:pressed {
                background-color: #F57C00;
            }
        """)
        self.reset_button.clicked.connect(self.reset_detection)

        button_layout.addWidget(self.camera_button)
        button_layout.addWidget(self.reset_button)

        # ---------- 整体布局 ----------
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.title_label)

        content_layout = QHBoxLayout()
        content_layout.addWidget(self.image_label, 70)
        content_layout.addWidget(info_card, 30)

        main_layout.addLayout(content_layout)
        main_layout.addLayout(button_layout)
        main_layout.setSpacing(25)
        main_layout.setAlignment(button_layout, Qt.AlignCenter)

        self.setLayout(main_layout)

        # ---------- YOLO 模型加载 ----------
        self.device = select_device('0')   # GPU:0，如果想强制CPU可改为 'cpu'
        print("加载目标检测模型…")
        self.detect_model = DetectMultiBackend(DETECT_WEIGHTS, device=self.device)
        self.detect_model.eval()

        print("加载分类模型…")
        self.cls_model = load_yolo_classifier(CLS_WEIGHTS)  # 留在CPU

        # ---------- 摄像头 & 定时器 ----------
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.is_camera_running = False

        # 检测结果缓存
        self.detections = []   # 每项为 dict: {x1,y1,x2,y2,label,conf}

    # ---------------- 摄像头控制 ----------------
    def toggle_camera(self):
        if not self.is_camera_running:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                self.result_text.setText("无法打开摄像头")
                return

            self.timer.start(30)
            self.is_camera_running = True
            self.camera_button.setText('⏹ 关闭摄像头')
            self.result_text.setText('正在检测...')
        else:
            self.timer.stop()
            if self.cap:
                self.cap.release()
                self.cap = None
            self.is_camera_running = False
            self.camera_button.setText('▶ 打开摄像头')
            self.image_label.clear()
            self.image_label.setText("摄像头已关闭")
            self.result_text.setText('等待识别...')
            self.detections = []
            self.confidence_bar.setValue(0)
            self.object_count_label.setText('检测到的物体: 0')
            self.coord_label.setText('坐标: (x, y)')

    def reset_detection(self):
        self.detections = []
        self.result_text.setText('正在重新检测...')
        self.object_count_label.setText('检测到的物体: 0')
        self.confidence_bar.setValue(0)
        self.coord_label.setText('坐标: (x, y)')

    # ---------------- 每帧更新：YOLO 检测 + 分类 ----------------
    def update_frame(self):
        if not self.cap:
            return

        ret, frame = self.cap.read()
        if not ret:
            self.result_text.setText("无法获取摄像头画面")
            return

        # BGR → RGB，再变成 Tensor
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img_tensor = torch.from_numpy(img_rgb).permute(2, 0, 1).unsqueeze(0).float().to(self.device) / 255.0

        with torch.no_grad():
            pred = self.detect_model(img_tensor)
            preds = non_max_suppression(pred, 0.25, 0.45)[0]

        self.detections = []

        if preds is not None and len(preds):
            # 映射回原图尺寸
            preds[:, :4] = scale_boxes(img_tensor.shape[2:], preds[:, :4], frame.shape).round()

            for *xyxy, conf, cls in preds:
                x1, y1, x2, y2 = map(int, xyxy)
                # 防止越界或空 crop
                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(frame.shape[1] - 1, x2)
                y2 = min(frame.shape[0] - 1, y2)
                if x2 <= x1 or y2 <= y1:
                    continue

                crop = frame[y1:y2, x1:x2]
                if crop.size == 0:
                    continue

                # 分类
                cls_input = preprocess_crop(crop)  # [1,3,128,128] CPU
                with torch.no_grad():
                    out = self.cls_model(cls_input)
                    probs = torch.softmax(out, dim=1)[0]
                    idx = int(torch.argmax(probs).item())
                    confidence = float(probs[idx].item())
                    label = CLASS_NAMES[idx] if idx < len(CLASS_NAMES) else f"id_{idx}"

                self.detections.append({
                    "box": (x1, y1, x2, y2),
                    "label": label,
                    "conf": confidence
                })

        # 根据检测结果更新界面
        if self.detections:
            # 选置信度最大的那个作为“主目标”
            main_det = max(self.detections, key=lambda d: d["conf"])
            (x1, y1, x2, y2) = main_det["box"]
            label = main_det["label"]
            confidence = main_det["conf"]

            # 绘制所有框
            for i, det in enumerate(self.detections):
                (bx1, by1, bx2, by2) = det["box"]
                color = self.get_color_by_index(i)
                cv2.rectangle(frame, (bx1, by1), (bx2, by2), color, 2)

                if det is main_det:
                    text = f"{label} {confidence:.2f}"
                    cv2.putText(frame, text, (bx1, by1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

                    cx = (bx1 + bx2) // 2
                    cy = (by1 + by2) // 2
                    self.coord_label.setText(f'坐标: ({cx}, {cy})')

            self.result_text.setText(f'识别结果: {label}')
            self.confidence_bar.setValue(int(confidence * 100))
            self.confidence_bar.setFormat(f"可信度: {confidence * 100:.1f}%")
            self.object_count_label.setText(f'检测到的物体: {len(self.detections)}')
        else:
            self.result_text.setText('未检测到物体')
            self.confidence_bar.setValue(0)
            self.confidence_bar.setFormat("可信度: 0%")
            self.object_count_label.setText('检测到的物体: 0')
            self.coord_label.setText('坐标: (x, y)')

        # 显示到 QLabel
        rgb_show = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_show.shape
        qimg = QImage(rgb_show.data, w, h, ch * w, QImage.Format_RGB888)
        self.image_label.setPixmap(QPixmap.fromImage(qimg).scaled(
            self.image_label.width(), self.image_label.height(),
            Qt.KeepAspectRatio, Qt.SmoothTransformation))

    # ---------------- 工具函数 ----------------
    def get_color_by_index(self, index):
        colors = [
            (0, 255, 0),
            (255, 0, 0),
            (0, 0, 255),
            (255, 255, 0),
            (255, 0, 255),
            (0, 255, 255)
        ]
        return colors[index % len(colors)]


# ---------------- 启动程序 ----------------
if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = TrashClassifierApp()
    window.show()
    sys.exit(app.exec_())
