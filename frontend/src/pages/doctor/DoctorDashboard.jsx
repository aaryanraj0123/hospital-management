import{useEffect,useState}from'react'
import{appointmentsApi}from'../../api/client'
import{Badge}from'../../components/ui/Badge'
import{Spinner}from'../../components/ui/Spinner'
import{EmptyState}from'../../components/ui/EmptyState'
import{useAuth}from'../../context/AuthContext'
import{fmtTime}from'../../utils'

export function DoctorDashboard({setPage}){
  const{user}=useAuth()
  const[data,setData]=useState({items:[],total:0})
  const[loading,setLoading]=useState(true)
  const load=()=>appointmentsApi.list({page_size:20}).then(setData).catch(()=>{}).finally(()=>setLoading(false))
  useEffect(()=>{load()},[])
  const pending=data.items?.filter(a=>a.status==='booked')||[]
  const confirmed=data.items?.filter(a=>a.status==='confirmed')||[]
  const active=[...pending,...confirmed]
  async function doAction(action,id){
    try{if(action==='confirm')await appointmentsApi.confirm(id);else if(action==='complete')await appointmentsApi.complete(id);else await appointmentsApi.cancel(id,'Doctor cancelled');load()}
    catch(e){alert(e?.message||'Error')}
  }
  return(
    <div>
      <div className="ph">
        <div><div className="ph-title">Dr. {user?.first_name} {user?.last_name}</div><div className="ph-sub">Clinical dashboard</div></div>
        <button className="btn btn-p" onClick={()=>setPage('slots')}>+ Generate Slots</button>
      </div>
      <div className="g4 mb4">
        {[
          {ic:'⏳',lbl:'Pending',val:pending.length,bg:'#fffbeb',c:'#d97706'},
          {ic:'✓',lbl:'Confirmed',val:confirmed.length,bg:'#eff6ff',c:'#2563eb'},
          {ic:'✔',lbl:'Completed',val:data.items?.filter(a=>a.status==='completed').length||0,bg:'#ecfdf5',c:'#059669'},
          {ic:'📊',lbl:'Total',val:data.total||0,bg:'#f5f3ff',c:'#7c3aed'},
        ].map(s=>(
          <div key={s.lbl} className="stat">
            <div className="stat-ic" style={{background:s.bg,color:s.c}}>{s.ic}</div>
            <div><div className="stat-lbl">{s.lbl}</div><div className="stat-val">{s.val}</div></div>
          </div>
        ))}
      </div>
      <div className="card">
        <div className="ch" style={{paddingBottom:16,borderBottom:'1px solid var(--bor)',display:'flex',justifyContent:'space-between',alignItems:'center'}}>
          <div><div className="ct">Active Appointments</div><div className="cs">{active.length} needing action</div></div>
          <button className="btn btn-g btn-sm" onClick={()=>setPage('appointments')}>View All</button>
        </div>
        <div className="cb">
          {loading?<div className="lc"><Spinner lg/></div>
            :active.length===0?<EmptyState icon="🗓" title="No active appointments" text="All appointments are up to date."/>
            :<div className="tl">{active.map(a=>(
                <div key={a.id} className="tl-row">
                  <div className="tl-time">{fmtTime(a.slot?.start_time)}</div>
                  <div style={{paddingTop:5}}><div className="tl-dot"/></div>
                  <div style={{flex:1}}>
                    <div className="between">
                      <div><div className="tl-name">Patient #{a.patient_id?.slice(0,8)}</div><div className="tl-sub">{a.notes||'No notes'}</div></div>
                      <div className="row">
                        <Badge status={a.status}/>
                        {a.status==='booked'&&<button className="btn btn-ok btn-sm" onClick={()=>doAction('confirm',a.id)}>✓ Confirm</button>}
                        {a.status==='confirmed'&&<button className="btn btn-ok btn-sm" onClick={()=>doAction('complete',a.id)}>Complete</button>}
                        <button className="btn btn-d btn-sm" onClick={()=>doAction('cancel',a.id)}>Cancel</button>
                      </div>
                    </div>
                  </div>
                </div>
              ))}</div>}
        </div>
      </div>
    </div>
  )
}