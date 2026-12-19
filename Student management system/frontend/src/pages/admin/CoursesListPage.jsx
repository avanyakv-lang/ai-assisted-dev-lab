import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getCourses, getDepartments } from '../../api/resources.js'
import useDebounce from '../../hooks/useDebounce.js'
import PageHeader from '../../components/ui/PageHeader.jsx'
import { Spinner, ErrorMessage, EmptyState } from '../../components/ui/States.jsx'
import { getErrorMessage } from '../../utils/helpers.js'
export default function CoursesListPage() {
  const [q,setQ]=useState(''); const [departmentId,setDepartmentId]=useState(''); const [semester,setSemester]=useState(''); const [page,setPage]=useState(1); const debounced=useDebounce(q)
  const [departments,setDepartments]=useState([]); const [payload,setPayload]=useState(null); const [loading,setLoading]=useState(true); const [error,setError]=useState('')
  async function load(){setLoading(true);setError('');try{setPayload(await getCourses({q:debounced,department_id:departmentId||undefined,semester:semester||undefined,page,per_page:10}))}catch(e){setError(getErrorMessage(e))}finally{setLoading(false)}}
  useEffect(()=>{getDepartments().then((r)=>setDepartments(r.data)).catch(()=>{})},[])
  useEffect(()=>{load()},[debounced,departmentId,semester,page])
  function clear(){setQ('');setDepartmentId('');setSemester('');setPage(1)}
  return <>
    <PageHeader title="Courses" action={<Link className="btn btn--primary" to="/courses/new">Add Course</Link>}/>
    <section className="filters"><div className="field"><label htmlFor="course-search">Search</label><input id="course-search" value={q} onChange={(e)=>{setQ(e.target.value);setPage(1)}} placeholder="Code or title"/></div><div className="field"><label htmlFor="course-department">Department</label><select id="course-department" value={departmentId} onChange={(e)=>{setDepartmentId(e.target.value);setPage(1)}}><option value="">All departments</option>{departments.map((d)=><option key={d.id} value={d.id}>{d.code}</option>)}</select></div><div className="field"><label htmlFor="course-semester">Semester</label><select id="course-semester" value={semester} onChange={(e)=>{setSemester(e.target.value);setPage(1)}}><option value="">All semesters</option>{[1,2,3,4,5,6,7,8].map((n)=><option key={n} value={n}>{n}</option>)}</select></div><button type="button" className="btn btn--secondary" onClick={clear}>Clear filters</button></section>
    {loading?<Spinner/>:error?<ErrorMessage message={error} onRetry={load}/>:!payload?.data?.length?<EmptyState title="No courses match your search"/>:<><p className="result-count">{payload.meta.total} courses</p><div className="table-wrap"><table><caption className="sr-only">Courses</caption><thead><tr><th scope="col">Code</th><th scope="col">Title</th><th scope="col">Credits</th><th scope="col">Department</th><th scope="col">Semester</th></tr></thead><tbody>{payload.data.map((course)=><tr key={course.id}><td><Link to={`/courses/${course.id}`}>{course.code}</Link></td><td>{course.title}</td><td>{course.credits}</td><td>{course.department?.code}</td><td>{course.semester}</td></tr>)}</tbody></table></div><nav className="pagination" aria-label="Pagination"><button type="button" className="btn btn--secondary" disabled={page<=1} onClick={()=>setPage(page-1)}>Previous</button><span>Page {payload.meta.page} of {payload.meta.pages}</span><button type="button" className="btn btn--secondary" disabled={page>=payload.meta.pages} onClick={()=>setPage(page+1)}>Next</button></nav></>}
  </>
}
