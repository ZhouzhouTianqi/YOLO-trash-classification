// src/utils/request.js
import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建axios实例
const request = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:3000/api',
    timeout: 30000,
    headers: {
        'Content-Type': 'application/json'
    }
})

// 请求拦截器
request.interceptors.request.use(
    (config) => {
        // 在发送请求之前做些什么
        const token = localStorage.getItem('token')
        if (token) {
            config.headers.Authorization = `Bearer ${token}`
        }

        // 如果是FormData，删除Content-Type让浏览器自动设置
        if (config.data instanceof FormData) {
            delete config.headers['Content-Type']
        }

        console.log('发送请求:', config.method?.toUpperCase(), config.url)
        return config
    },
    (error) => {
        console.error('请求配置错误:', error)
        return Promise.reject(error)
    }
)

// 响应拦截器
request.interceptors.response.use(
    (response) => {
        // 对响应数据做点什么
        console.log('响应成功:', response.config.url, response.status)
        return response.data
    },
    (error) => {
        // 对响应错误做点什么
        console.error('API请求错误:', error)

        if (error.response) {
            // 服务器返回了错误状态码
            const { status, data } = error.response

            switch (status) {
                case 401:
                    ElMessage.error('未授权，请重新登录')
                    // 可以在这里跳转到登录页
                    break
                case 403:
                    ElMessage.error('拒绝访问')
                    break
                case 404:
                    ElMessage.error('请求的资源不存在')
                    break
                case 500:
                    ElMessage.error('服务器内部错误')
                    break
                default:
                    ElMessage.error(data?.message || `请求失败 (${status})`)
            }
        } else if (error.request) {
            // 请求发送了但没有收到响应
            ElMessage.error('网络错误，请检查网络连接')
        } else {
            // 其他错误
            ElMessage.error('请求配置错误')
        }

        return Promise.reject(error)
    }
)

export default request