<template>
  <div class="dashboard-container">
    <el-container>
      <!-- 顶部导航 -->
      <el-header class="header">
        <div class="header-content">
          <div class="header-left">
            <h1>垃圾分类智能识别系统</h1>
          </div>

          <div class="header-center">
            <el-radio-group v-model="activeTab" size="large">
              <el-radio-button value="dashboard">数据看板</el-radio-button>
              <el-radio-button value="history">历史记录</el-radio-button>
              <el-radio-button value="monitor">系统监控</el-radio-button>
            </el-radio-group>
          </div>

          <div class="header-right">
            <!-- 路由跳转实时识别 -->
            <el-button type="primary" @click="goRealtime">
              <el-icon><VideoCamera /></el-icon>
              实时识别
            </el-button>

            <el-button @click="triggerUpload">
              <el-icon><Upload /></el-icon>
              上传图片
            </el-button>

            <input
              ref="fileInput"
              type="file"
              style="display:none"
              accept="image/*"
              @change="onFileChange"
            />
          </div>
        </div>
      </el-header>

      <el-main class="main-content">
        <!-- 数据看板 -->
        <div v-if="activeTab === 'dashboard'">
          <el-row :gutter="20" class="chart-row">
            <el-col :span="12" class="chart-col">
              <StatisticsCharts title="垃圾类型分布" chart-type="pie" />
            </el-col>
            <el-col :span="12" class="chart-col">
              <StatisticsCharts title="识别趋势" chart-type="line" />
            </el-col>
          </el-row>

          <el-row :gutter="20" class="chart-row">
            <el-col :span="12" class="chart-col">
              <StatisticsCharts title="各类垃圾数量对比" chart-type="bar" />
            </el-col>
            <el-col :span="12" class="chart-col">
              <el-card class="stats-card">
                <template #header>
                  <span>今日统计</span>
                </template>
                <div class="stats-content">
                  <el-statistic title="识别次数" :value="68" />
                  <el-statistic title="识别垃圾数" :value="189" />
                  <el-statistic title="平均准确率" :value="93.5" suffix="%" />
                  <el-statistic title="处理时长" :value="2.8" suffix="秒" />
                </div>
              </el-card>
            </el-col>
          </el-row>

          <!-- 上传识别结果展示 -->
          <div v-if="uploadResult" style="margin-top: 20px;">
            <el-card>
              <h3>上传图片识别结果：</h3>
              <p>识别数量：{{ uploadResult.count }}</p>
              <ul>
                <li
                  v-for="(obj, idx) in uploadResult.objects"
                  :key="idx"
                >
                  {{ idx + 1 }}. {{ obj.label }}
                  ({{ (obj.confidence * 100).toFixed(1) }}%)
                </li>
              </ul>
            </el-card>
          </div>
        </div>

        <!-- 历史记录 -->
        <div v-if="activeTab === 'history'" class="tab-content">
          <el-card>
            <div class="placeholder-content">
              <el-icon size="64" color="#409EFF"><Collection /></el-icon>
              <p>历史记录功能开发中...</p>
              <el-button type="primary">查看记录</el-button>
            </div>
          </el-card>
        </div>

        <!-- 系统监控 -->
        <SystemMonitor v-if="activeTab === 'monitor'" />
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import axios from "axios";
import { ElMessage } from "element-plus";

import {
  VideoCamera,
  Upload,
  Collection
} from "@element-plus/icons-vue";

import StatisticsCharts from "@/components/StatisticsCharts.vue";
import SystemMonitor from "@/components/SystemMonitor.vue";

// Router
const router = useRouter();

// 本页 Tab
const activeTab = ref("dashboard");

// 上传相关
const fileInput = ref(null);
const uploadResult = ref(null);

const triggerUpload = () => fileInput.value.click();

const onFileChange = async (e) => {
  const file = e.target.files[0];
  if (!file) return;

  const form = new FormData();
  form.append("image", file);

  ElMessage.info("上传中...");

  try {
    const res = await axios.post("http://127.0.0.1:5000/predict", form, {
      headers: { "Content-Type": "multipart/form-data" }
    });

    uploadResult.value = res.data;
    ElMessage.success("识别成功！");

    activeTab.value = "dashboard";
  } catch (err) {
    console.error(err);
    ElMessage.error("上传失败，后端可能未启动");
  }
};

// ★ ★ ★ 跳转实时识别页面 ★ ★ ★
const goRealtime = () => {
  router.push("/realtime");
};
</script>

<style scoped>
/* ---- 样式保持原样 ---- */
.dashboard-container {
  height: 100vh;
  background: #f5f7fa;
  display: flex;
  flex-direction: column;
}

.header {
  background: #fff;
  box-shadow: 0 2px 4px rgb(0 0 0 / 10%);
  height: 70px;
  padding: 0 20px;
}

.header-content {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left h1 {
  font-size: 22px;
  color: #409eff;
}

.header-center {
  flex: 1;
  display: flex;
  justify-content: center;
}

.header-right {
  display: flex;
  gap: 10px;
}

.main-content {
  padding: 20px;
  flex: 1;
  overflow-y: auto;
}

.placeholder-content {
  height: 400px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;
}
</style>
