import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api'

export let accessToken = null

export function setAccessToken(token) {
  accessToken = token
}

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    const url = original?.url || ''
    const isAuthRequest = /\/auth\/(login|register|refresh)/.test(url)

    if (error.response?.status !== 401 || original?._retry || isAuthRequest) {
      return Promise.reject(error)
    }

    const refresh = sessionStorage.getItem('evently_refresh')

    if (!refresh) {
      setAccessToken(null)
      return Promise.reject(error)
    }

    original._retry = true

    try {
      const response = await axios.post(`${BASE_URL}/auth/refresh`, { refresh })
      setAccessToken(response.data.access)
      original.headers.Authorization = `Bearer ${response.data.access}`
      return api(original)
    } catch (refreshError) {
      setAccessToken(null)
      sessionStorage.removeItem('evently_refresh')
      window.dispatchEvent(new Event('evently:session-expired'))
      return Promise.reject(refreshError)
    }
  },
)