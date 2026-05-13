import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, getUserInfo, changePassword } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => ['admin', 'system_admin'].includes(userInfo.value?.role))
  const isSystemAdmin = computed(() => userInfo.value?.role === 'system_admin')

  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setUserInfo = (info) => {
    userInfo.value = info
    localStorage.setItem('userInfo', JSON.stringify(info))
  }

  const loginAction = async (credentials) => {
    const res = await login(credentials)
    setToken(res.access_token)
    setUserInfo(res.user)
    return res
  }

  const getUserInfoAction = async () => {
    const res = await getUserInfo()
    setUserInfo(res)
    return res
  }

  const logout = () => {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  const changePasswordAction = async (data) => {
    return await changePassword(data)
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    isSystemAdmin,
    setToken,
    setUserInfo,
    loginAction,
    getUserInfoAction,
    logout,
    changePasswordAction
  }
})
