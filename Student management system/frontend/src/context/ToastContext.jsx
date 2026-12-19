import { createContext, useContext, useState } from 'react'
const ToastContext = createContext(null)
export function ToastProvider({ children }) {
  const [toast, setToast] = useState(null)
  function notify(message, type = 'success') {
    setToast({ message, type })
    window.setTimeout(() => setToast(null), 4000)
  }
  return <ToastContext.Provider value={{ notify }}>
    {children}
    {toast && <div className={`toast toast--${toast.type}`} role={toast.type === 'error' ? 'alert' : 'status'}>{toast.message}</div>}
  </ToastContext.Provider>
}
export function useToast() { return useContext(ToastContext) }
