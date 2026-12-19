import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
export default function RoleRedirect() {
  const { user, isRestoring } = useAuth()
  if (isRestoring) return <div className="page-loading">Loading…</div>
  if (!user) return <Navigate to="/login" replace />
  return <Navigate to={user.role === 'admin' ? '/dashboard' : '/me'} replace />
}
