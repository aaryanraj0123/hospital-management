import{useCallback,useEffect,useState}from'react'
import{appointmentsApi}from'../../api/client'
import{Badge}from'../../components/ui/Badge'
import{Spinner}from'../../components/ui/Spinner'
import{EmptyState}from'../../components/ui/EmptyState'
import{Pagination}from'../../components/ui/Pagination'
import{Alert}from'../../components/ui/Alert'
import{useAuth}from'../../context/AuthContext'
import{fmtDate,fmtTime}from'../../utils'

function QA({label,action,onDone,cls='btn-d'}){
  const[l,setL]=useState(false)
  const[e,setE]=useState('')
  async function run(){setL(true);try{await action();onDone()}catch(e){setE(e?.message||'Error')}finally{setL(false)}}
  return(<>{e&&<Alert type="error">{e}</Alert>}<button className={`btn btn-sm ${cls}`} disabled={l} onClick={run}>{l?<Spinner/>:label}</button></>)
}

const SS=['','booked','confirmed','completed','cancelled','rescheduled']

export function AppointmentsList(){
  const{user}=useAuth()
  const[data,setData]=useState({items:[],total:0,pages:1})
  const[loading,setLoading]=useState(true)
  const[status,setStatus]=useState('')
  const[page,setPage]=useState(1)
  const load=useCallback(()=>{
    setLoading(true)
    appointmentsApi.list({status:status||undefined,page,page_size:10}).then(setData).catch(()=>{}).finally(()=>setLoading(false))
  },[status,page])
  useEffect(()=>{load()},[load])
  return(
    <div>
      <div className="ph">
        <div><div className="ph-title">Appointments</div><div className="ph-sub">{data.total} total</div></div>
        <div className="row" style={{flexWrap:'wrap',gap:6}}>
          {SS.map(s=><button key={s||'all'} className={`btn btn-sm ${status===s?'btn-p':'btn-g'}`} onClick={()=>{setStatus(s);setPage(1)}}>{s||'All'}</button>)}
        </div>
      </div>
      <div className="card">
        {loading?<div className="lc"><Spinner lg/></div>
          :data.items?.length===0?<EmptyState icon="📅" title="No appointments" text="Appointments will appear here."/>
          :(<>
              <div className="tw">
                <table>
                  <thead><tr>
                    <th>ID</th><th>Date</th><th>Time</th>
                    {user.role==='admin'&&<th>Patient</th>}
                    {user.role!=='patient'&&<th>Doctor</th>}
                    <th>Status</th><th>Notes</th><th>Actions</th>
                  </tr></thead>
                  <tbody>{data.items.map(a=>(
                    <tr key={a.id}>
                      <td className="tm" style={{fontFamily:'monospace',fontSize:11}}>{a.id?.slice(0,10)}…</td>
                      <td style={{fontWeight:500}}>{fmtDate(a.slot?.slot_date)}</td>
                      <td className="tm">{fmtTime(a.slot?.start_time)}</td>
                      {user.role==='admin'&&<td className="tm">{a.patient_id?.slice(0,8)}</td>}
                      {user.role!=='patient'&&<td className="tm">{a.doctor_id?.slice(0,8)}</td>}
                      <td><Badge status={a.status}/></td>
                      <td className="tm" style={{maxWidth:140,overflow:'hidden',textOverflow:'ellipsis'}}>{a.notes||'—'}</td>
                      <td>
                        <div className="row">
                          {user.role==='patient'&&a.status==='booked'&&<QA label="Cancel" action={()=>appointmentsApi.cancel(a.id,'Cancelled')} onDone={load}/>}
                          {user.role==='doctor'&&a.status==='booked'&&<QA label="✓ Confirm" cls="btn-ok" action={()=>appointmentsApi.confirm(a.id)} onDone={load}/>}
                          {user.role==='doctor'&&a.status==='confirmed'&&<QA label="Complete" cls="btn-ok" action={()=>appointmentsApi.complete(a.id)} onDone={load}/>}
                          {user.role==='admin'&&['booked','confirmed'].includes(a.status)&&<QA label="Cancel" action={()=>appointmentsApi.cancel(a.id,'Admin cancelled')} onDone={load}/>}
                        </div>
                      </td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
              <Pagination page={page} pages={data.pages} onChange={setPage}/>
            </>)}
      </div>
    </div>
  )
}