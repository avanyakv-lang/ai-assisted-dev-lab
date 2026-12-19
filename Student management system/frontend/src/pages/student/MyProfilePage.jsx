import { useEffect,useState } from 'react'
import { getMyProfile } from '../../api/resources.js'
import PageHeader from '../../components/ui/PageHeader.jsx'
import Badge from '../../components/ui/Badge.jsx'
import { Spinner,ErrorMessage } from '../../components/ui/States.jsx'
import { getErrorMessage } from '../../utils/helpers.js'
export default function MyProfilePage(){
 const [student,setStudent]=useState(null);const [loading,setLoading]=useState(true);const [error,setError]=useState('')
 async function load(){setLoading(true);setError('');try{setStudent((await getMyProfile()).data)}catch(e){setError(getErrorMessage(e))}finally{setLoading(false)}}useEffect(()=>{load()},[])
 if(loading)return<Spinner/>;if(error)return<ErrorMessage message={error} onRetry={load}/>
 return <><PageHeader title="My Profile"/><article className="panel"><dl className="details"><dt>Name</dt><dd>{student.first_name} {student.last_name}</dd><dt>Roll number</dt><dd>{student.roll_number}</dd><dt>Email</dt><dd>{student.email}</dd><dt>Department</dt><dd>{student.department.name}</dd><dt>Semester</dt><dd>{student.semester}</dd><dt>Date of birth</dt><dd>{student.dob}</dd><dt>Gender</dt><dd>{student.gender}</dd><dt>Phone</dt><dd>{student.phone||'-'}</dd><dt>Status</dt><dd><Badge tone={student.status==='active'?'success':'danger'}>{student.status}</Badge></dd></dl></article></>
}
