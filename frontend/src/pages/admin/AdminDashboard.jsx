import{useEffect,useState}from'react'
import{adminApi}from'../../api/client'
import{Spinner}from'../../components/ui/Spinner'

export function AdminDashboard({setPage}){
  const[stats,setStats]=useState(null)
  const[loading,setLoading]=useState(true)
  useEffect(()=>{adminApi.stats().then(setStats).catch(()=>{}).finally(()=>setLoading(false))},[])
  if(loading)return<div className="lc"><Spinner lg/></div>
  const cards=[
    {ic:'👥',lbl:'Total Users',val:stats?.total_users||0,bg:'#f5f3ff',c:'#7c3aed'},
    {ic:'👨‍⚕️',lbl:'Doctors',val:stats?.total_doctors||0,bg:'#eff6ff',c:'#2563eb'},
    {ic:'🧑‍⚕️',lbl:'Patients',val:stats?.total_patients||0,bg:'#ecfdf5',c:'#059669'},
    {ic:'📅',lbl:'Appointments',val:stats?.total_appointments||0,bg:'#fffbeb',c:'#d97706'},
    {ic:'✓',lbl:'Active Doctors',val:stats?.active_doctors||0,bg:'#ecfdf5',c:'#059669'},
  ]
  return(
    <div>
      <div className="ph"><div><div className="ph-title">Admin Dashboard</div><div className="ph-sub">System-wide overview</div></div></div>
      <div style={{display:'grid',gridTemplateColumns:'repeat(5,1fr)',gap:14,marginBottom:20}}>
        {cards.map(s=><div key={s.lbl} className="stat" style={{padding:'16px 14px'}}>
          <div className="stat-ic" style={{background:s.bg,color:s.c,width:38,height:38,borderRadius:10,fontSize:17}}>{s.ic}</div>
          <div><div className="stat-lbl" style={{fontSize:11}}>{s.lbl}</div><div className="stat-val" style={{fontSize:22}}>{s.val}</div></div>
        </div>)}
      </div>
      <div className="g2" style={{gap:18}}>
        <div className="card"><div className="ch"><div className="ct">Appointment Breakdown</div></div><div className="cb">
          {[['Booked',stats?.booked_appointments||0,'#eff6ff','#2563eb'],['Confirmed',stats?.confirmed_appointments||0,'#ecfdf5','#059669'],['Completed',stats?.completed_appointments||0,'#f0fdf4','#15803d']].map(([l,v,bg,c])=>(
            <div key={l} style={{display:'flex',justifyContent:'space-between',alignItems:'center',padding:'10px 0',borderBottom:'1px solid var(--bor)'}}>
              <span style={{fontWeight:500,fontSize:13.5}}>{l}</span>
              <span style={{background:bg,color:c,padding:'3px 12px',borderRadius:'var(--r-full)',fontSize:12.5,fontWeight:600}}>{v}</span>
            </div>
          ))}
        </div></div>
        <div className="card"><div className="ch"><div className="ct">Quick Actions</div></div><div className="cb">
          {[{ic:'👥',lbl:'Manage Users',desc:'View and manage accounts',p:'users'},{ic:'📋',lbl:'Audit Logs',desc:'Full activity trail',p:'audit'},{ic:'🏥',lbl:'Departments',desc:'Hospital departments',p:'departments'}].map(a=>(
            <div key={a.lbl} onClick={()=>setPage(a.p)} style={{display:'flex',gap:12,padding:12,background:'var(--bg)',borderRadius:'var(--r)',cursor:'pointer',marginBottom:8,transition:'all .15s'}} onMouseEnter={e=>e.currentTarget.style.background='var(--bor)'} onMouseLeave={e=>e.currentTarget.style.background='var(--bg)'}>
              <div style={{fontSize:22}}>{a.ic}</div>
              <div><div style={{fontWeight:600,fontSize:13.5}}>{a.lbl}</div><div style={{fontSize:12,color:'var(--tx2)'}}>{a.desc}</div></div>
            </div>
          ))}
        </div></div>
      </div>
    </div>
  )
}