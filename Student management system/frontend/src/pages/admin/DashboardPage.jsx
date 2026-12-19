import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getDashboard } from '../../api/resources.js'
import PageHeader from '../../components/ui/PageHeader.jsx'
import { Spinner, ErrorMessage } from '../../components/ui/States.jsx'
import { getErrorMessage } from '../../utils/helpers.js'
export default function DashboardPage() {
  const [data, setData] = useState(null); const [loading, setLoading] = useState(true); const [error, setError] = useState('')
  async function load() { setLoading(true); setError(''); try { setData((await getDashboard()).data) } catch (err) { setError(getErrorMessage(err)) } finally { setLoading(false) } }
  useEffect(() => { load() }, [])
  if (loading) return <Spinner />
  if (error) return <ErrorMessage message={error} onRetry={load} />
  const stats = [['Active students', data.total_students], ['Courses', data.total_courses], ['Enrollments', data.total_enrollments], ['Departments', data.total_departments]]
  return <>
    <PageHeader title="Dashboard" description="Overview of student information" />
    <section className="stat-grid" aria-label="Summary statistics">{stats.map(([label, value]) => <article className="stat-card" key={label}><p>{label}</p><strong>{value}</strong></article>)}</section>
    <section className="dashboard-grid">
      <article className="panel"><h2>Students by department</h2>{data.students_by_department.map((item) => <div className="bar-row" key={item.code}><span>{item.code}</span><div className="bar"><div className="bar__fill" style={{ width: `${Math.min(100, item.count * 8)}%` }} /></div><strong>{item.count}</strong></div>)}</article>
      <article className="panel"><h2>Recently added students</h2>{data.recent_students.length ? <ul className="recent-list">{data.recent_students.map((student) => <li key={student.id}><Link to={`/students/${student.id}`}>{student.name}</Link><span>{student.roll_number} · {student.department_code}</span></li>)}</ul> : <p>No recent students</p>}</article>
    </section>
  </>
}
