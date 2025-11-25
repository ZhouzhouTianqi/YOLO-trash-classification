import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import 'element-plus/dist/index.css'

import App from './App.vue'
import router from './router'

console.log('🚀 main.js 开始执行')

try {
    const app = createApp(App)
    console.log('✅ Vue应用实例创建成功')

    const pinia = createPinia()
    console.log('✅ Pinia实例创建成功')

    // 注册所有Element Plus图标
    let iconCount = 0
    for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
        app.component(key, component)
        iconCount++
    }
    console.log(`✅ 注册了 ${iconCount} 个图标`)

    // 使用插件
    app.use(pinia)
    app.use(router)
    app.use(ElementPlus)
    console.log('✅ 所有插件注册成功')

    // 应用挂载后的处理
    app.mount('#app')
    console.log('✅ Vue应用挂载成功')

    // 应用挂载后隐藏加载界面
    setTimeout(() => {
        const loadingElement = document.getElementById('app-loading')
        if (loadingElement) {
            loadingElement.style.display = 'none'
            console.log('✅ 加载界面已隐藏')
        }
    }, 500)

} catch (error) {
    console.error('❌ main.js 执行出错:', error)

    const loadingElement = document.getElementById('app-loading')
    if (loadingElement) {
        loadingElement.innerHTML = `
      <div style="color: red; font-size: 16px; margin-bottom: 20px;">应用启动失败</div>
      <div style="font-size: 14px; color: #ff9999;">错误: ${error.message}</div>
      <div style="margin-top: 20px; font-size: 12px; color: #ccc;">请查看控制台获取详细信息</div>
    `
    }
}