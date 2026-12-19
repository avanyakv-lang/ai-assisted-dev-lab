import axios from 'axios'

const baseURL = import.meta.env.VITE_API_URL
export const apiClient = axios.create({ baseURL: baseURL || 'http://localhost:5000/api/v1' })

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('sms_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('sms_token')
      if (window.location.pathname !== '/login') {
        window.location.assign('/login?expired=1')
      }
    }
    return Promise.reject(error)
  },
)
