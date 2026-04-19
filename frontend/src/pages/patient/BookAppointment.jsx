import{useEffect,useState,useCallback}from'react'
import{doctorsApi,slotsApi,appointmentsApi}from'../../api/client'
import{Alert}from'../../components/ui/Alert'
import{Spinner}from'../../components/ui/Spinner'
import{EmptyState}from'../../components/ui/EmptyState'
import{Badge}from'../../components/ui/Badge'
import{fmtDate,fmtTime,fmtCurrency,initials,todayStr}from'../../utils'

const STEPS=['Doctor','Slot','Confirm','Done']

export function BookAppointment({setPage}){
  const[step,setStep]=useState(1)
  const[doctors,setDoctors]=useState([])
  const[loadDocs,setLoadDocs]=useState(true)
  const[docsErr,setDocsErr]=useState('')
  const[selDoc,setSelDoc]=useState(null)
  const[selDate,setSelDate]=useState(todayStr())
  const[slots,setSlots]=useState([])
  const[loadSlots,setLoadSlots]=useState(false)
  const[slotsMsg,setSlotsMsg]=useState('')
  const[selSlot,setSelSlot]=useState(null)
  const[notes,setNotes]=useState('')
  const[booking,setBooking]=useState(false)
  const[booked,setBooked]=useState(null)
  const[bookErr,setBookErr]=useState('')
  const[search,setSearch]=useState('')

  const loadDoctors=useCallback(()=>{
    setLoadDocs(true);setDocsErr('')
    const p={page_size:50}
    if(search)p.q=search
    doctorsApi.search(p)
      .then(d=>{
        setDoctors(d.items||[])
        if(!d.items?.length)setDocsErr(search?`No doctors matching "${search}". Try clearing search.`:'No doctors registered yet. Run the seed script first.')
      })
      .catch(e=>{ setDoctors([]); setDocsErr(e?.message||'Cannot load doctors. Is the backend running?') })
      .finally(()=>setLoadDocs(false))
  },[search])

  useEffect(()=>{loadDoctors()},[loadDoctors])

  useEffect(()=>{
    if(!selDoc||!selDate)return
    setLoadSlots(true);setSlotsMsg('');setSlots([]);setSelSlot(null)
    slotsApi.available(selDoc.id,selDate)
      .then(s=>{setSlots(s||[]);if(!s?.length)setSlotsMsg(`No slots for ${fmtDate(selDate)}. Try another date or ask the doctor to generate slots.`)})
      .catch(e=>setSlotsMsg(e?.message||'Failed to load slots'))
      .finally(()=>setLoadSlots(false))
  },[selDoc,selDate])

  async function handleBook(){
    setBooking(true);setBookErr('')
    try{const a=await appointmentsApi.book({slot_id:selSlot.id,notes});setBooked(a);setStep(4)}
    catch(e){setBookErr(e?.message||'Booking failed')}
    finally{setBooking(false)}
  }

  return(
    <div>
      <div className="ph">
        <div><div className="ph-title">Book Appointment</div><div className="ph-sub">Find a doctor and pick a slot</div></div>
        <button className="btn btn-g btn-sm" onClick={()=>setPage('dashboard')}>← Back</button>
      </div>

      {step<4&&(
        <div className="steps mb4">
          {STEPS.map((lbl,i)=>(
            <div key={lbl} style={{display:'flex',alignItems:'center',flex:i<STEPS.length-1?1:'none'}}>
              <div className="step-wrap">
                <div className={`step-c ${i+1<step?'s-done':i+1===step?'s-now':'s-todo'}`}>{i+1<step?'✓':i+1}</div>
                <div className={`step-lbl${i+1===step?' on':''}`}>{lbl}</div>
              </div>
              {i<STEPS.length-1&&<div className={`step-line${i+1<step?' done':''}`} style={{flex:1,margin:'0 6px',marginTop:'-14px'}}/>}
            </div>
          ))}
        </div>
      )}

      {step===1&&(
        <div>
          <div className="card mb4">
            <div className="cb">
              <div className="sbar mb4">
                <span className="sbar-ic">🔍</span>
                <input className="sbar-in" placeholder="Search by name or specialization..." value={search} onChange={e=>setSearch(e.target.value)}/>
                {search&&<button type="button" onClick={()=>setSearch('')} style={{padding:'0 10px',background:'none',border:'none',color:'var(--tx3)',cursor:'pointer',fontSize:16}}>✕</button>}
              </div>
              {loadDocs?<div className="lc"><Spinner lg/></div>
                :docsErr?(<div><Alert type={docsErr.includes('backend')?'error':'info'}>{docsErr}</Alert><div style={{textAlign:'center',marginTop:8}}><button className="btn btn-g btn-sm" onClick={loadDoctors}>Retry</button></div></div>)
                :doctors.length===0?<EmptyState icon="👨‍⚕️" title="No doctors found" text="Try clearing your search." action={search?<button className="btn btn-s btn-sm" onClick={()=>setSearch('')}>Clear Search</button>:null}/>
                :<div className="g3" style={{gap:10}}>
                    {doctors.map(d=>(
                      <div key={d.id} className={`doc-card${selDoc?.id===d.id?' on':''}`} onClick={()=>setSelDoc(d)}>
                        <div className="doc-av">{initials(`${d.user?.first_name||''} ${d.user?.last_name||''}`)}</div>
                        <div className="doc-n">Dr. {d.user?.first_name||'—'} {d.user?.last_name||''}</div>
                        <div className="doc-sp">{d.specialization}</div>
                        <div className="doc-m"><span>💰 {fmtCurrency(d.consultation_fee)}</span><span>⏱ {d.years_of_experience}y</span></div>
                      </div>
                    ))}
                  </div>}
            </div>
          </div>
          <div style={{display:'flex',justifyContent:'flex-end'}}>
            <button className="btn btn-p btn-lg" disabled={!selDoc} onClick={()=>setStep(2)}>Continue →</button>
          </div>
        </div>
      )}

      {step===2&&selDoc&&(
        <div className="card">
          <div className="ch" style={{borderBottom:'1px solid var(--bor)',paddingBottom:16}}>
            <div className="row">
              <div className="doc-av" style={{width:40,height:40,borderRadius:10,fontSize:15,margin:0}}>{initials(`${selDoc.user?.first_name||''}${selDoc.user?.last_name||''}`)}</div>
              <div><div style={{fontWeight:700}}>Dr. {selDoc.user?.first_name} {selDoc.user?.last_name}</div><div className="muted">{selDoc.specialization} · {fmtCurrency(selDoc.consultation_fee)}</div></div>
            </div>
          </div>
          <div className="cb">
            <div className="fg"><label className="fl">Select Date</label><input type="date" className="fi" style={{maxWidth:200}} value={selDate} min={todayStr()} onChange={e=>setSelDate(e.target.value)}/></div>
            <div className="hr"/>
            <div className="fl" style={{marginBottom:10}}>Available Slots for {fmtDate(selDate)}</div>
            {loadSlots?<div className="lc"><Spinner/></div>
              :slotsMsg?<Alert type="info">{slotsMsg}</Alert>
              :slots.length===0?<Alert type="info">No available slots. Try another date.</Alert>
              :<div className="sg">{slots.map(s=><button key={s.id} className={`sl${selSlot?.id===s.id?' on':''}`} onClick={()=>setSelSlot(s)}>{fmtTime(s.start_time)}</button>)}</div>}
          </div>
          <div style={{padding:'0 22px 20px',display:'flex',justifyContent:'space-between'}}>
            <button className="btn btn-g" onClick={()=>setStep(1)}>← Back</button>
            <button className="btn btn-p btn-lg" disabled={!selSlot} onClick={()=>setStep(3)}>Continue →</button>
          </div>
        </div>
      )}

      {step===3&&(
        <div className="card">
          <div className="ch"><div className="ct">Confirm Appointment</div></div>
          <div className="cb">
            {bookErr&&<Alert type="error">{bookErr}</Alert>}
            <div style={{background:'var(--bg)',borderRadius:'var(--r)',padding:18,marginBottom:18}}>
              <div className="g2" style={{gap:14}}>
                {[['Doctor',`Dr. ${selDoc?.user?.first_name} ${selDoc?.user?.last_name}`],['Specialization',selDoc?.specialization],['Date',fmtDate(selDate)],['Time',fmtTime(selSlot?.start_time)],['Duration',`${selSlot?.duration_minutes||30} min`],['Fee',fmtCurrency(selDoc?.consultation_fee)]].map(([lbl,v])=>(
                  <div key={lbl}><div style={{fontSize:11.5,color:'var(--tx3)',marginBottom:2}}>{lbl}</div><div style={{fontWeight:600}}>{v}</div></div>
                ))}
              </div>
            </div>
            <div className="fg"><label className="fl">Notes (optional)</label><textarea className="fi" rows={3} placeholder="Symptoms, reason for visit..." value={notes} onChange={e=>setNotes(e.target.value)} style={{resize:'vertical'}}/></div>
          </div>
          <div style={{padding:'0 22px 20px',display:'flex',justifyContent:'space-between'}}>
            <button className="btn btn-g" onClick={()=>setStep(2)}>← Back</button>
            <button className="btn btn-p btn-lg" disabled={booking} onClick={handleBook}>{booking?<><Spinner/> Booking...</>:'✓ Confirm Booking'}</button>
          </div>
        </div>
      )}

      {step===4&&booked&&(
        <div className="card" style={{textAlign:'center'}}>
          <div className="cb" style={{padding:'50px 40px'}}>
            <div style={{fontSize:60,marginBottom:18}}>🎉</div>
            <div style={{fontFamily:'Syne',fontSize:22,fontWeight:800,marginBottom:6}}>Appointment Booked!</div>
            <div className="muted mb4">Reference: <strong>{booked.id?.slice(0,14)}...</strong></div>
            <div style={{background:'var(--bg)',borderRadius:'var(--r)',padding:18,marginBottom:24,textAlign:'left'}}>
              <div className="g2" style={{gap:12}}>
                {[['Date',fmtDate(selDate)],['Time',fmtTime(selSlot?.start_time)],['Doctor',`Dr. ${selDoc?.user?.first_name} ${selDoc?.user?.last_name}`],['Status','']].map(([l,v],i)=>(
                  <div key={l}><div style={{fontSize:11.5,color:'var(--tx3)'}}>{l}</div>{i===3?<Badge status="booked"/>:<div style={{fontWeight:600}}>{v}</div>}</div>
                ))}
              </div>
            </div>
            <div style={{display:'flex',gap:10,justifyContent:'center'}}>
              <button className="btn btn-p btn-lg" onClick={()=>setPage('appointments')}>View Appointments</button>
              <button className="btn btn-g btn-lg" onClick={()=>{setStep(1);setBooked(null);setSelDoc(null);setSelSlot(null);setNotes('')}}>Book Another</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}