import { defineStore } from 'pinia'
import { ref } from 'vue'
import { detectionAPI } from '@/api/detection'

export const useDetectionStore = defineStore('detection', () => {
    // 状态
    const detectionStats = ref([])
    const historyRecords = ref([])
    const systemInfo = ref({})
    const currentDetection = ref(null)

    // 动作
    const fetchDetectionData = async () => {
        try {
            const [statsResponse, historyResponse, systemResponse] = await Promise.all([
                detectionAPI.getDetectionStats(),
                detectionAPI.getHistoryRecords(),
                detectionAPI.getSystemInfo()
            ])

            detectionStats.value = statsResponse.data
            historyRecords.value = historyResponse.data
            systemInfo.value = systemResponse.data
        } catch (error) {
            throw new Error('获取数据失败: ' + error.message)
        }
    }

    const detectFromVideoFrame = async (videoElement) => {
        // 创建canvas从视频中捕获帧
        const canvas = document.createElement('canvas')
        const ctx = canvas.getContext('2d')
        canvas.width = videoElement.videoWidth
        canvas.height = videoElement.videoHeight
        ctx.drawImage(videoElement, 0, 0)

        // 将canvas转换为Blob并发送到后端
        return new Promise((resolve) => {
            canvas.toBlob(async (blob) => {
                try {
                    const formData = new FormData()
                    formData.append('image', blob, 'frame.jpg')

                    const response = await detectionAPI.detectImage(formData)
                    resolve(response.data.results)
                } catch (error) {
                    console.error('识别请求失败:', error)
                    resolve([])
                }
            }, 'image/jpeg', 0.8)
        })
    }

    const uploadImage = async (file) => {
        const formData = new FormData()
        formData.append('image', file)

        const response = await detectionAPI.detectImage(formData)
        currentDetection.value = response.data
        return response.data
    }

    return {
        // 状态
        detectionStats,
        historyRecords,
        systemInfo,
        currentDetection,

        // 动作
        fetchDetectionData,
        detectFromVideoFrame,
        uploadImage
    }
})