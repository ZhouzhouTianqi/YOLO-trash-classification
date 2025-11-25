import os

# 1. 关闭 torch dynamo（不需要图编译，验证而已）
os.environ["PYTORCH_DISABLE_DYNAMO"] = "1"

# 2. 切换到 yolov5 目录
os.chdir("yolov5")

# 3. 模型和数据路径
weights_path = "runs/train-cls/exp10/weights/best.pt"
data_root = "../data"  # 根目录，里面有 train/ 和 val/

# 4. 验证命令：注意加上 --workers 0
cmd = (
    f"python classify/val.py "
    f"--weights {weights_path} "
    f"--data {data_root} "
    f"--imgsz 224 "
    f"--workers 0 "
)

print("正在验证模型，请稍等...")
os.system(cmd)
