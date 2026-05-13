<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon" style="background: #409EFF;">
            <el-icon><Document /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.today?.orders || 0 }}</div>
            <div class="stat-label">今日订单</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon" style="background: #67C23A;">
            <el-icon><CircleCheck /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.today?.completed || 0 }}</div>
            <div class="stat-label">今日完成</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon" style="background: #E6A23C;">
            <el-icon><Money /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">¥{{ stats.today?.amount?.toFixed(2) || '0.00' }}</div>
            <div class="stat-label">今日金额</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon" style="background: #F56C6C;">
            <el-icon><Timer /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.pending_orders || 0 }}</div>
            <div class="stat-label">待处理订单</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>本周统计</span>
          </template>
          <div class="week-stats">
            <div class="week-item">
              <div class="week-value">{{ stats.week?.orders || 0 }}</div>
              <div class="week-label">本周订单</div>
            </div>
            <div class="week-item">
              <div class="week-value">¥{{ stats.week?.amount?.toFixed(2) || '0.00' }}</div>
              <div class="week-label">本周金额</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>系统概览</span>
          </template>
          <div class="system-stats">
            <div class="system-item">
              <div class="system-value">{{ stats.total_users || 0 }}</div>
              <div class="system-label">总用户数</div>
            </div>
            <div class="system-item">
              <div class="system-value">{{ stats.total_dishes || 0 }}</div>
              <div class="system-label">菜品数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;" v-if="userStore.isAdmin">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" @click="$router.push('/orders')">
              <el-icon><DocumentChecked /></el-icon>
              订单管理
            </el-button>
            <el-button type="success" @click="$router.push('/dishes')">
              <el-icon><Dish /></el-icon>
              菜品管理
            </el-button>
            <el-button type="warning" @click="$router.push('/kitchen')">
              <el-icon><KnifeFork /></el-icon>
              后厨管理
            </el-button>
            <el-button type="info" @click="$router.push('/statistics')">
              <el-icon><TrendCharts /></el-icon>
              数据统计
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/store/user'
import { getDashboardStatistics } from '@/api/statistics'

const userStore = useUserStore()
const stats = ref({})

const loadStats = async () => {
  try {
    const res = await getDashboardStatistics()
    stats.value = res
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  loadStats()
})
</script>

<style scoped>
.stat-card {
  display: flex;
  align-items: center;
  padding: 10px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 28px;
  margin-right: 15px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.week-stats, .system-stats {
  display: flex;
  justify-content: space-around;
  padding: 20px 0;
}

.week-item, .system-item {
  text-align: center;
}

.week-value, .system-value {
  font-size: 32px;
  font-weight: bold;
  color: #409EFF;
}

.week-label, .system-label {
  font-size: 14px;
  color: #909399;
  margin-top: 10px;
}

.quick-actions {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.quick-actions .el-button {
  display: flex;
  align-items: center;
  gap: 5px;
}
</style>
