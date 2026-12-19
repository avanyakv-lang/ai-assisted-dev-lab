import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
import { useToast } from '../context/ToastContext.jsx'
import { validateEmail } from '../utils/validators.js'
import { getErrorMessage, getFieldErrors } from '../utils/helpers.js'
export default function LoginPage() {
  const [values, setValues] = useState({ email: '', password: '' })
  const [errors, setErrors] = useState({})
  const [isSaving, setIsSaving] = useState(false)
  const [params] = useSearchParams()
  const { login, user, isRestoring } = useAuth()
  const { notify } = useToast()
  const navigate = useNavigate()
  useEffect(() => {
    if (!isRestoring && user) navigate(user.role === 'admin' ? '/dashboard' : '/me', { replace: true })
  }, [user, isRestoring, navigate])
  function handleChange(event) {
    const { name, value } = event.target
    setValues((old) => ({ ...old, [name]: value }))
  }
  async function handleSubmit(event) {
    event.preventDefault()
    const next = { email: validateEmail(values.email), password: values.password ? '' : 'Enter your password' }
    setErrors(next)
    if (next.email || next.password) return
    setIsSaving(true)
    try {
      const loggedIn = await login(values.email, values.password)
      navigate(loggedIn.role === 'admin' ? '/dashboard' : '/me')
    } catch (error) {
      setErrors(getFieldErrors(error))
      notify(error?.response?.status === 401 ? 'Invalid email or password' : getErrorMessage(error), 'error')
    } finally { setIsSaving(false) }
  }
  return <main className="login-page">
    <section className="login-card">
      <p className="eyebrow">Student Management System</p><h1>Sign in</h1>
      {params.get('expired') && <div className="notice" role="alert">Session expired, please log in again</div>}
      <form onSubmit={handleSubmit} noValidate>
        <div className="field"><label htmlFor="email">Email</label><input id="email" name="email" type="email" value={values.email} onChange={handleChange} aria-invalid={Boolean(errors.email)} aria-describedby={errors.email ? 'email-error' : undefined} />
          {errors.email && <p id="email-error" className="field-error">{errors.email}</p>}</div>
        <div className="field"><label htmlFor="password">Password</label><input id="password" name="password" type="password" value={values.password} onChange={handleChange} aria-invalid={Boolean(errors.password)} aria-describedby={errors.password ? 'password-error' : undefined} />
          {errors.password && <p id="password-error" className="field-error">{errors.password}</p>}</div>
        <button className="btn btn--primary btn--full" type="submit" disabled={isSaving}>{isSaving ? 'Signing in…' : 'Sign in'}</button>
      </form>
    </section>
  </main>
}
