import { useEffect,useState } from 'react'
import { getMyCourses } from '../../api/resources.js'
import PageHeader from '../../components/ui/PageHeader.jsx'
import { Spinner,ErrorMessage,EmptyState } from '../../components/ui/States.jsx'
import { getErrorMessage } from '../../utils/helpers.js'
export default function MyCoursesPage(){
 const [courses,setCourses]=useState([]);const [loading,setLoading]=useState(true);const [error,setError]=useState('')
 async function load(){setLoading(true);setError('');try{setCourses((await getMyCourses()).data)}catch(e){setError(getErrorMessage(e))}finally{setLoading(false)}}useEffect(()=>{load()},[])
 if(loading)return<Spinner/>;if(error)return<ErrorMessage message={error} onRetry={load}/>
 return <><PageHeader title="My Courses"/>{courses.length?<div className="card-grid">{courses.map((item)=><article className="course-card" key={item.enrollment_id}><h2>{item.course.code}</h2><p>{item.course.title}</p><dl><dt>Credits</dt><dd>{item.course.credits}</dd><dt>Semester</dt><dd>{item.course.semester}</dd></dl></article>)}</div>:<EmptyState title="No courses enrolled"/>}</>
}
