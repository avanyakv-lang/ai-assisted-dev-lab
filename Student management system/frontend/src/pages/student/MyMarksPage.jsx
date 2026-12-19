import { useEffect,useState } from 'react'
import { getMyMarks } from '../../api/resources.js'
import PageHeader from '../../components/ui/PageHeader.jsx'
import Badge from '../../components/ui/Badge.jsx'
import { Spinner,ErrorMessage,EmptyState } from '../../components/ui/States.jsx'
import { getErrorMessage } from '../../utils/helpers.js'
export default function MyMarksPage(){
 const [rows,setRows]=useState([]);const [loading,setLoading]=useState(true);const [error,setError]=useState('')
 async function load(){setLoading(true);setError('');try{setRows((await getMyMarks()).data)}catch(e){setError(getErrorMessage(e))}finally{setLoading(false)}}useEffect(()=>{load()},[])
 if(loading)return<Spinner/>;if(error)return<ErrorMessage message={error} onRetry={load}/>
 return <><PageHeader title="My Marks"/>{rows.length?<div className="table-wrap"><table><caption className="sr-only">My marks and grades</caption><thead><tr><th scope="col">Course</th><th scope="col">Internal 1</th><th scope="col">Internal 2</th><th scope="col">Assignment</th><th scope="col">Final</th><th scope="col">Percentage</th><th scope="col">Grade</th></tr></thead><tbody>{rows.map((row)=><tr key={row.course.id}><td>{row.course.code}</td>{['internal_1','internal_2','assignment','final'].map((type)=><td key={type}>{row.marks[type]?`${row.marks[type].obtained}/${row.marks[type].max}`:'-'}</td>)}<td>{row.percentage===null?'-':`${row.percentage.toFixed(1)}%`}</td><td>{row.grade?<Badge>{row.grade}</Badge>: '-'}</td></tr>)}</tbody></table></div>:<EmptyState title="No marks entered"/>}</>
}
