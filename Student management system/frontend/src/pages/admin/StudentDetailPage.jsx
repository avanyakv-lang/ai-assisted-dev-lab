import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { deactivateStudent, getStudent, getStudentAttendance, getStudentCourses, getStudentMarks, reactivateStudent } from '../../api/resources.js'
import PageHeader from '../../components/ui/PageHeader.jsx'
import Badge from '../../components/ui/Badge.jsx'
import ConfirmDialog from '../../components/ui/ConfirmDialog.jsx'
import { Spinner, ErrorMessage, EmptyState } from '../../components/ui/States.jsx'
import { useToast } from '../../context/ToastContext.jsx'
import { getErrorMessage } from '../../utils/helpers.js'
export default function StudentDetailPage() {
  const { id }=useParams(); const [student,setStudent]=useState(null); const [courses,setCourses]=useState([]); const [attendance,setAttendance]=useState([]); const [marks,setMarks]=useState([]); const [loading,setLoading]=useState(true); const [error,setError]=useState(''); const [confirm,setConfirm]=useState(false); const {notify}=useToast()
  async function load(){setLoading(true);setError('');try{const [s,c,a,m]=await Promise.all([getStudent(id),getStudentCourses(id),getStudentAttendance(id),getStudentMarks(id)]);setStudent(s.data);setCourses(c.data);setAttendance(a.data);setMarks(m.data)}catch(e){setError(getErrorMessage(e))}finally{setLoading(false)}}
  useEffect(()=>{load()},[id])
  async function toggleStatus(){try{const fn=student.status==='active'?deactivateStudent:reactivateStudent;await fn(id);setConfirm(false);notify(student.status==='active'?'Student deactivated':'Student reactivated');load()}catch(e){notify(getErrorMessage(e),'error');setConfirm(false)}}
  if(loading)return<Spinner/>;if(error)return<ErrorMessage message={error} onRetry={load}/>;if(!student)return<EmptyState title="Student not found"/>
  const name=`${student.first_name} ${student.last_name}`
  return <>
    <PageHeader title={name} action={<><Link className="btn btn--secondary" to={`/students/${id}/edit`}>Edit</Link><button type="button" className={`btn ${student.status==='active'?'btn--danger':'btn--primary'}`} onClick={()=>setConfirm(true)}>{student.status==='active'?'Deactivate':'Reactivate'}</button></>}/>
    <section className="detail-grid"><article className="panel"><h2>Profile</h2><dl className="details"><dt>Roll number</dt><dd>{student.roll_number}</dd><dt>Email</dt><dd>{student.email}</dd><dt>Department</dt><dd>{student.department.name}</dd><dt>Semester</dt><dd>{student.semester}</dd><dt>Date of birth</dt><dd>{student.dob}</dd><dt>Status</dt><dd><Badge tone={student.status==='active'?'success':'danger'}>{student.status}</Badge></dd></dl></article>
      <article className="panel"><h2>Courses</h2>{courses.length?<ul className="simple-list">{courses.map((item)=><li key={item.enrollment_id}>{item.course.code} — {item.course.title}</li>)}</ul>:<p>No enrolled courses</p>}</article></section>
    <section className="panel"><h2>Attendance</h2>{attendance.length?<div className="table-wrap"><table><caption className="sr-only">Attendance summary</caption><thead><tr><th scope="col">Course</th><th scope="col">Held</th><th scope="col">Present</th><th scope="col">Percentage</th><th scope="col">Status</th></tr></thead><tbody>{attendance.map((item)=><tr key={item.course.id}><td>{item.course.code}</td><td>{item.classes_held}</td><td>{item.present}</td><td>{item.percentage===null?'No classes yet':`${item.percentage.toFixed(1)}%`}</td><td>{item.percentage!==null&&<Badge tone={item.is_low?'danger':'success'}>{item.is_low?'Low':'Good'}</Badge>}</td></tr>)}</tbody></table></div>:<p>No attendance data</p>}</section>
    <section className="panel"><h2>Marks</h2>{marks.length?<div className="table-wrap"><table><caption className="sr-only">Marks summary</caption><thead><tr><th scope="col">Course</th><th scope="col">Internal 1</th><th scope="col">Internal 2</th><th scope="col">Assignment</th><th scope="col">Final</th><th scope="col">Percentage</th><th scope="col">Grade</th></tr></thead><tbody>{marks.map((item)=><tr key={item.course.id}><td>{item.course.code}</td>{['internal_1','internal_2','assignment','final'].map((type)=><td key={type}>{item.marks[type]?`${item.marks[type].obtained}/${item.marks[type].max}`:'-'}</td>)}<td>{item.percentage===null?'-':`${item.percentage.toFixed(1)}%`}</td><td>{item.grade||'-'}</td></tr>)}</tbody></table></div>:<p>No marks data</p>}</section>
    <ConfirmDialog open={confirm} title={student.status==='active'?`Deactivate ${name}?`:`Reactivate ${name}?`} message={student.status==='active'?`${name} will no longer be able to log in.`:'This student will be able to log in again.'} confirmLabel={student.status==='active'?'Deactivate':'Reactivate'} danger={student.status==='active'} onCancel={()=>setConfirm(false)} onConfirm={toggleStatus}/>
  </>
}
