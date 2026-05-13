import request from '@/utils/request'

export const getLogs = (params) => {
  return request({
    url: '/logs',
    method: 'get',
    params
  })
}

export const getLogTypes = () => {
  return request({
    url: '/logs/types',
    method: 'get'
  })
}
