<template>
  <div class="order-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>在线订餐</span>
          <el-date-picker
            v-model="selectedDate"
            type="date"
            placeholder="选择就餐日期"
            :disabled-date="disabledDate"
            value-format="YYYY-MM-DD"
            @change="handleDateChange"
          />
        </div>
      </template>
      
      <el-tabs v-model="activeCategory" @tab-change="handleCategoryChange">
        <el-tab-pane
          v-for="category in categories"
          :key="category.id"
          :label="category.name"
          :name="category.id"
        >
          <el-row :gutter="20">
            <el-col
              v-for="dish in filteredDishes"
              :key="dish.id"
              :xs="24"
              :sm="12"
              :md="8"
              :lg="6"
            >
              <el-card class="dish-card" :body-style="{ padding: '0px' }">
                <img
                  :src="dish.image_url || '/default-dish.png'"
                  class="dish-image"
                  @error="handleImageError"
                />
                <div class="dish-info">
                  <h4>{{ dish.name }}</h4>
                  <p class="dish-ingredients">{{ dish.ingredients || '暂无食材介绍' }}</p>
                  <div class="dish-footer">
                    <span class="dish-price">¥{{ dish.price.toFixed(2) }}</span>
                    <span class="dish-stock">库存: {{ dish.stock }}</span>
                  </div>
                  <el-button
                    type="primary"
                    :disabled="dish.stock <= 0 || !selectedDate"
                    @click="handleOrder(dish)"
                    style="width: 100%; margin-top: 10px;"
                  >
                    {{ dish.stock > 0 ? '立即订餐' : '已售罄' }}
                  </el-button>
                </div>
              </el-card>
            </el-col>
          </el-row>
          
          <el-empty v-if="filteredDishes.length === 0" description="该分类暂无菜品" />
        </el-tab-pane>
      </el-tabs>
    </el-card>
    
    <!-- 订餐对话框 -->
    <el-dialog
      v-model="orderDialogVisible"
      title="确认订餐"
      width="400px"
    >
      <div v-if="selectedDish" class="order-confirm">
        <p><strong>菜品：</strong>{{ selectedDish.name }}</p>
        <p><strong>单价：</strong>¥{{ selectedDish.price.toFixed(2) }}</p>
        <p><strong>就餐日期：</strong>{{ selectedDate }}</p>
        
        <el-form :model="orderForm" label-width="80px">
          <el-form-item label="数量">
            <el-input-number v-model="orderForm.quantity" :min="1" :max="selectedDish.stock" />
          </el-form-item>
          <el-form-item label="备注">
            <el-input
              v-model="orderForm.remark"
              type="textarea"
              rows="3"
              placeholder="请输入备注（可选）"
            />
          </el-form-item>
        </el-form>
        
        <div class="order-total">
          <strong>总计：¥{{ (selectedDish.price * orderForm.quantity).toFixed(2) }}</strong>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="orderDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitOrder">
          确认订餐
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import { getCategories } from '@/api/categories'
import { getDishes } from '@/api/dishes'
import { createOrder } from '@/api/orders'

const categories = ref([])
const dishes = ref([])
const activeCategory = ref('')
const selectedDate = ref(dayjs().add(1, 'day').format('YYYY-MM-DD'))
const orderDialogVisible = ref(false)
const selectedDish = ref(null)
const submitting = ref(false)

const orderForm = ref({
  quantity: 1,
  remark: ''
})

const filteredDishes = computed(() => {
  return dishes.value.filter(d => d.category_id === activeCategory.value && d.is_active)
})

const disabledDate = (time) => {
  return time.getTime() < Date.now() - 8.64e7
}

const loadCategories = async () => {
  try {
    const res = await getCategories({ is_active: true })
    categories.value = res
    if (res.length > 0) {
      activeCategory.value = res[0].id
    }
  } catch (error) {
    console.error(error)
  }
}

const loadDishes = async () => {
  try {
    const res = await getDishes({ is_active: true })
    dishes.value = res
  } catch (error) {
    console.error(error)
  }
}

const handleCategoryChange = () => {
  // 分类切换时的处理
}

const handleDateChange = () => {
  // 日期切换时的处理
}

const handleImageError = (e) => {
  e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjE1MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMjAwIiBoZWlnaHQ9IjE1MCIgZmlsbD0iI2YzZjRmNSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0ic2Fucy1zZXJpZiIgZm9udC1zaXplPSIxNCIgZmlsbD0iIzkwOTM5OSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPueUtyDlhajpgIlVPC90ZXh0Pjwvc3ZnPg=='
}

const handleOrder = (dish) => {
  if (!selectedDate.value) {
    ElMessage.warning('请先选择就餐日期')
    return
  }
  selectedDish.value = dish
  orderForm.value = { quantity: 1, remark: '' }
  orderDialogVisible.value = true
}

const submitOrder = async () => {
  if (!selectedDish.value || !selectedDate.value) return
  
  submitting.value = true
  try {
    await createOrder({
      dish_id: selectedDish.value.id,
      quantity: orderForm.value.quantity,
      dining_date: selectedDate.value + 'T00:00:00',
      remark: orderForm.value.remark
    })
    ElMessage.success('订餐成功')
    orderDialogVisible.value = false
    loadDishes()
  } catch (error) {
    console.error(error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  loadCategories()
  loadDishes()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dish-card {
  margin-bottom: 20px;
}

.dish-image {
  width: 100%;
  height: 150px;
  object-fit: cover;
}

.dish-info {
  padding: 14px;
}

.dish-info h4 {
  margin: 0 0 10px 0;
  font-size: 16px;
}

.dish-ingredients {
  font-size: 12px;
  color: #909399;
  margin: 0 0 10px 0;
  height: 36px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.dish-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dish-price {
  font-size: 18px;
  color: #f56c6c;
  font-weight: bold;
}

.dish-stock {
  font-size: 12px;
  color: #909399;
}

.order-confirm p {
  margin: 10px 0;
}

.order-total {
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
  font-size: 18px;
  color: #f56c6c;
  text-align: right;
}
</style>
