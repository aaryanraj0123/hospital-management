import{useEffect,useState}from'react'
import{appointmentsApi}from'../../api/client'
import{Badge}from'../../components/ui/Badge'
import{Spinner}from'../../components/ui/Spinner'
import{EmptyState}from'../../components/ui/EmptyState'
import{Alert}from'../../components/ui/Alert'
import{useAuth}from'../../context/AuthContext'
import{fmtDate,fmtTime}from'../../utils'

function ApptCard({appt,onRefresh}){
  const[loading,setLoading]=useState(false)
  const[err,setErr]=useState('')
  async function cancel(){
    setLoading(true);setErr('')
    try{await appointmentsApi.cancel(appt.id,'Cancelled by patient');onRefresh()}
    catch(e){setErr(e?.message||'Error')}finally{setLoading(false)}
  }
  return(
    <div style={{border:'1px solid var(--bor)',borderRadius:'var(--r-lg)',padding:'16px 18px',background:'var(--card)',marginBottom:10}}>
      {err&&<Alert type="error">{err}</Alert>}
      <div className="between mb4">
        <div>
          <div style={{fontWeight:600,fontSize:14}}>Appointment</div>
          <div className="muted">{fmtDate(appt.slot?.slot_date)} — {fmtTime(appt.slot?.start_time)}</div>
        </div>
        <Badge status={appt.status}/>
      </div>
      {appt.notes&&<div className="muted" style={{marginBottom:10}}>📝 {appt.notes}</div>}
      {['booked','confirmed'].includes(appt.status)&&(
        <button className="btn btn-d btn-sm" disabled={loading} onClick={cancel}>
          {loading?<Spinner/>:'Cancel'}
        </button>
      )}
    </div>
  )
}

export function PatientDashboard({setPage}){
  const{user}=useAuth()
  const[data,setData]=useState({items:[],total:0})
  const[loading,setLoading]=useState(true)
  const load=()=>appointmentsApi.list({page_size:5}).then(setData).catch(()=>{}).finally(()=>setLoading(false))
  useEffect(()=>{load()},[])
  const upcoming=data.items?.filter(a=>['booked','confirmed'].includes(a.status))||[]
  return(
    <div>
      <div className="ph">
        <div><div className="ph-title">Good day, {user?.first_name} 👋</div><div className="ph-sub">Your health overview</div></div>
        <button className="btn btn-p" onClick={()=>setPage('book')}>＋ Book Appointment</button>
      </div>
      <div className="g3 mb4">
        {[
          {ic:'📅',lbl:'Total',val:data.total||0,bg:'#eff6ff',c:'#2563eb'},
          {ic:'⏳',lbl:'Upcoming',val:upcoming.length,bg:'#ecfdf5',c:'#059669'},
          {ic:'✓',lbl:'Completed',val:data.items?.filter(a=>a.status==='completed').length||0,bg:'#f0fdf4',c:'#15803d'},
        ].map(s=>(
          <div key={s.lbl} className="stat">
            <div className="stat-ic" style={{background:s.bg}}>{s.ic}</div>
            <div><div className="stat-lbl">{s.lbl}</div><div className="stat-val">{s.val}</div></div>
          </div>
        ))}
      </div>
      <div className="card">
        <div className="ch" style={{paddingBottom:16,borderBottom:'1px solid var(--bor)',display:'flex',justifyContent:'space-between',alignItems:'center'}}>
          <div><div className="ct">Upcoming Appointments</div></div>
          <button className="btn btn-g btn-sm" onClick={()=>setPage('appointments')}>View All</button>
        </div>
        <div className="cb">
          {loading?<div className="lc"><Spinner lg/></div>
            :upcoming.length===0?<EmptyState icon="📅" title="No upcoming appointments" text="Book your first appointment to get started." action={<button className="btn btn-p" onClick={()=>setPage('book')}>Book Now</button>}/>
            :upcoming.map(a=><ApptCard key={a.id} appt={a} onRefresh={load}/>)}
        </div>
      </div>
    </div>
  )
}