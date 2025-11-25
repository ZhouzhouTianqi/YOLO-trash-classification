<template>
  <el-card class="history-records">
    <template #header>
      <div class="card-header">
        <span>识别历史记录</span>
        <div>
          <el-button type="primary" :icon="Download" @click="handleExport">
            导出报表
          </el-button>
          <el-button :icon="Refresh" @click="refreshData">
            刷新
          </el-button>
        </div>
      </div>
    </template>

    <!-- 筛选条件 -->
    <div class="filter-section">
      <el-form :model="filterForm" inline>
        <el-form-item label="日期范围">
          <el-date-picker
              v-model="filterForm.dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="垃圾类型">
          <el-select v-model="filterForm.category" placeholder="全部类型" clearable>
            <el-option
                v-for="category in garbageCategories"
                :key="category.value"
                :label="category.label"
                :value="category.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 记录表格 -->
    <el-table
        :data="tableData"
        v-loading="loading"
        style="width: 100%"
        @row-click="handleRowClick"
    >
      <el-table-column type="expand">
        <template #default="{ row }">
          <div class="record-detail">
            <h4>识别详情</h4>
            <el-table :data="row.detection_items" size="small">
              <el-table-column prop="category_name" label="垃圾类型" />
              <el-table-column prop="confidence" label="置信度">
                <template #default="{ row: item }">
                  <el-tag :type="getConfidenceType(item.confidence)">
                    {{ (item.confidence * 100).toFixed(1) }}%
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="bbox_coordinates" label="位置坐标" />
            </el-table>
          </div>
        </template>
      </el-table-column>

      <el-table-column prop="record_id" label="记录ID" width="120" />
      <el-table-column prop="detection_time" label="识别时间" width="180">
        <template #default="{ row }">
          {{ formatDateTime(row.detection_time) }}
        </template>
      </el-table-column>
      <el-table-column prop="item_count" label="垃圾数量" width="100">
        <template #default="{ row }">
          <el-tag type="info">{{ row.item_count }} 个</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="categories" label="主要类别" width="120">
        <template #default="{ row }">
          <el-tag v-for="cat in row.categories?.slice(0, 2)" :key="cat" size="small" class="category-tag">
            {{ cat }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="avg_confidence" label="平均置信度" width="120">
        <template #default="{ row }">
          {{ (row.avg_confidence * 100).toFixed(1) }}%
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click.stop="handleViewDetail(row)">
            查看详情
          </el-button>
          <el-button link type="danger" @click.stop="handleDelete(row)">
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-section">
      <el-pagination
          v-model:current-page="pagination.currentPage"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
      />
    </div>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="识别记录详情" width="800px">
      <RecordDetail :record="currentRecord" v-if="currentRecord" />
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download, Refresh } from '@element-plus/icons-vue'
import { useDetectionStore } from '@/stores/detection'
import RecordDetail from './RecordDetail.vue'

const detectionStore = useDetectionStore()

const loading = ref(false)
const detailVisible = ref(false)
const currentRecord = ref(null)
const tableData = ref([])

const garbageCategories = ref([
  { label: '可回收物', value: 'recyclable' },
  { label: '厨余垃圾', value: 'kitchen' },
  { label: '有害垃圾', value: 'hazardous' },
  { label: '其他垃圾', value: 'other' }
])

const filterForm = ref({
  dateRange: [],
  category: ''
})

const pagination = ref({
  currentPage: 1,
  pageSize: 10,
  total: 0
})

// 初始化数据
onMounted(() => {
  loadTableData()
})

const loadTableData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.currentPage,
      page_size: pagination.value.pageSize,
      ...buildFilterParams()
    }

    await detectionStore.fetchHistoryRecords(params)
    tableData.value = detectionStore.historyRecords
    pagination.value.total = detectionStore.historyTotal || 0
  } catch (error) {
    ElMessage.error('加载历史记录失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

const buildFilterParams = () => {
  const params = {}
  if (filterForm.value.dateRange?.length === 2) {
    params.start_date = filterForm.value.dateRange[0]
    params.end_date = filterForm.value.dateRange[1]
  }
  if (filterForm.value.category) {
    params.category = filterForm.value.category
  }
  return params
}

const handleSearch = () => {
  pagination.value.currentPage = 1
  loadTableData()
}

const handleReset = () => {
  filterForm.value = {
    dateRange: [],
    category: ''
  }
  handleSearch()
}

const handleSizeChange = (newSize) => {
  pagination.value.pageSize = newSize
  loadTableData()
}

const handleCurrentChange = (newPage) => {
  pagination.value.currentPage = newPage
  loadTableData()
}

const handleRowClick = (row) => {
  // 行点击事件，可以展开详情
  console.log('查看记录:', row)
}

const handleViewDetail = (row) => {
  currentRecord.value = row
  detailVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
        `确定要删除记录 ${row.record_id} 吗？此操作不可恢复。`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
        }
    )

    // 调用删除API
    await detectionStore.deleteHistoryRecord(row.record_id)
    ElMessage.success('删除成功')
    loadTableData() // 重新加载数据
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleExport = async () => {
  try {
    loading.value = true
    const params = buildFilterParams()
    await detectionStore.exportReport(params)
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  } finally {
    loading.value = false
  }
}

const refreshData = () => {
  loadTableData()
}

const getConfidenceType = (confidence) => {
  if (confidence > 0.8) return 'success'
  if (confidence > 0.6) return 'warning'
  return 'danger'
}

const formatDateTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return date.toLocaleString('zh-CN')
}
</script>

<style scoped>
.history-records {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  margin-bottom: 20px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 4px;
}

.record-detail {
  padding: 10px;
}

.record-detail h4 {
  margin-bottom: 10px;
  color: #409EFF;
}

.pagination-section {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.category-tag {
  margin-right: 4px;
  margin-bottom: 4px;
}
</style>

<style>
/* 全局样式覆盖 */
.history-records .el-table__row {
  cursor: pointer;
}

.history-records .el-table__row:hover {
  background-color: #f5f7fa;
}

.history-records .el-table .el-table__cell {
  padding: 12px 0;
}

.history-records .el-form-item__label {
  font-weight: 500;
}

.history-records .el-pagination {
  padding: 16px 0;
}
</style>