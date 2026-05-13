<template>
  <div class="logs">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>系统日志</span>
          <div class="filter-section">
            <el-select v-model="filterType" placeholder="日志类型" clearable style="width: 150px; margin-right: 10px;">
              <el-option
                v-for="type in logTypes"
                :key="type.value"
                :label="type.label"
                :value="type.value"
              />
            </el-select>
            <el-button type="primary" @click="loadLogs">查询</el-button>
          </div>
        </div>
      </template>
      
      <el-table :data="logs" v-loading="loading" stripe>
        <el-table-column type="index" label="序号" width="80" />
        <el-table-column prop="created_at" label="时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="username" label="用户" width="100" />
        <el-table-column prop="log_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getLogTypeType(row.log_type)">
              {{ row.log_type }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="module" label="模块" width="100" />
        <el-table-column prop="action" label="操作" width="150" />
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
        <el-table-column prop="ip_address" label="IP地址" width="120" />
      </el-table>
      
      <div class="pagination">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import dayjs from 'dayjs'
import { getLogs, getLogTypes } from '@/api/logs'

const logs = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const filterType = ref('')
const logTypes = ref([])

const logTypeMap = {
  login: { type: 'success' },
  logout: { type: 'info' },
  create: { type: 'primary' },
  update: { type: 'warning' },
  delete: { type: 'danger' },
  order: { type: 'success' },
  cancel: { type: 'danger' },
  verify: { type: 'success' },
  system: { type: 'info' }
}

const getLogTypeType = (type) => {
  return logTypeMap[type]?.type || 'info'
}

const formatDateTime = (date) => {
  return date ? dayjs(date).format('YYYY-MM-DD HH:mm:ss') : '-'
}

const loadLogs = async () => {
  loading.value = true
  try {
    const params = {
      skip: (page.value - 1) * pageSize.value,
      limit: pageSize.value
    }
    if (filterType.value) {
      params.log_type = filterType.value
    }
    const res = await getLogs(params)
    logs.value = res
    total.value = res.length
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const loadLogTypes = async () => {
  try {
    const res = await getLogTypes()
    logTypes.value = res
  } catch (error) {
    console.error(error)
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  loadLogs()
}

const handleCurrentChange = (val) => {
  page.value = val
  loadLogs()
}

onMounted(() => {
  loadLogs()
  loadLogTypes()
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
