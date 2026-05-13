<template>
  <div class="statistics">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>数据统计</span>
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
            <el-button type="primary" @click="loadStatistics">查询</el-button>
            <el-button @click="exportData">导出Excel</el-button>
          </div>
        </div>
      </template>
      
      <el-tabs v-model="activeTab">
        <el-tab-pane label="菜品销量" name="dishes">
          <el-table :data="dishStats" stripe>
            <el-table-column type="index" label="排名" width="80" />
            <el-table-column prop="dish_name" label="菜品名称" />
            <el-table-column prop="order_count" label="订单数" width="100" />
            <el-table-column prop="total_quantity" label="总份数" width="100" />
            <el-table-column prop="total_amount" label="总金额" width="120">
              <template #default="{ row }">
                ¥{{ row.total_amount?.toFixed(2) }}
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        
        <el-tab-pane label="部门统计" name="departments">
          <el-table :data="departmentStats" stripe>
            <el-table-column type="index" label="序号" width="80" />
            <el-table-column prop="department" label="部门" />
            <el-table-column prop="order_count" label="订单数" width="100" />
            <el-table-column prop="total_quantity" label="总份数" width="100" />
            <el-table-column prop="total_amount" label="总金额" width="120">
              <template #default="{ row }">
                ¥{{ row.total_amount?.toFixed(2) }}
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        
        <el-tab-pane label="每日统计" name="daily">
          <el-table :data="dailyStats" stripe>
            <el-table-column prop="date" label="日期" width="120" />
            <el-table-column prop="order_count" label="订单数" width="100" />
            <el-table-column prop="completed_count" label="完成数" width="100" />
            <el-table-column prop="total_people" label="就餐人数" width="100" />
            <el-table-column prop="total_amount" label="总金额" width="120">
              <template #default="{ row }">
                ¥{{ row.total_amount?.toFixed(2) }}
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import dayjs from 'dayjs'
import { getDishStatistics, getDepartmentStatistics, getDailyStatistics, exportStatistics } from '@/api/statistics'

const activeTab = ref('dishes')
const dateRange = ref([])
const dishStats = ref([])
const departmentStats = ref([])
const dailyStats = ref([])

const loadStatistics = async () => {
  const params = {}
  if (dateRange.value && dateRange.value.length === 2) {
    params.start_date = dateRange.value[0]
    params.end_date = dateRange.value[1]
  }
  
  try {
    const [dishes, departments, daily] = await Promise.all([
      getDishStatistics(params),
      getDepartmentStatistics(params),
      getDailyStatistics(params)
    ])
    dishStats.value = dishes
    departmentStats.value = departments
    dailyStats.value = daily
  } catch (error) {
    console.error(error)
  }
}

const exportData = async () => {
  const params = { type: 'orders' }
  if (dateRange.value && dateRange.value.length === 2) {
    params.start_date = dateRange.value[0]
    params.end_date = dateRange.value[1]
  }
  
  try {
    const blob = await exportStatistics(params)
    const url = window.URL.createObjectURL(new Blob([blob]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `订单统计_${dayjs().format('YYYYMMDD')}.xlsx`)
    document.body.appendChild(link)
    link.click()
    link.remove()
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  const end = dayjs()
  const start = dayjs().subtract(30, 'day')
  dateRange.value = [start.format('YYYY-MM-DD'), end.format('YYYY-MM-DD')]
  loadStatistics()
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
</style>
