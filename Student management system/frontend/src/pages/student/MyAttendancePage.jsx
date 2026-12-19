import { useEffect,useState } from 'react'
import { getMyAttendance } from '../../api/resources.js'
import PageHeader from '../../components/ui/PageHeader.jsx'
import Badge from '../../components/ui/Badge.jsx'
import { Spinner,ErrorMessage,EmptyState } from '../../components/ui/States.jsx'
import { getErrorMessage } from '../../utils/helpers.js'
export default function MyAttendancePage(){
 const [rows,setRows]=useState([]);const [loading,setLoading]=useState(true);const [error,setError]=useState('')
 async function load(){setLoading(true);setError('');try{setRows((await getMyAttendance()).data)}catch(e){setError(getErrorMessage(e))}finally{setLoading(false)}}useEffect(()=>{load()},[])
 if(loading)return<Spinner/>;if(error)return<ErrorMessage message={error} onRetry={load}/>
 return <><PageHeader title="My Attendance"/>{rows.length?<div className="table-wrap"><table><caption className="sr-only">My attendance summary</caption><thead><tr><th scope="col">Course</th><th scope="col">Classes held</th><th scope="col">Present</th><th scope="col">Percentage</th><th scope="col">Status</th></tr></thead><tbody>{rows.map((row)=><tr key={row.course.id}><td>{row.course.code}</td><td>{row.classes_held}</td><td>{row.present}</td><td>{row.percentage===null?'No classes yet':`${row.percentage.toFixed(1)}%`}</td><td>{row.percentage!==null&&<Badge tone={row.is_low?'danger':'success'}>{row.is_low?'Low':'Good'}</Badge>}</td></tr>)}</tbody></table></div>:<EmptyState title="No attendance data"/>}</>
}
