import{useEffect,useState}from'react'
import{slotsApi,doctorsApi}from'../../api/client'
import{Alert}from'../../components/ui/Alert'
import{Spinner}from'../../components/ui/Spinner'
import{useAuth}from'../../context/AuthContext'
import{todayStr}from'../../utils'

export function SlotGenerator(){
  const{user}=useAuth()
  const[docId,setDocId]=useState('')
  const[form,setForm]=useState({from_date:todayStr(),to_date:todayStr()})
  const[loading,setLoading]=useState(false)
  const[result,setResult]=useState(null)
  const[err,setErr]=useState('')
  useEffect(()=>{
    doctorsApi.search({page_size:100}).then(d=>{const mine=d.items?.find(doc=>doc.user_id===user?.id);if(mine)setDocId(mine.id)}).catch(()=>{})
  },[user])
  async function generate(e){
    e.preventDefault();setLoading(true);setErr('');setResult(null)
    try{const r=await slotsApi.generate({doctor_id:docId,from_date:form.from_date,to_date:form.to_date});setResult(r)}
    catch(e){setErr(e?.message||'Generation failed')}finally{setLoading(false)}
  }
  return(
    <div>
      <div className="ph"><div><div className="ph-title">Slot Generator</div><div className="ph-sub">Generate bookable slots from your schedule</div></div></div>
      <div style={{display:'grid',gridTemplateColumns:'360px 1fr',gap:18,alignItems:'start'}}>
        <div className="card">
          <div className="ch"><div className="ct">Generate Slots</div></div>
          <div className="cb">
            {err&&<Alert type="error">{err}</Alert>}
            {!docId&&<Alert type="warning">No doctor profile found. Contact admin.</Alert>}
            <form onSubmit={generate}>
              <div className="fg"><label className="fl">From Date</label><input type="date" className="fi" value={form.from_date} min={todayStr()} onChange={e=>setForm(f=>({...f,from_date:e.target.value}))} required/></div>
              <div className="fg"><label className="fl">To Date</label><input type="date" className="fi" value={form.to_date} min={form.from_date} onChange={e=>setForm(f=>({...f,to_date:e.target.value}))} required/></div>
              <button className="btn btn-p" type="submit" style={{width:'100%'}} disabled={loading||!docId}>{loading?<><Spinner/> Generating...</>:'⚡ Generate Slots'}</button>
            </form>
          </div>
        </div>
        {result?(
          <div className="card"><div className="cb" style={{textAlign:'center',padding:'40px'}}>
            <div style={{fontSize:52,marginBottom:14}}>✅</div>
            <div style={{fontFamily:'Syne',fontSize:20,fontWeight:800,marginBottom:20}}>Slots Generated!</div>
            <div className="g3" style={{gap:14}}>
              {[['Generated',result.generated,'#ecfdf5','#059669'],['Skipped',result.skipped,'#fffbeb','#d97706'],['Days',result.days_processed??'-','#eff6ff','#2563eb']].map(([l,v,bg,c])=>(
                <div key={l} style={{background:bg,borderRadius:'var(--r)',padding:'14px 10px'}}>
                  <div style={{fontSize:26,fontFamily:'Syne',fontWeight:800,color:c}}>{v}</div>
                  <div style={{fontSize:12,color:c,opacity:.8}}>{l}</div>
                </div>
              ))}
            </div>
            <div style={{marginTop:14,fontSize:12.5,color:'var(--tx2)'}}>Re-running is safe — duplicates are skipped automatically.</div>
          </div></div>
        ):(
          <div className="card"><div className="cb">
            <div style={{fontFamily:'Syne',fontWeight:700,marginBottom:14}}>How it works</div>
            {[['1','Set up schedules','Add weekly availability in My Schedule first.'],['2','Pick a date range','Select the dates you want to open for bookings.'],['3','Idempotent','Running again is safe — duplicates are skipped via DB constraints.']].map(([n,t,d])=>(
              <div key={n} style={{display:'flex',gap:12,marginBottom:14}}>
                <div style={{width:26,height:26,borderRadius:'50%',background:'var(--ac)',color:'#fff',display:'flex',alignItems:'center',justifyContent:'center',fontWeight:700,fontSize:12,flexShrink:0}}>{n}</div>
                <div><div style={{fontWeight:600,fontSize:13.5,marginBottom:2}}>{t}</div><div style={{fontSize:12.5,color:'var(--tx2)'}}>{d}</div></div>
              </div>
            ))}
          </div></div>
        )}
      </div>
    </div>
  )
}