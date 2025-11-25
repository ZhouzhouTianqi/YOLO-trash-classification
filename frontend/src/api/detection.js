import request from '@/utils/request'

export const detectionAPI = {
    // 获取识别统计
    getDetectionStats() {
        return request.get('/api/detection/stats')
    },

    // 获取历史记录
    getHistoryRecords(params = {}) {
        return request.get('/api/detection/history', { params })
    },

    // 获取系统信息
    getSystemInfo() {
        return request.get('/api/system/info')
    },

    // 图片识别
    detectImage(formData) {
        return request.post('/api/detection/detect', formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        })
    },

    // 导出报表
    exportReport(params) {
        return request.get('/api/detection/export', {
            params,
            responseType: 'blob'
        })
    }
}