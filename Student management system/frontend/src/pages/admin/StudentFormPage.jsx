import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { createStudent, getDepartments, getStudent, updateStudent } from '../../api/resources.js'
import { useToast } from '../../context/ToastContext.jsx'
import PageHeader from '../../components/ui/PageHeader.jsx'
import { Spinner, ErrorMessage } from '../../components/ui/States.jsx'
import { validateEmail, validateName, validateRoll, validateAge } from '../../utils/validators.js'
import { getErrorMessage, getFieldErrors } from '../../utils/helpers.js'

const blank = { roll_number: '', first_name: '', last_name: '', email: '', dob: '', gender: '', phone: '', address: '', department_id: '', semester: '', admission_year: '' }
export default function StudentFormPage() {
  const { id } = useParams(); const isEdit = Boolean(id); const [values, setValues] = useState(blank); const [errors, setErrors] = useState({}); const [departments, setDepartments] = useState([]); const [loading, setLoading] = useState(isEdit); const [loadError, setLoadError] = useState(''); const [isSaving, setIsSaving] = useState(false); const [tempPassword, setTempPassword] = useState('')
  const navigate = useNavigate(); const { notify } = useToast()
  useEffect(() => { getDepartments().then((r) => setDepartments(r.data)).catch(() => setDepartments([])) }, [])
  useEffect(() => {
    if (!isEdit) return
    getStudent(id).then((r) => { const s=r.data; setValues({ first_name:s.first_name, last_name:s.last_name, email:s.email, roll_number:s.roll_number, dob:s.dob, gender:s.gender, phone:s.phone || '', address:s.address || '', department_id:String(s.department.id), semester:String(s.semester), admission_year:String(s.admission_year) }) }).catch((e)=>setLoadError(getErrorMessage(e))).finally(()=>setLoading(false))
  }, [id, isEdit])
  function handleChange(event) { setValues((old)=>({...old,[event.target.name]:event.target.value})) }
  function validate() {
    const next={}
    if (!isEdit) next.roll_number=validateRoll(values.roll_number)
    next.first_name=validateName(values.first_name); next.last_name=validateName(values.last_name); next.email=validateEmail(values.email); next.dob=validateAge(values.dob)
    if (!values.gender) next.gender='Select a gender'
    if (values.phone && !/^[6-9]\d{9}$/.test(values.phone)) next.phone='Enter a 10-digit mobile number'
    if (values.address.length > 255) next.address='Address is too long'
    if (!values.department_id) next.department_id='Select a department'
    if (!/^[1-8]$/.test(values.semester)) next.semester='Semester must be between 1 and 8'
    const year=Number(values.admission_year); if (year < 2000 || year > new Date().getFullYear()) next.admission_year='Enter a valid admission year'
    Object.keys(next).forEach((key)=>{if(!next[key]) delete next[key]})
    return next
  }
  async function handleSubmit(event) {
    event.preventDefault(); const next=validate(); setErrors(next); if (Object.keys(next).length) return
    setIsSaving(true)
    const payload={...values, department_id:Number(values.department_id), semester:Number(values.semester), admission_year:Number(values.admission_year)}
    if (isEdit) delete payload.roll_number
    try {
      const res=isEdit ? await updateStudent(id,payload) : await createStudent(payload)
      if (!isEdit && res.data.temp_password) setTempPassword(res.data.temp_password)
      else { notify('Student saved'); navigate(`/students/${isEdit ? id : res.data.id}`) }
    } catch (error) { setErrors(getFieldErrors(error)); notify(getErrorMessage(error),'error') } finally { setIsSaving(false) }
  }
  if (loading) return <Spinner />
  if (loadError) return <ErrorMessage message={loadError} />
  if (tempPassword) return <section className="form-card"><h1>Student created</h1><p>Shown only once.</p><label htmlFor="temp-password">Temporary password</label><div className="copy-field"><input id="temp-password" readOnly value={tempPassword} onFocus={(e)=>e.target.select()} /><button type="button" className="btn btn--secondary" onClick={async()=>{try {await window.navigator.clipboard.writeText(tempPassword);notify('Temporary password copied')} catch {notify('Could not copy the password','error')}}}>Copy</button></div><button type="button" className="btn btn--primary" onClick={()=>navigate('/students')}>Back to students</button></section>
  const fields=[['roll_number','Roll number','text'],['first_name','First name','text'],['last_name','Last name','text'],['email','Email','email'],['dob','Date of birth','date'],['phone','Phone','tel'],['address','Address','text'],['admission_year','Admission year','number']]
  return <>
    <PageHeader title={isEdit?'Edit Student':'Create Student'} />
    <form className="form-card" onSubmit={handleSubmit} noValidate>
      <div className="form-grid">{fields.map(([name,label,type])=>{if(isEdit&&name==='roll_number') return null; return <div className="field" key={name}><label htmlFor={name}>{label}</label><input id={name} name={name} type={type} value={values[name]} readOnly={isEdit&&name==='roll_number'} onChange={handleChange} aria-invalid={Boolean(errors[name])} aria-describedby={errors[name]?`${name}-error`:undefined}/>{isEdit&&name==='roll_number'&&<p className="field-help">Roll number cannot be changed</p>}{errors[name]&&<p id={`${name}-error`} className="field-error">{errors[name]}</p>}</div>})}
        {isEdit&&<div className="field"><label htmlFor="roll_number">Roll number</label><input id="roll_number" value={values.roll_number} readOnly/><p className="field-help">Roll number cannot be changed</p></div>}
        <div className="field"><label htmlFor="gender">Gender</label><select id="gender" name="gender" value={values.gender} onChange={handleChange} aria-invalid={Boolean(errors.gender)}><option value="">Select gender</option><option value="male">Male</option><option value="female">Female</option><option value="other">Other</option></select>{errors.gender&&<p className="field-error">{errors.gender}</p>}</div>
        <div className="field"><label htmlFor="department_id">Department</label><select id="department_id" name="department_id" value={values.department_id} onChange={handleChange}><option value="">Select department</option>{departments.map((d)=><option key={d.id} value={d.id}>{d.name}</option>)}</select>{errors.department_id&&<p className="field-error">{errors.department_id}</p>}</div>
        <div className="field"><label htmlFor="semester">Semester</label><select id="semester" name="semester" value={values.semester} onChange={handleChange}><option value="">Select semester</option>{[1,2,3,4,5,6,7,8].map((n)=><option value={n} key={n}>{n}</option>)}</select>{errors.semester&&<p className="field-error">{errors.semester}</p>}</div>
      </div>
      <button className="btn btn--primary" type="submit" disabled={isSaving}>{isSaving?'Saving…':'Save Student'}</button>
    </form>
  </>
}
