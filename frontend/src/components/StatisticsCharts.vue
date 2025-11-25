<template>
  <el-card class="chart-card">
    <template #header>
      <div class="card-header">
        <span>{{ title }}</span>
        <el-select v-model="timeRange" size="small" @change="handleTimeRangeChange">
          <el-option label="今日" value="today" />
          <el-option label="本周" value="week" />
          <el-option label="本月" value="month" />
          <el-option label="全年" value="year" />
        </el-select>
      </div>
    </template>

    <div class="chart-container">
      <!-- 图表区域 -->
      <div
          ref="chartRef"
          class="chart"
          v-loading="loading"
      ></div>

      <!-- 数据汇总 -->
      <div class="stats-summary" v-if="summaryData && summaryData.length > 0">
        <el-row :gutter="20">
          <el-col :span="6" v-for="stat in summaryData" :key="stat.name">
            <div class="stat-item">
              <div class="stat-value">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.name }}</div>
            </div>
          </el-col>
        </el-row>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  title: {
    type: String,
    default: '统计图表'
  },
  chartType: {
    type: String,
    default: 'pie'
  }
})

const timeRange = ref('week')
const loading = ref(false)
const chartRef = ref(null)

let chart = null
const summaryData = ref([])

// 初始化图表
onMounted(() => {
  nextTick(() => {
    initChart()
    loadChartData()
  })
})

// 监听图表类型变化
watch(() => props.chartType, () => {
  nextTick(() => {
    loadChartData()
  })
})

// 清理图表实例
onUnmounted(() => {
  chart?.dispose()
})

const initChart = () => {
  if (chartRef.value) {
    chart = echarts.init(chartRef.value)
    window.addEventListener('resize', handleResize)
  }
}

const handleResize = () => {
  chart?.resize()
}

const handleTimeRangeChange = () => {
  loadChartData()
}

const loadChartData = () => {
  loading.value = true

  setTimeout(() => {
    updateSummary()

    switch (props.chartType) {
      case 'pie':
        renderPieChart()
        break
      case 'line':
        renderLineChart()
        break
      case 'bar':
        renderBarChart()
        break
    }

    loading.value = false
  }, 500)
}

const updateSummary = () => {
  if (props.chartType === 'pie') {
    summaryData.value = [
      { name: '总识别次数', value: '156' },
      { name: '识别垃圾数', value: '423' },
      { name: '平均准确率', value: '92.5%' },
      { name: '主要类别', value: '可回收物' }
    ]
  } else {
    summaryData.value = [
      { name: '今日识别', value: '23' },
      { name: '本周识别', value: '156' },
      { name: '本月识别', value: '589' },
      { name: '准确率', value: '94.2%' }
    ]
  }
}

const renderPieChart = () => {
  if (!chart) return

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'middle',
      type: 'scroll',
      textStyle: {
        fontSize: 12
      }
    },
    series: [
      {
        name: '垃圾类型',
        type: 'pie',
        radius: ['45%', '75%'],
        center: ['40%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 8,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: false
        },
        data: [
          { value: 135, name: '可回收物', itemStyle: { color: '#409EFF' } },
          { value: 110, name: '厨余垃圾', itemStyle: { color: '#67C23A' } },
          { value: 84, name: '有害垃圾', itemStyle: { color: '#F56C6C' } },
          { value: 65, name: '其他垃圾', itemStyle: { color: '#909399' } },
          { value: 54, name: '电子垃圾', itemStyle: { color: '#E6A23C' } }
        ]
      }
    ]
  }

  chart.setOption(option)
}

const renderLineChart = () => {
  if (!chart) return

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    legend: {
      data: ['识别次数', '垃圾数量'],
      bottom: 0,
      textStyle: {
        fontSize: 12
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
      axisLabel: {
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        fontSize: 12
      }
    },
    series: [
      {
        name: '识别次数',
        type: 'line',
        smooth: true,
        data: [45, 52, 38, 65, 72, 48, 56],
        itemStyle: {
          color: '#409EFF'
        },
        lineStyle: {
          color: '#409EFF',
          width: 3
        },
        symbolSize: 6
      },
      {
        name: '垃圾数量',
        type: 'line',
        smooth: true,
        data: [120, 142, 101, 184, 190, 130, 150],
        itemStyle: {
          color: '#67C23A'
        },
        lineStyle: {
          color: '#67C23A',
          width: 3
        },
        symbolSize: 6
      }
    ]
  }

  chart.setOption(option)
}

const renderBarChart = () => {
  if (!chart) return

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['可回收物', '厨余垃圾', '有害垃圾', '其他垃圾'],
      axisLabel: {
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        fontSize: 12
      }
    },
    series: [
      {
        name: '识别数量',
        type: 'bar',
        barWidth: '50%',
        data: [
          { value: 135, itemStyle: { color: '#409EFF' } },
          { value: 110, itemStyle: { color: '#67C23A' } },
          { value: 84, itemStyle: { color: '#F56C6C' } },
          { value: 65, itemStyle: { color: '#909399' } }
        ],
        label: {
          show: true,
          position: 'top',
          fontSize: 12
        }
      }
    ]
  }

  chart.setOption(option)
}
</script>

<style scoped>
.chart-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.chart-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0; /* 重要：防止flex容器溢出 */
}

.chart {
  flex: 1;
  width: 100%;
  min-height: 200px; /* 确保图表有最小高度 */
}

.stats-summary {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #e4e7ed;
  flex-shrink: 0;
}

.stat-item {
  text-align: center;
  padding: 8px;
}

.stat-value {
  font-size: 18px;
  font-weight: bold;
  color: #409EFF;
  margin-bottom: 4px;
  line-height: 1.2;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  line-height: 1.2;
}

/* 响应式调整 */
@media (max-width: 1200px) {
  .stat-value {
    font-size: 16px;
  }

  .stat-label {
    font-size: 11px;
  }
}
</style>