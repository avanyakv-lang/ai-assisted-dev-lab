import { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext.jsx'
export default function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)
  const adminLinks = [['/dashboard', 'Dashboard'], ['/students', 'Students'], ['/courses', 'Courses'], ['/attendance', 'Attendance'], ['/marks', 'Marks']]
  const studentLinks = [['/me', 'Profile'], ['/me/courses', 'My Courses'], ['/me/attendance', 'Attendance'], ['/me/marks', 'Marks']]
  const links = user.role === 'admin' ? adminLinks : studentLinks
  function handleLogout() { logout(); navigate('/login', { replace: true }) }
  return <div className="app-shell">
    <aside className={`sidebar ${menuOpen ? 'sidebar--open' : ''}`}>
      <button type="button" className="sidebar__close" aria-label="Close menu" onClick={() => setMenuOpen(false)}>×</button>
      <div className="sidebar__brand">SMS</div>
      <nav aria-label="Primary">
        {links.map(([to, label]) => <NavLink key={to} to={to} end={to === '/dashboard' || to === '/me'} onClick={() => setMenuOpen(false)}>{label}</NavLink>)}
        <NavLink to="/change-password">Change Password</NavLink>
      </nav>
    </aside>
    <div className="app-main">
      <header className="topbar">
        <button type="button" className="menu-button" aria-label="Open menu" onClick={() => setMenuOpen(true)}>☰</button>
        <div className="topbar__user"><span>{user.name || user.email}</span><button type="button" className="btn btn--secondary" onClick={handleLogout}>Logout</button></div>
      </header>
      <main className="content"><Outlet /></main>
    </div>
  </div>
}
