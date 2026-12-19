import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
export default function ProtectedRoute({ allowedRoles }) {
  const { user, isRestoring } = useAuth()
  const location = useLocation()
  if (isRestoring) return <div className="page-loading">Restoring session…</div>
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  if (allowedRoles && !allowedRoles.includes(user.role)) return <Navigate to={user.role === 'admin' ? '/dashboard' : '/me'} replace />
  return <Outlet />
}
