import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getDepartments, getStudents } from '../../api/resources.js'
import useDebounce from '../../hooks/useDebounce.js'
import PageHeader from '../../components/ui/PageHeader.jsx'
import Badge from '../../components/ui/Badge.jsx'
import { Spinner, ErrorMessage, EmptyState } from '../../components/ui/States.jsx'
import { getErrorMessage } from '../../utils/helpers.js'
export default function StudentsListPage() {
  const [q, setQ] = useState(''); const [departmentId, setDepartmentId] = useState(''); const [semester, setSemester] = useState(''); const [status, setStatus] = useState(''); const [sort, setSort] = useState('name'); const [page, setPage] = useState(1)
  const debounced = useDebounce(q)
  const [departments, setDepartments] = useState([]); const [payload, setPayload] = useState(null); const [loading, setLoading] = useState(true); const [error, setError] = useState('')
  async function load() {
    setLoading(true); setError('')
    try {
      const response = await getStudents({ q: debounced, department_id: departmentId || undefined, semester: semester || undefined, status: status || undefined, sort, page, per_page: 10 })
      setPayload(response)
    } catch (err) { setError(getErrorMessage(err)) } finally { setLoading(false) }
  }
  useEffect(() => { getDepartments().then((r) => setDepartments(r.data)).catch(() => setDepartments([])) }, [])
  useEffect(() => { load() }, [debounced, departmentId, semester, status, sort, page])
  function clearFilters() { setQ(''); setDepartmentId(''); setSemester(''); setStatus(''); setSort('name'); setPage(1) }
  return <>
    <PageHeader title="Students" action={<Link className="btn btn--primary" to="/students/new">Add Student</Link>} />
    <section className="filters" aria-label="Student filters">
      <div className="field"><label htmlFor="student-search">Search</label><input id="student-search" value={q} onChange={(e) => { setQ(e.target.value); setPage(1) }} placeholder="Name, roll number or email" /></div>
      <div className="field"><label htmlFor="department-filter">Department</label><select id="department-filter" value={departmentId} onChange={(e) => { setDepartmentId(e.target.value); setPage(1) }}><option value="">All departments</option>{departments.map((d) => <option value={d.id} key={d.id}>{d.code}</option>)}</select></div>
      <div className="field"><label htmlFor="semester-filter">Semester</label><select id="semester-filter" value={semester} onChange={(e) => { setSemester(e.target.value); setPage(1) }}><option value="">All semesters</option>{[1,2,3,4,5,6,7,8].map((n) => <option value={n} key={n}>{n}</option>)}</select></div>
      <div className="field"><label htmlFor="status-filter">Status</label><select id="status-filter" value={status} onChange={(e) => { setStatus(e.target.value); setPage(1) }}><option value="">All statuses</option><option value="active">Active</option><option value="inactive">Inactive</option></select></div>
      <div className="field"><label htmlFor="sort-filter">Sort</label><select id="sort-filter" value={sort} onChange={(e) => setSort(e.target.value)}><option value="name">Name</option><option value="-name">Name descending</option><option value="roll_number">Roll number</option><option value="-semester">Semester descending</option></select></div>
      <button type="button" className="btn btn--secondary" onClick={clearFilters}>Clear filters</button>
    </section>
    {loading ? <Spinner /> : error ? <ErrorMessage message={error} onRetry={load} /> : !payload?.data?.length ? <EmptyState title={q ? 'No students match your search' : 'No students'} /> : <>
      <p className="result-count">{payload.meta.total} students</p>
      <div className="table-wrap"><table><caption className="sr-only">Students</caption><thead><tr><th scope="col">Roll number</th><th scope="col">Name</th><th scope="col">Email</th><th scope="col">Department</th><th scope="col">Semester</th><th scope="col">Status</th></tr></thead><tbody>{payload.data.map((student) => <tr key={student.id}><td>{student.roll_number}</td><td><Link to={`/students/${student.id}`}>{student.first_name} {student.last_name}</Link></td><td>{student.email}</td><td>{student.department?.code}</td><td>{student.semester}</td><td><Badge tone={student.status === 'active' ? 'success' : 'danger'}>{student.status}</Badge></td></tr>)}</tbody></table></div>
      <nav className="pagination" aria-label="Pagination"><button type="button" className="btn btn--secondary" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button><span>Page {payload.meta.page} of {payload.meta.pages}</span><button type="button" className="btn btn--secondary" disabled={page >= payload.meta.pages} onClick={() => setPage(page + 1)}>Next</button></nav>
    </>}
  </>
}
