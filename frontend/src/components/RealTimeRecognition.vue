<template>
  <div class="real-time-recognition">
    <el-card class="recognition-card">
      <template #header>
        <div class="card-header">
          <span>实时垃圾识别</span>
          <el-button
              type="danger"
              :icon="SwitchButton"
              @click="stopRecognition"
              v-if="isRecognizing"
          >
            停止识别
          </el-button>
          <el-button
              type="success"
              :icon="VideoPlay"
              @click="startRecognition"
              v-else
          >
            开始识别
          </el-button>
        </div>
      </template>

      <div class="video-container">
        <!-- 视频流显示区域 -->
        <video
            ref="videoRef"
            autoplay
            playsinline
            class="video-element"
            v-show="isRecognizing"
        ></video>

        <!-- 识别结果覆盖层 -->
        <canvas
            ref="canvasRef"
            class="overlay-canvas"
            v-show="isRecognizing"
        ></canvas>

        <!-- 未开始时的提示 -->
        <div v-if="!isRecognizing" class="placeholder">
          <el-icon size="64"><VideoCamera /></el-icon>
          <p>点击"开始识别"启用摄像头进行垃圾识别</p>
        </div>
      </div>

      <!-- 识别结果展示 -->
      <div class="results-panel" v-if="currentResults.length > 0">
        <h3>识别结果</h3>
        <el-table :data="currentResults" size="small">
          <el-table-column prop="category_name" label="垃圾类型" />
          <el-table-column prop="confidence" label="置信度">
            <template #default="{ row }">
              {{ (row.confidence * 100).toFixed(1) }}%
            </template>
          </el-table-column>
          <el-table-column label="位置">
            <template #default="{ row }">
              ({{ row.bbox_coordinates }})
            </template>
          </el-table-column>
        </el-table>

        <div class="summary">
          <el-tag type="success">共识别到 {{ currentResults.length }} 个垃圾对象</el-tag>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { VideoCamera, VideoPlay, SwitchButton } from '@element-plus/icons-vue'
import { useDetectionStore } from '@/stores/detection'

const videoRef = ref(null)
const canvasRef = ref(null)
const isRecognizing = ref(false)
const currentResults = ref([])
const detectionStore = useDetectionStore()

let mediaStream = null
let animationFrameId = null

const startRecognition = async () => {
  try {
    // 请求摄像头权限
    mediaStream = await navigator.mediaDevices.getUserMedia({
      video: { width: 640, height: 480 }
    })

    videoRef.value.srcObject = mediaStream
    isRecognizing.value = true

    // 开始识别循环
    startRecognitionLoop()

    ElMessage.success('摄像头启动成功')
  } catch (error) {
    ElMessage.error('无法访问摄像头: ' + error.message)
  }
}

const stopRecognition = () => {
  isRecognizing.value = false
  currentResults.value = []

  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
  }

  if (mediaStream) {
    mediaStream.getTracks().forEach(track => track.stop())
    mediaStream = null
  }

  ElMessage.info('识别已停止')
}

const startRecognitionLoop = async () => {
  if (!isRecognizing.value) return

  try {
    // 从视频中捕获帧并进行识别
    const results = await detectionStore.detectFromVideoFrame(videoRef.value)
    currentResults.value = results

    // 在画布上绘制识别框
    drawDetectionBoxes(results)

    // 播放语音提示（可选）
    if (results.length > 0) {
      playRecognitionSound(results)
    }

  } catch (error) {
    console.error('识别错误:', error)
  }

  // 继续下一帧识别
  animationFrameId = requestAnimationFrame(startRecognitionLoop)
}

const drawDetectionBoxes = (results) => {
  const canvas = canvasRef.value
  const video = videoRef.value
  const ctx = canvas.getContext('2d')

  if (!video.videoWidth) return

  // 设置canvas尺寸与视频一致
  canvas.width = video.videoWidth
  canvas.height = video.videoHeight

  // 清空画布
  ctx.clearRect(0, 0, canvas.width, canvas.height)

  // 绘制识别框
  results.forEach(result => {
    const [x, y, width, height] = result.bbox_coordinates.split(',').map(Number)

    ctx.strokeStyle = '#409eff'
    ctx.lineWidth = 2
    ctx.strokeRect(x, y, width, height)

    // 绘制标签
    ctx.fillStyle = '#409eff'
    ctx.fillRect(x, y - 20, 120, 20)

    ctx.fillStyle = '#fff'
    ctx.font = '14px Arial'
    ctx.fillText(
        `${result.category_name} ${(result.confidence * 100).toFixed(1)}%`,
        x + 5,
        y - 5
    )
  })
}

const playRecognitionSound = (results) => {
  // 简单的语音提示实现
  if ('speechSynthesis' in window) {
    const speech = new SpeechSynthesisUtterance(
        `识别到${results.length}个${results[0].category_name}`
    )
    speech.volume = 0.7
    speechSynthesis.speak(speech)
  }
}

// 组件卸载时清理资源
onUnmounted(() => {
  stopRecognition()
})

// 暴露方法给父组件
defineExpose({
  startRecognition,
  stopRecognition
})
</script>

<style scoped>
.real-time-recognition {
  height: 100%;
}

.recognition-card {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.video-container {
  position: relative;
  width: 100%;
  height: 400px;
  background: #000;
  border-radius: 8px;
  overflow: hidden;
}

.video-element {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.overlay-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.placeholder {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  height: 100%;
  color: #999;
}

.results-panel {
  margin-top: 20px;
}

.summary {
  margin-top: 10px;
  text-align: center;
}
</style>