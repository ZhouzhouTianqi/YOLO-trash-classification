<template>
  <div class="record-detail">
    <!-- 基本信息 -->
    <el-descriptions title="识别记录基本信息" :column="2" border>
      <el-descriptions-item label="记录ID">
        <el-tag type="primary">{{ record.record_id }}</el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="识别时间">
        {{ formatDateTime(record.detection_time) }}
      </el-descriptions-item>
      <el-descriptions-item label="垃圾数量">
        <el-tag type="info">{{ record.item_count }} 个</el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="平均置信度">
        <el-tag :type="getConfidenceType(record.avg_confidence)">
          {{ (record.avg_confidence * 100).toFixed(1) }}%
        </el-tag>
      </el-descriptions-item>
    </el-descriptions>

    <!-- 识别结果详情 -->
    <div class="results-section">
      <h3>识别结果详情</h3>
      <el-table
          :data="record.detection_items"
          stripe
          style="width: 100%"
          empty-text="暂无识别结果"
      >
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="category_name" label="垃圾类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getCategoryType(row.category_name)" effect="light">
              {{ row.category_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="confidence" label="置信度" width="120">
          <template #default="{ row }">
            <div class="confidence-display">
              <el-progress
                  :percentage="row.confidence * 100"
                  :show-text="false"
                  :color="getConfidenceColor(row.confidence)"
                  style="width: 80px; margin-right: 10px;"
              />
              <span>{{ (row.confidence * 100).toFixed(1) }}%</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="bbox_coordinates" label="位置坐标">
          <template #default="{ row }">
            <el-tag v-if="row.bbox_coordinates" size="small">
              {{ row.bbox_coordinates }}
            </el-tag>
            <span v-else class="no-coordinates">无坐标信息</span>
          </template>
        </el-table-column>
        <el-table-column label="识别质量" width="100">
          <template #default="{ row }">
            <el-tag
                :type="getQualityType(row.confidence)"
                size="small"
            >
              {{ getQualityText(row.confidence) }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 类别统计 -->
    <div class="category-stats" v-if="categoryStats.length > 0">
      <h3>类别统计</h3>
      <el-row :gutter="20">
        <el-col :span="6" v-for="stat in categoryStats" :key="stat.category">
          <div class="stat-card">
            <div class="stat-icon">
              <el-icon :size="24" :color="getCategoryColor(stat.category)">
                <Collection />
              </el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stat.count }}</div>
              <div class="stat-label">{{ stat.category }}</div>
              <div class="stat-percentage">
                {{ ((stat.count / record.item_count) * 100).toFixed(1) }}%
              </div>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 操作按钮 -->
    <div class="action-buttons">
      <el-button type="primary" :icon="Printer" @click="handlePrint">
        打印报告
      </el-button>
      <el-button :icon="Download" @click="handleExport">
        导出数据
      </el-button>
      <el-button :icon="Share" @click="handleShare">
        分享结果
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Collection, Printer, Download, Share } from '@element-plus/icons-vue'

const props = defineProps({
  record: {
    type: Object,
    required: true,
    default: () => ({})
  }
})

// 计算类别统计
const categoryStats = computed(() => {
  if (!props.record.detection_items) return []

  const stats = {}
  props.record.detection_items.forEach(item => {
    if (stats[item.category_name]) {
      stats[item.category_name]++
    } else {
      stats[item.category_name] = 1
    }
  })

  return Object.entries(stats).map(([category, count]) => ({
    category,
    count
  })).sort((a, b) => b.count - a.count)
})

// 格式化日期时间
const formatDateTime = (timestamp) => {
  if (!timestamp) return '未知时间'
  try {
    const date = new Date(timestamp)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    })
  } catch (error) {
    return '时间格式错误'
  }
}

// 获取置信度类型
const getConfidenceType = (confidence) => {
  if (confidence > 0.8) return 'success'
  if (confidence > 0.6) return 'warning'
  return 'danger'
}

// 获取置信度颜色
const getConfidenceColor = (confidence) => {
  if (confidence > 0.8) return '#67C23A'
  if (confidence > 0.6) return '#E6A23C'
  return '#F56C6C'
}

// 获取类别类型
const getCategoryType = (category) => {
  const typeMap = {
    '可回收物': 'primary',
    '厨余垃圾': 'success',
    '有害垃圾': 'danger',
    '其他垃圾': 'info',
    '电子垃圾': 'warning'
  }
  return typeMap[category] || 'info'
}

// 获取类别颜色
const getCategoryColor = (category) => {
  const colorMap = {
    '可回收物': '#409EFF',
    '厨余垃圾': '#67C23A',
    '有害垃圾': '#F56C6C',
    '其他垃圾': '#909399',
    '电子垃圾': '#E6A23C'
  }
  return colorMap[category] || '#409EFF'
}

// 获取识别质量类型
const getQualityType = (confidence) => {
  if (confidence > 0.9) return 'success'
  if (confidence > 0.7) return 'warning'
  return 'danger'
}

// 获取识别质量文本
const getQualityText = (confidence) => {
  if (confidence > 0.9) return '优秀'
  if (confidence > 0.7) return '良好'
  if (confidence > 0.5) return '一般'
  return '较差'
}

// 处理打印
const handlePrint = () => {
  ElMessage.info('打印功能开发中...')
  // 实际项目中可以调用浏览器的打印功能
  // window.print()
}

// 处理导出
const handleExport = () => {
  ElMessage.info('导出功能开发中...')
  // 实际项目中可以导出为CSV或Excel
}

// 处理分享
const handleShare = () => {
  ElMessage.info('分享功能开发中...')
  // 实际项目中可以调用分享API
}
</script>

<style scoped>
.record-detail {
  padding: 0;
}

/* 使用自定义属性来覆盖 Element Plus 样式 */
.record-detail :global(.el-descriptions__title) {
  font-size: 16px;
  color: #409EFF;
}

.record-detail :global(.el-descriptions__body) {
  background-color: #fafafa;
}

.results-section h3 {
  margin-bottom: 16px;
  color: #409EFF;
  font-size: 16px;
}

.category-stats h3 {
  margin-bottom: 16px;
  color: #409EFF;
  font-size: 16px;
}

.confidence-display {
  display: flex;
  align-items: center;
}

.no-coordinates {
  color: #C0C4CC;
  font-style: italic;
}

.action-buttons {
  margin-top: 24px;
  text-align: center;
  padding-top: 16px;
  border-top: 1px solid #E4E7ED;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #409EFF;
}

.stat-icon {
  margin-right: 12px;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin: 4px 0;
}

.stat-percentage {
  font-size: 12px;
  color: #409EFF;
  font-weight: bold;
}
</style>