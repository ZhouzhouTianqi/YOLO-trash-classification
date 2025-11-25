<template>
  <div class="realtime-container">
    <h2>实时识别</h2>

    <div class="main-wrapper">
      <!-- 左侧摄像头 -->
      <div class="video-wrapper">
        <video ref="video" autoplay playsinline class="video"></video>
        <canvas ref="canvas" class="canvas"></canvas>
      </div>

      <!-- 右侧识别结果 -->
      <div class="result-panel">
        <h3>识别结果</h3>

        <div v-if="results.length === 0" class="empty-text">
          暂无识别数据（objects.length = 0）
        </div>

        <ul class="result-list">
          <li v-for="(item, index) in results" :key="index" class="result-item">
            <div class="label">{{ item.label }}</div>
            <div class="confidence">置信度：{{ (item.confidence * 100).toFixed(1) }}%</div>
            <div class="time">{{ item.time }}</div>
          </li>
        </ul>
      </div>
    </div>

    <div class="stop-btn-box">
      <el-button type="danger" @click="stopCamera">停止摄像头</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from "vue";
import axios from "axios";

const video = ref(null);
const canvas = ref(null);
const results = ref([]);

let stream = null;
let lastSendTime = 0;
let timer = null;  // ⭐ 定时器引用

// ---------------------- 摄像头启动 ----------------------
const startCamera = async () => {
  stream = await navigator.mediaDevices.getUserMedia({ video: true });
  video.value.srcObject = stream;

  video.value.onloadedmetadata = () => {
    video.value.play();
    startSendingFrames();
  };
};

// ---------------------- 定时器（隔10秒发一帧） ----------------------
const startSendingFrames = () => {
  timer = setInterval(() => sendFrameThrottled(), 1000);
};

const sendFrameThrottled = () => {
  const now = Date.now();
  if (now - lastSendTime < 10000) return;
  lastSendTime = now;

  console.log("🔵 发送帧到后端...");
  sendFrame();
};

// ---------------------- 发送帧到后端 ----------------------
const sendFrame = async () => {
  const ctx = canvas.value.getContext("2d");
  canvas.value.width = video.value.videoWidth;
  canvas.value.height = video.value.videoHeight;

  ctx.drawImage(video.value, 0, 0, canvas.value.width, canvas.value.height);

  canvas.value.toBlob(async (blob) => {
    if (!blob) return;

    const form = new FormData();
    form.append("frame", blob);

    try {
      const res = await axios.post("http://127.0.0.1:5000/realtime", form);

      console.log("🟢 后端返回数据：", res.data);

      drawBoxes(res.data.objects);
      updateResultPanel(res.data.objects);
    } catch (e) {
      console.error("❌ 前端请求失败：", e);
    }
  }, "image/jpeg");
};

// ---------------------- 更新右侧结果 ----------------------
const updateResultPanel = (objects) => {
  const now = new Date().toLocaleTimeString();
  results.value = objects.map((obj) => ({
    label: obj.label,
    confidence: obj.confidence,
    time: now
  }));
};

// ---------------------- 在画布上画框 ----------------------
const drawBoxes = (objects) => {
  const ctx = canvas.value.getContext("2d");
  ctx.clearRect(0, 0, canvas.value.width, canvas.value.height);

  objects.forEach((obj) => {
    const [x1, y1, x2, y2] = obj.box;
    ctx.strokeStyle = "lime";
    ctx.lineWidth = 3;
    ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);

    ctx.fillStyle = "lime";
    ctx.font = "18px Arial";
    ctx.fillText(`${obj.label}`, x1, y1 - 6);
  });
};

// ---------------------- 停止摄像头 & 停止定时器 ----------------------
const stopCamera = () => {
  console.log("🛑 停止摄像头 & 定时器");

  if (stream) {
    stream.getTracks().forEach((t) => t.stop());
    stream = null;
  }

  if (timer) {
    clearInterval(timer);
    timer = null;
  }
};

onMounted(startCamera);
onBeforeUnmount(stopCamera);
</script>

<style scoped>
.realtime-container {
  padding: 20px;
  text-align: center;
}

/* 让整个主区域居中 */
.main-wrapper {
  display: flex;
  justify-content: center;
  align-items: flex-start;
  gap: 40px;
  margin-top: 20px;
}

/* 摄像头区域美化 */
.video-wrapper {
  position: relative;
  width: 720px;      /* ⭐ 固定尺寸，更美观 */
  height: 540px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0,0,0,0.12);
}

.video {
  width: 100%;
  height: 100%;
  object-fit: cover; /* ⭐ 填满容器，不变形 */
}

.canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

/* 右侧识别面板 */
.result-panel {
  width: 340px;
  background: #fff;
  padding: 20px;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.empty-text {
  text-align: center;
  color: #999;
  margin-top: 50px;
}

.result-item {
  padding: 10px 0;
  border-bottom: 1px solid #eee;
}

.label {
  font-size: 18px;
  font-weight: bold;
}

.confidence {
  color: #409eff;
}

.time {
  font-size: 12px;
  color: #aaa;
}

/* 停止按钮居中 */
.stop-btn-box {
  margin-top: 25px;
  text-align: center;
}
</style>
