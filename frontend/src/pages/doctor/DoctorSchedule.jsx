import{useEffect,useState}from'react'
import{schedulesApi,doctorsApi}from'../../api/client'
import{Modal}from'../../components/ui/Modal'
import{Alert}from'../../components/ui/Alert'
import{Spinner}from'../../components/ui/Spinner'
import{EmptyState}from'../../components/ui/EmptyState'
import{useAuth}from'../../context/AuthContext'

const DAYS=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
const DAYS_FULL=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']

export function DoctorSchedule(){
  const{user}=useAuth()
  const[docId,setDocId]=useState('')
  const[scheds,setScheds]=useState([])
  const[loading,setLoading]=useState(true)
  const[showAdd,setShowAdd]=useState(false)
  const[form,setForm]=useState({day_of_week:0,start_time:'09:00',end_time:'17:00',slot_duration_minutes:30})
  const[saving,setSaving]=useState(false)
  const[err,setErr]=useState('')

  useEffect(()=>{
    doctorsApi.search({page_size:100}).then(d=>{
      const mine=d.items?.find(doc=>doc.user_id===user?.id)
      if(mine){setDocId(mine.id);schedulesApi.list(mine.id).then(setScheds).finally(()=>setLoading(false))}
      else setLoading(false)
    }).catch(()=>setLoading(false))
  },[user])

  async function add(e){
    e.preventDefault();setSaving(true);setErr('')
    try{
      await schedulesApi.create(docId,{...form,start_time:form.start_time+':00',end_time:form.end_time+':00'})
      const s=await schedulesApi.list(docId);setScheds(s);setShowAdd(false)
      setForm({day_of_week:0,start_time:'09:00',end_time:'17:00',slot_duration_minutes:30})
    }catch(e){setErr(e?.message||'Error')}finally{setSaving(false)}
  }

  async function del(id){
    try{await schedulesApi.delete(id);const s=await schedulesApi.list(docId);setScheds(s)}catch{}
  }

  const byDay=DAYS.map((_,i)=>scheds.filter(s=>s.day_of_week===i))

  return(
    <div>
      {showAdd&&(
        <Modal title="Add Schedule" onClose={()=>setShowAdd(false)} footer={<><button className="btn btn-g" onClick={()=>setShowAdd(false)}>Cancel</button><button className="btn btn-p" disabled={saving} onClick={add}>{saving?<Spinner/>:'Add'}</button></>}>
          {err&&<Alert type="error">{err}</Alert>}
          <div className="fg"><label className="fl">Day of Week</label><select className="fsel" value={form.day_of_week} onChange={e=>setForm(f=>({...f,day_of_week:parseInt(e.target.value)}))}>
            {DAYS_FULL.map((d,i)=><option key={i} value={i}>{d}</option>)}
          </select></div>
          <div className="g2"><div className="fg"><label className="fl">Start</label><input type="time" className="fi" value={form.start_time} onChange={e=>setForm(f=>({...f,start_time:e.target.value}))}/></div>
          <div className="fg"><label className="fl">End</label><input type="time" className="fi" value={form.end_time} onChange={e=>setForm(f=>({...f,end_time:e.target.value}))}/></div></div>
          <div className="fg"><label className="fl">Slot Duration</label><select className="fsel" value={form.slot_duration_minutes} onChange={e=>setForm(f=>({...f,slot_duration_minutes:parseInt(e.target.value)}))}>
            {[15,30,45,60].map(m=><option key={m} value={m}>{m} minutes</option>)}
          </select></div>
        </Modal>
      )}
      <div className="ph">
        <div><div className="ph-title">My Schedule</div><div className="ph-sub">Weekly availability</div></div>
        <button className="btn btn-p" onClick={()=>setShowAdd(true)}>+ Add Schedule</button>
      </div>
      <div className="card">
        <div className="cb">
          {loading?<div className="lc"><Spinner lg/></div>
            :scheds.length===0?<EmptyState icon="🗓" title="No schedules" text="Add availability to receive appointments." action={<button className="btn btn-p" onClick={()=>setShowAdd(true)}>Add Schedule</button>}/>
            :<div style={{display:'grid',gridTemplateColumns:'repeat(7,1fr)',gap:8}}>
                {DAYS.map((day,i)=>(
                  <div key={i} style={{background:'var(--bg)',borderRadius:'var(--r)',overflow:'hidden'}}>
                    <div style={{padding:'8px 10px',textAlign:'center',fontSize:12,fontWeight:700,color:'var(--tx2)',background:'var(--bor)'}}>{day}</div>
                    <div style={{padding:8,display:'flex',flexDirection:'column',gap:4,minHeight:80}}>
                      {byDay[i].length===0?<div style={{fontSize:11,color:'var(--tx3)',textAlign:'center',padding:'10px 4px'}}>—</div>
                        :byDay[i].map(s=>(
                          <div key={s.id} style={{background:'var(--card)',border:'1px solid var(--bor)',borderRadius:6,padding:'5px 7px',fontSize:11,display:'flex',justifyContent:'space-between',alignItems:'center'}}>
                            <span style={{color:'var(--tx2)'}}>{String(s.start_time).slice(0,5)}</span>
                            <span style={{cursor:'pointer',color:'var(--red)',fontSize:12}} onClick={()=>del(s.id)}>✕</span>
                          </div>
                        ))}
                    </div>
                  </div>
                ))}
              </div>}
        </div>
      </div>
    </div>
  )
}