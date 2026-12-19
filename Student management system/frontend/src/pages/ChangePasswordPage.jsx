import { useState } from 'react'
import { changePassword } from '../api/auth.js'
import { useToast } from '../context/ToastContext.jsx'
import { getErrorMessage, getFieldErrors } from '../utils/helpers.js'
import { validatePassword } from '../utils/validators.js'
import PageHeader from '../components/ui/PageHeader.jsx'
export default function ChangePasswordPage() {
  const [values, setValues] = useState({ current_password: '', new_password: '' })
  const [errors, setErrors] = useState({})
  const [isSaving, setIsSaving] = useState(false)
  const { notify } = useToast()
  function handleChange(event) { setValues((old) => ({ ...old, [event.target.name]: event.target.value })) }
  async function handleSubmit(event) {
    event.preventDefault()
    const next = { current_password: values.current_password ? '' : 'Enter your current password', new_password: validatePassword(values.new_password) }
    setErrors(next)
    if (next.current_password || next.new_password) return
    setIsSaving(true)
    try { await changePassword(values); setValues({ current_password: '', new_password: '' }); notify('Password updated') }
    catch (error) { setErrors(getFieldErrors(error)); notify(getErrorMessage(error), 'error') }
    finally { setIsSaving(false) }
  }
  return <>
    <PageHeader title="Change Password" />
    <form className="form-card" onSubmit={handleSubmit} noValidate>
      {['current_password', 'new_password'].map((name) => <div className="field" key={name}>
        <label htmlFor={name}>{name === 'current_password' ? 'Current password' : 'New password'}</label>
        <input id={name} name={name} type="password" value={values[name]} onChange={handleChange} aria-invalid={Boolean(errors[name])} aria-describedby={errors[name] ? `${name}-error` : undefined} />
        {errors[name] && <p id={`${name}-error`} className="field-error">{errors[name]}</p>}
      </div>)}
      <button className="btn btn--primary" type="submit" disabled={isSaving}>{isSaving ? 'Saving…' : 'Change password'}</button>
    </form>
  </>
}
