<template>
  <div class="kitchen">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>后厨管理</span>
          <div class="filter-section">
            <el-date-picker
              v-model="selectedDate"
              type="date"
              placeholder="选择日期"
              value-format="YYYY-MM-DD"
              style="margin-right: 10px;"
              @change="loadOrders"
            />
            <el-button type="primary" @click="loadOrders">刷新</el-button>
          </div>
        </div>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="8">
          <el-card class="status-card">
            <template #header>
              <span>待处理</span>
              <el-tag type="info">{{ pendingOrders.length }}</el-tag>
            </template>
            <div class="order-list">
              <div
                v-for="order in pendingOrders"
                :key="order.id"
                class="order-item"
                @click="handleOrderClick(order)"
              >
                <div class="order-info">
                  <strong>{{ order.dish_name }}</strong>
                  <span>x{{ order.quantity }}</span>
                </div>
                <div class="order-meta">
                  {{ order.user_name }} - {{ order.department }}
                </div>
              </div>
              <el-empty v-if="pendingOrders.length === 0" description="暂无待处理订单" />
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="8">
          <el-card class="status-card">
            <template #header>
              <span>备餐中</span>
              <el-tag type="warning">{{ preparingOrders.length }}</el-tag>
            </template>
            <div class="order-list">
              <div
                v-for="order in preparingOrders"
                :key="order.id"
                class="order-item"
                @click="handleOrderClick(order)"
              >
                <div class="order-info">
                  <strong>{{ order.dish_name }}</strong>
                  <span>x{{ order.quantity }}</span>
                </div>
                <div class="order-meta">
                  {{ order.user_name }} - {{ order.department }}
                </div>
              </div>
              <el-empty v-if="preparingOrders.length === 0" description="暂无备餐中订单" />
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="8">
          <el-card class="status-card">
            <template #header>
              <span>待取餐</span>
              <el-tag type="success">{{ readyOrders.length }}</el-tag>
            </template>
            <div class="order-list">
              <div
                v-for="order in readyOrders"
                :key="order.id"
                class="order-item"
                @click="handleOrderClick(order)"
              >
                <div class="order-info">
                  <strong>{{ order.dish_name }}</strong>
                  <span>x{{ order.quantity }}</span>
                </div>
                <div class="order-meta">
                  {{ order.user_name }} - {{ order.department }}
                </div>
              </div>
              <el-empty v-if="readyOrders.length === 0" description="暂无待取餐订单" />
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <!-- 订单详情对话框 -->
      <el-dialog
        v-model="orderDialogVisible"
        title="订单详情"
        width="400px"
      >
        <div v-if="selectedOrder" class="order-detail">
          <p><strong>订单号：</strong>{{ selectedOrder.order_no }}</p>
          <p><strong>员工：</strong>{{ selectedOrder.user_name }}</p>
          <p><strong>部门：</strong>{{ selectedOrder.department }}</p>
          <p><strong>菜品：</strong>{{ selectedOrder.dish_name }}</p>
          <p><strong>数量：</strong>{{ selectedOrder.quantity }}</p>
          <p><strong>总价：</strong>¥{{ selectedOrder.total_price?.toFixed(2) }}</p>
          <p><strong>就餐日期：</strong>{{ formatDate(selectedOrder.dining_date) }}</p>
          <p><strong>当前状态：</strong>
            <el-tag :type="getStatusType(selectedOrder.status)">
              {{ getStatusLabel(selectedOrder.status) }}
            </el-tag>
          </p>
          <p v-if="selectedOrder.remark"><strong>备注：</strong>{{ selectedOrder.remark }}</p>
        </div>
        
        <template #footer>
          <el-button @click="orderDialogVisible = false">关闭</el-button>
          <el-button
            v-if="selectedOrder?.status === 'pending'"
            type="primary"
            @click="updateStatus('confirmed')"
          >
            确认订单
          </el-button>
          <el-button
            v-if="selectedOrder?.status === 'confirmed'"
            type="warning"
            @click="updateStatus('preparing')"
          >
            开始备餐
          </el-button>
          <el-button
            v-if="selectedOrder?.status === 'preparing'"
            type="success"
            @click="updateStatus('ready')"
          >
            备餐完成
          </el-button>
          <el-button
            v-if="selectedOrder?.status === 'ready'"
            type="success"
            @click="verifyOrder"
          >
            核销出餐
          </el-button>
        </template>
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import { getKitchenPendingOrders, updateOrderStatus, verifyOrder as apiVerifyOrder } from '@/api/orders'

const selectedDate = ref(dayjs().format('YYYY-MM-DD'))
const orders = ref([])
const loading = ref(false)
const orderDialogVisible = ref(false)
const selectedOrder = ref(null)

const pendingOrders = computed(() => orders.value.filter(o => o.status === 'pending'))
const preparingOrders = computed(() => orders.value.filter(o => o.status === 'preparing'))
const readyOrders = computed(() => orders.value.filter(o => o.status === 'ready'))

const statusMap = {
  pending: { label: '待处理', type: 'info' },
  confirmed: { label: '已确认', type: 'primary' },
  preparing: { label: '备餐中', type: 'warning' },
  ready: { label: '待取餐', type: 'success' },
  completed: { label: '已完成', type: 'success' },
  cancelled: { label: '已取消', type: 'danger' }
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

const loadOrders = async () => {
  loading.value = true
  try {
    const params = {}
    if (selectedDate.value) {
      params.query_date = selectedDate.value
    }
    const res = await getKitchenPendingOrders(params)
    orders.value = res
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleOrderClick = (order) => {
  selectedOrder.value = order
  orderDialogVisible.value = true
}

const updateStatus = async (status) => {
  if (!selectedOrder.value) return
  
  try {
    await updateOrderStatus(selectedOrder.value.id, { status })
    ElMessage.success('状态更新成功')
    orderDialogVisible.value = false
    loadOrders()
  } catch (error) {
    console.error(error)
  }
}

const verifyOrder = async () => {
  if (!selectedOrder.value) return
  
  try {
    await apiVerifyOrder(selectedOrder.value.id)
    ElMessage.success('核销成功')
    orderDialogVisible.value = false
    loadOrders()
  } catch (error) {
    console.error(error)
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

.status-card {
  height: 500px;
}

.status-card :deep(.el-card__header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.order-list {
  height: 420px;
  overflow-y: auto;
}

.order-item {
  padding: 12px;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.3s;
}

.order-item:hover {
  background-color: #f5f7fa;
  border-color: #409EFF;
}

.order-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}

.order-meta {
  font-size: 12px;
  color: #909399;
}

.order-detail p {
  margin: 10px 0;
}
</style>
