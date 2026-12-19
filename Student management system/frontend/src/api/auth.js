import { apiClient } from './client.js'
export const login = async (payload) => (await apiClient.post('/auth/login', payload)).data
export const getMe = async () => (await apiClient.get('/auth/me')).data
export const changePassword = async (payload) => (await apiClient.post('/auth/change-password', payload)).data
