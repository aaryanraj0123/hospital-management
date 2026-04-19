import{useEffect,useState}from'react'
import{patientsApi}from'../../api/client'
import{Alert}from'../../components/ui/Alert'
import{Spinner}from'../../components/ui/Spinner'
import{Badge}from'../../components/ui/Badge'
import{useAuth}from'../../context/AuthContext'
import{initials}from'../../utils'

export function PatientProfile(){
  const{user}=useAuth()
  const[form,setForm]=useState({phone:'',address:'',blood_group:'',emergency_contact:''})
  const[saving,setSaving]=useState(false)
  const[saved,setSaved]=useState(false)
  const[err,setErr]=useState('')
  useEffect(()=>{patientsApi.me().then(p=>setForm({phone:p.phone||'',address:p.address||'',blood_group:p.blood_group||'',emergency_contact:p.emergency_contact||''})).catch(()=>{})},[])
  async function save(e){
    e.preventDefault();setSaving(true);setErr('')
    try{await patientsApi.update(form);setSaved(true);setTimeout(()=>setSaved(false),3000)}
    catch(e){setErr(e?.message||'Save failed')}finally{setSaving(false)}
  }
  return(
    <div>
      <div className="ph"><div className="ph-title">My Profile</div></div>
      <div style={{display:'grid',gridTemplateColumns:'260px 1fr',gap:18}}>
        <div className="card" style={{height:'fit-content'}}>
          <div className="cb" style={{textAlign:'center',padding:'26px 22px'}}>
            <div style={{width:76,height:76,borderRadius:'50%',margin:'0 auto 14px',background:'linear-gradient(135deg,var(--ac),#2563eb)',display:'flex',alignItems:'center',justifyContent:'center',fontFamily:'Syne',fontWeight:800,fontSize:26,color:'#fff'}}>
              {initials(`${user?.first_name||''} ${user?.last_name||''}`)}
            </div>
            <div style={{fontFamily:'Syne',fontSize:17,fontWeight:700}}>{user?.first_name} {user?.last_name}</div>
            <div className="muted" style={{marginBottom:10}}>{user?.email}</div>
            <Badge status={user?.role}/>
            <div className="hr"/>
            <div style={{fontSize:11.5,color:'var(--tx3)'}}>Member since {new Date(user?.created_at||Date.now()).getFullYear()}</div>
          </div>
        </div>
        <div className="card">
          <div className="ch"><div className="ct">Health Information</div></div>
          <div className="cb">
            {err&&<Alert type="error">{err}</Alert>}
            {saved&&<Alert type="success">Profile updated!</Alert>}
            <form onSubmit={save}>
              <div className="g2">
                <div className="fg"><label className="fl">Phone</label><input className="fi" placeholder="+91 9876543210" value={form.phone} onChange={e=>setForm(f=>({...f,phone:e.target.value}))}/></div>
                <div className="fg"><label className="fl">Blood Group</label><select className="fsel" value={form.blood_group} onChange={e=>setForm(f=>({...f,blood_group:e.target.value}))}><option value="">Select</option>{['A+','A-','B+','B-','AB+','AB-','O+','O-'].map(b=><option key={b} value={b}>{b}</option>)}</select></div>
                <div className="fg" style={{gridColumn:'1/-1'}}><label className="fl">Address</label><textarea className="fi" rows={2} value={form.address} onChange={e=>setForm(f=>({...f,address:e.target.value}))} style={{resize:'vertical'}}/></div>
                <div className="fg"><label className="fl">Emergency Contact</label><input className="fi" placeholder="+91 9876543210" value={form.emergency_contact} onChange={e=>setForm(f=>({...f,emergency_contact:e.target.value}))}/></div>
              </div>
              <button className="btn btn-p" type="submit" disabled={saving}>{saving?<><Spinner/> Saving...</>:'Save Profile'}</button>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}