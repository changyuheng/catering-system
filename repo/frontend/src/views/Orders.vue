<template>
  <div class="orders">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>订单管理</span>
          <div class="filter-section">
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              style="margin-right: 10px;"
            />
            <el-select v-model="filterStatus" placeholder="订单状态" clearable style="width: 120px; margin-right: 10px;">
              <el-option label="待处理" value="pending" />
              <el-option label="已确认" value="confirmed" />
              <el-option label="备餐中" value="preparing" />
              <el-option label="待取餐" value="ready" />
              <el-option label="已完成" value="completed" />
              <el-option label="已取消" value="cancelled" />
            </el-select>
            <el-button type="primary" @click="loadOrders">查询</el-button>
          </div>
        </div>
      </template>
      
      <el-table :data="orders" v-loading="loading" stripe>
        <el-table-column prop="order_no" label="订单号" width="150" />
        <el-table-column prop="user_name" label="员工" width="100" />
        <el-table-column prop="department" label="部门" width="120" />
        <el-table-column prop="dish_name" label="菜品" width="120" />
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column prop="total_price" label="总价" width="100">
          <template #default="{ row }">
            ¥{{ row.total_price?.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column prop="dining_date" label="就餐日期" width="120">
          <template #default="{ row }">
            {{ formatDate(row.dining_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" show-overflow-tooltip />
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="canVerify(row)"
              type="success"
              size="small"
              @click="handleVerify(row)"
            >
              核销
            </el-button>
            <el-button
              v-if="canUpdateStatus(row)"
              type="primary"
              size="small"
              @click="handleUpdateStatus(row)"
            >
              更新状态
            </el-button>
            <el-button
              v-if="canCancel(row)"
              type="danger"
              size="small"
              @click="handleCancel(row)"
            >
              取消
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    
    <!-- 更新状态对话框 -->
    <el-dialog
      v-model="statusDialogVisible"
      title="更新订单状态"
      width="400px"
    >
      <el-form label-width="100px">
        <el-form-item label="新状态">
          <el-select v-model="newStatus" placeholder="请选择状态" style="width: 100%;">
            <el-option label="待处理" value="pending" />
            <el-option label="已确认" value="confirmed" />
            <el-option label="备餐中" value="preparing" />
            <el-option label="待取餐" value="ready" />
            <el-option label="已完成" value="completed" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="statusDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitStatusUpdate">
          确定
        </el-button>
      </template>
    </el-dialog>
    
    <!-- 取消订单对话框 -->
    <el-dialog
      v-model="cancelDialogVisible"
      title="取消订单"
      width="400px"
    >
      <el-form :model="cancelForm" label-width="80px">
        <el-form-item label="取消原因">
          <el-input
            v-model="cancelForm.reason"
            type="textarea"
            rows="3"
            placeholder="请输入取消原因（可选）"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="cancelDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitCancel">
          确认取消
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'
import { getAllOrders, verifyOrder, updateOrderStatus, cancelOrder } from '@/api/orders'

const orders = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dateRange = ref([])
const filterStatus = ref('')

const statusDialogVisible = ref(false)
const cancelDialogVisible = ref(false)
const newStatus = ref('')
const currentOrder = ref(null)
const submitting = ref(false)
const cancelForm = ref({ reason: '' })

const statusMap = {
  pending: { label: '待处理', type: 'info' },
  confirmed: { label: '已确认', type: 'primary' },
  preparing: { label: '备餐中', type: 'warning' },
  ready: { label: '待取餐', type: 'success' },
  completed: { label: '已完成', type: 'success' },
  cancelled: { label: '已取消', type: 'danger' },
  expired: { label: '已过期', type: 'info' }
}

const getStatusLabel = (status) => {
  return statusMap[status]?.label || status
}

const getStatusType = (status) => {
  return statusMap[status]?.type || 'info'
}

const formatDate = (date) => {
  return date ? dayjs(date).format('YYYY-MM-DD') : '-'
}

const formatDateTime = (date) => {
  return date ? dayjs(date).format('YYYY-MM-DD HH:mm') : '-'
}

const canVerify = (order) => {
  return !['cancelled', 'completed', 'expired'].includes(order.status)
}

const canUpdateStatus = (order) => {
  return !['cancelled', 'completed', 'expired'].includes(order.status)
}

const canCancel = (order) => {
  return ['pending', 'confirmed'].includes(order.status)
}

const loadOrders = async () => {
  loading.value = true
  try {
    const params = {
      skip: (page.value - 1) * pageSize.value,
      limit: pageSize.value
    }
    if (filterStatus.value) {
      params.status = filterStatus.value
    }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await getAllOrders(params)
    orders.value = res
    total.value = res.length
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  loadOrders()
}

const handleCurrentChange = (val) => {
  page.value = val
  loadOrders()
}

const handleVerify = (order) => {
  ElMessageBox.confirm(`确定要核销订单 "${order.order_no}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await verifyOrder(order.id)
      ElMessage.success('核销成功')
      loadOrders()
    } catch (error) {
      console.error(error)
    }
  })
}

const handleUpdateStatus = (order) => {
  currentOrder.value = order
  newStatus.value = order.status
  statusDialogVisible.value = true
}

const submitStatusUpdate = async () => {
  if (!currentOrder.value || !newStatus.value) return
  
  submitting.value = true
  try {
    await updateOrderStatus(currentOrder.value.id, { status: newStatus.value })
    ElMessage.success('状态更新成功')
    statusDialogVisible.value = false
    loadOrders()
  } catch (error) {
    console.error(error)
  } finally {
    submitting.value = false
  }
}

const handleCancel = (order) => {
  currentOrder.value = order
  cancelForm.value = { reason: '' }
  cancelDialogVisible.value = true
}

const submitCancel = async () => {
  if (!currentOrder.value) return
  
  submitting.value = true
  try {
    await cancelOrder(currentOrder.value.id, { reason: cancelForm.value.reason })
    ElMessage.success('订单已取消')
    cancelDialogVisible.value = false
    loadOrders()
  } catch (error) {
    console.error(error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  loadOrders()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  display: flex;
  align-items: center;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
