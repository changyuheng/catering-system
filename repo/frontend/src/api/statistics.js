import request from '@/utils/request'

export const getDashboardStatistics = () => {
  return request({
    url: '/statistics/dashboard',
    method: 'get'
  })
}

export const getDishStatistics = (params) => {
  return request({
    url: '/statistics/dishes',
    method: 'get',
    params
  })
}

export const getDepartmentStatistics = (params) => {
  return request({
    url: '/statistics/departments',
    method: 'get',
    params
  })
}

export const getDailyStatistics = (params) => {
  return request({
    url: '/statistics/daily',
    method: 'get',
    params
  })
}

export const exportStatistics = (params) => {
  return request({
    url: '/statistics/export',
    method: 'get',
    params,
    responseType: 'blob'
  })
}
