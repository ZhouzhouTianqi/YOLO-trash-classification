<template>
  <div class="system-monitor">
    <el-row :gutter="20">
      <!-- 系统概览 -->
      <el-col :span="24">
        <el-card class="overview-card">
          <template #header>
            <div class="card-header">
              <span>系统概览</span>
              <el-button @click="refreshSystemInfo">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </template>

          <el-row :gutter="20">
            <el-col :span="6" v-for="item in overviewStats" :key="item.name">
              <div class="overview-item" :style="{ borderLeftColor: item.color }">
                <div class="overview-icon">
                  <el-icon :size="24">{{ item.icon }}</el-icon>
                </div>
                <div class="overview-content">
                  <div class="overview-value">{{ item.value }}</div>
                  <div class="overview-label">{{ item.name }}</div>
                </div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>

      <!-- 资源监控 -->
      <el-col :span="12">
        <el-card class="resource-card">
          <template #header>
            <span>资源使用情况</span>
          </template>

          <div class="resource-charts">
            <!-- CPU使用率 -->
            <div class="resource-item">
              <div class="resource-header">
                <span>CPU使用率</span>
                <span class="resource-value">{{ systemInfo.cpu_usage || 0 }}%</span>
              </div>
              <el-progress
                  :percentage="systemInfo.cpu_usage || 0"
                  :color="getUsageColor(systemInfo.cpu_usage)"
                  :show-text="false"
              />
            </div>

            <!-- 内存使用率 -->
            <div class="resource-item">
              <div class="resource-header">
                <span>内存使用率</span>
                <span class="resource-value">{{ systemInfo.memory_usage || 0 }}%</span>
              </div>
              <el-progress
                  :percentage="systemInfo.memory_usage || 0"
                  :color="getUsageColor(systemInfo.memory_usage)"
                  :show-text="false"
              />
            </div>

            <!-- 磁盘使用率 -->
            <div class="resource-item">
              <div class="resource-header">
                <span>磁盘使用率</span>
                <span class="resource-value">{{ systemInfo.disk_usage || 0 }}%</span>
              </div>
              <el-progress
                  :percentage="systemInfo.disk_usage || 0"
                  :color="getUsageColor(systemInfo.disk_usage)"
                  :show-text="false"
              />
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 模型信息 -->
      <el-col :span="12">
        <el-card class="model-card">
          <template #header>
            <span>模型信息</span>
          </template>

          <el-descriptions :column="1" border>
            <el-descriptions-item label="模型版本">
              <el-tag type="primary">{{ systemInfo.model_version || 'v1.0.0' }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="模型类型">
              {{ systemInfo.model_type || 'YOLOv8' }}
            </el-descriptions-item>
            <el-descriptions-item label="准确率">
              <el-tag :type="getAccuracyType(systemInfo.model_accuracy)">
                {{ ((systemInfo.model_accuracy || 0) * 100).toFixed(1) }}%
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="最后更新时间">
              {{ systemInfo.model_update_time || '2024-01-01' }}
            </el-descriptions-item>
            <el-descriptions-item label="支持类别数">
              {{ systemInfo.supported_categories || 5 }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <!-- 服务状态 -->
      <el-col :span="24">
        <el-card class="service-card">
          <template #header>
            <span>服务状态</span>
          </template>

          <el-table :data="serviceStatus" style="width: 100%">
            <el-table-column prop="name" label="服务名称" width="120" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === '运行中' ? 'success' : 'danger'" size="small">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="uptime" label="运行时间" width="120" />
            <el-table-column prop="response_time" label="响应时间" width="100" />
            <el-table-column prop="last_check" label="最后检测" width="150" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'

const systemInfo = ref({})

// 使用简单的图标名称而不是组件
const overviewStats = ref([
  { name: '系统运行时间', value: '0天', icon: 'Monitor', color: '#409EFF' },
  { name: 'CPU使用率', value: '0%', icon: 'Cpu', color: '#67C23A' },
  { name: '内存使用率', value: '0%', icon: 'Opportunity', color: '#E6A23C' },
  { name: '磁盘使用率', value: '0%', icon: 'DataBoard', color: '#F56C6C' }
])

const serviceStatus = ref([
  {
    name: '识别服务',
    status: '运行中',
    uptime: '5天12小时',
    response_time: '125ms',
    last_check: '2024-01-20 15:30'
  },
  {
    name: '数据库服务',
    status: '运行中',
    uptime: '15天8小时',
    response_time: '15ms',
    last_check: '2024-01-20 15:30'
  },
  {
    name: 'API网关',
    status: '运行中',
    uptime: '2天6小时',
    response_time: '45ms',
    last_check: '2024-01-20 15:30'
  }
])

// 初始化
onMounted(() => {
  loadSystemInfo()
})

const loadSystemInfo = async () => {
  try {
    // 模拟系统信息
    systemInfo.value = {
      cpu_usage: Math.floor(Math.random() * 40) + 20,
      memory_usage: Math.floor(Math.random() * 50) + 30,
      disk_usage: Math.floor(Math.random() * 30) + 40,
      uptime: `${Math.floor(Math.random() * 10) + 1}天${Math.floor(Math.random() * 24)}小时`,
      model_version: 'v1.2.0',
      model_type: 'YOLOv8',
      model_accuracy: (Math.random() * 0.1 + 0.85).toFixed(2),
      model_update_time: '2024-01-15',
      supported_categories: 5
    }
    updateOverviewStats()
  } catch (error) {
    ElMessage.error('获取系统信息失败')
    console.error(error)
  }
}

const updateOverviewStats = () => {
  overviewStats.value = [
    {
      name: '系统运行时间',
      value: systemInfo.value.uptime || '0天',
      //icon: 'Monitor',
      color: '#409EFF'
    },
    {
      name: 'CPU使用率',
      value: `${systemInfo.value.cpu_usage || 0}%`,
      //icon: 'Cpu',
      color: '#67C23A'
    },
    {
      name: '内存使用率',
      value: `${systemInfo.value.memory_usage || 0}%`,
      //icon: 'Opportunity',
      color: '#E6A23C'
    },
    {
      name: '磁盘使用率',
      value: `${systemInfo.value.disk_usage || 0}%`,
      //icon: 'DataBoard',
      color: '#F56C6C'
    }
  ]
}

const refreshSystemInfo = () => {
  loadSystemInfo()
}

const getUsageColor = (usage) => {
  if (usage < 60) return '#67C23A'
  if (usage < 80) return '#E6A23C'
  return '#F56C6C'
}

const getAccuracyType = (accuracy) => {
  if (!accuracy) return 'info'
  if (accuracy > 0.9) return 'success'
  if (accuracy > 0.8) return 'warning'
  return 'danger'
}
</script>

<style scoped>
.system-monitor {
  padding: 0;
}

.overview-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.overview-item {
  display: flex;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #409EFF;
}

.overview-icon {
  margin-right: 15px;
  color: #409EFF;
}

.overview-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 5px;
}

.overview-label {
  font-size: 14px;
  color: #909399;
}

.resource-card,
.model-card,
.service-card {
  margin-bottom: 20px;
  height: 100%;
}

.resource-item {
  margin-bottom: 20px;
}

.resource-item:last-child {
  margin-bottom: 0;
}

.resource-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.resource-value {
  font-weight: bold;
  color: #409EFF;
}
</style>

<style>
/* 全局样式覆盖 - 方案四 */
.system-monitor .el-table .cell {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.system-monitor .el-table th {
  background-color: #f5f7fa;
  font-weight: 600;
}

.system-monitor .el-table td {
  padding: 12px 0;
}

.system-monitor .el-descriptions__label {
  font-weight: 600;
}

.system-monitor .el-descriptions__content {
  color: #606266;
}

.system-monitor .el-card__header {
  background-color: #fafafa;
  border-bottom: 1px solid #e4e7ed;
  padding: 16px 20px;
}

.system-monitor .el-card__header span {
  font-weight: 600;
  color: #303133;
}
</style>