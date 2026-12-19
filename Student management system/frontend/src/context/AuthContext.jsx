import { createContext, useContext, useEffect, useState } from 'react'
import { getMe, login as loginRequest } from '../api/auth.js'

const AuthContext = createContext(null)
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [isRestoring, setIsRestoring] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('sms_token')
    if (!token) { setIsRestoring(false); return }
    getMe().then((res) => setUser(res.data)).catch(() => localStorage.removeItem('sms_token')).finally(() => setIsRestoring(false))
  }, [])

  async function login(email, password) {
    const res = await loginRequest({ email, password })
    localStorage.setItem('sms_token', res.data.access_token)
    setUser(res.data.user)
    return res.data.user
  }
  function logout() {
    localStorage.removeItem('sms_token')
    setUser(null)
  }
  return <AuthContext.Provider value={{ user, isRestoring, login, logout }}>{children}</AuthContext.Provider>
}
export function useAuth() { return useContext(AuthContext) }
