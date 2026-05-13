import request from '@/utils/request'

export const getMyOrders = (params) => {
  return request({
    url: '/orders/my',
    method: 'get',
    params
  })
}

export const getAllOrders = (params) => {
  return request({
    url: '/orders',
    method: 'get',
    params
  })
}

export const createOrder = (data) => {
  return request({
    url: '/orders',
    method: 'post',
    data
  })
}

export const cancelOrder = (id, data) => {
  return request({
    url: `/orders/${id}/cancel`,
    method: 'post',
    data
  })
}

export const verifyOrder = (id) => {
  return request({
    url: `/orders/${id}/verify`,
    method: 'post'
  })
}

export const updateOrderStatus = (id, data) => {
  return request({
    url: `/orders/${id}/status`,
    method: 'put',
    data
  })
}

export const getDailyStatistics = (params) => {
  return request({
    url: '/orders/statistics/daily',
    method: 'get',
    params
  })
}

export const getKitchenPendingOrders = (params) => {
  return request({
    url: '/orders/kitchen/pending',
    method: 'get',
    params
  })
}

export const getUnverifiedOrdersAlert = (params) => {
  return request({
    url: '/orders/alerts/unverified',
    method: 'get',
    params
  })
}
