import request from '@/utils/request'

export const getDishes = (params) => {
  return request({
    url: '/dishes',
    method: 'get',
    params
  })
}

export const createDish = (data) => {
  return request({
    url: '/dishes',
    method: 'post',
    data
  })
}

export const updateDish = (id, data) => {
  return request({
    url: `/dishes/${id}`,
    method: 'put',
    data
  })
}

export const deleteDish = (id) => {
  return request({
    url: `/dishes/${id}`,
    method: 'delete'
  })
}

export const uploadDishImage = (id, file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  return request({
    url: `/dishes/${id}/upload-image`,
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
