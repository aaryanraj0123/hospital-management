import { useState } from 'react'
import { useAuth } from '../../context/AuthContext'
import { authApi } from '../../api/client'
import { Alert } from '../../components/ui/Alert'
import { Spinner } from '../../components/ui/Spinner'

const CREDS = [
  { role:'admin',   email:'admin@medicore.dev',    pw:'Admin@1234',   label:'Admin' },
  { role:'doctor',  email:'dr.priya@medicore.dev', pw:'Doctor@1234',  label:'Dr. Priya' },
  { role:'doctor',  email:'dr.rahul@medicore.dev', pw:'Doctor@1234',  label:'Dr. Rahul' },
  { role:'doctor',  email:'dr.sunita@medicore.dev',pw:'Doctor@1234',  label:'Dr. Sunita' },
  { role:'doctor',  email:'dr.arjun@medicore.dev', pw:'Doctor@1234',  label:'Dr. Arjun' },
  { role:'doctor',  email:'dr.kavya@medicore.dev', pw:'Doctor@1234',  label:'Dr. Kavya' },
  { role:'patient', email:'alice@medicore.dev',     pw:'Patient@1234', label:'Alice' },
  { role:'patient', email:'bob@medicore.dev',       pw:'Patient@1234', label:'Bob' },
  { role:'patient', email:'carol@medicore.dev',     pw:'Patient@1234', label:'Carol' },
]

export function AuthPage() {
  const [tab, setTab] = useState('login')
  const [form, setForm] = useState({ email:'', password:'', first_name:'', last_name:'', role:'patient' })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const { login } = useAuth()

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))

  async function submit(e) {
    e.preventDefault(); setError(''); setLoading(true)
    try {
      if (tab === 'login') {
        const data = await authApi.login(form.email, form.password)
        login(data.access_token, data.user)
      } else {
        await authApi.register({ email:form.email, password:form.password, first_name:form.first_name, last_name:form.last_name, role:form.role })
        const data = await authApi.login(form.email, form.password)
        login(data.access_token, data.user)
      }
    } catch(e) {
      setError(e?.message || 'Failed. Make sure the backend is running on port 8000.')
    } finally { setLoading(false) }
  }

  function quickLogin(email, pw) { set('email', email); set('password', pw); setTab('login'); setError('') }

  return (
    <div className="auth-wrap">
      {/* Left */}
      <div className="auth-left">
        <div className="auth-glow1"/><div className="auth-glow2"/>
        <div className="auth-brand">
          <div className="auth-logo">M</div>
          <div className="auth-name">Medi<span>Core</span></div>
          <div className="auth-tag">Modern hospital management for doctors, patients, and administrators.</div>
        </div>
        <div className="auth-feats">
          {[
            {icon:'🔒',title:'Zero double-bookings',desc:'Atomic slot locking via PostgreSQL FOR UPDATE'},
            {icon:'🏥',title:'Role-based access',desc:'Separate flows for patients, doctors, admins'},
            {icon:'📋',title:'Immutable audit trail',desc:'Every action logged with full before/after state'},
          ].map(f=>(
            <div key={f.title} className="auth-feat">
              <div className="auth-feat-ic">{f.icon}</div>
              <div><h4>{f.title}</h4><p>{f.desc}</p></div>
            </div>
          ))}
        </div>
      </div>

      {/* Right */}
      <div className="auth-right">
        <div className="auth-form">
          <div className="auth-tabs">
            <button className={`auth-tab${tab==='login'?' on':''}`} onClick={()=>{setTab('login');setError('')}}>Sign In</button>
            <button className={`auth-tab${tab==='register'?' on':''}`} onClick={()=>{setTab('register');setError('')}}>Register</button>
          </div>

          <h2 className="auth-h">{tab==='login'?'Welcome back':'Create account'}</h2>
          <p className="auth-sub">{tab==='login'?'Sign in to your MediCore account':'Join as a patient or doctor'}</p>

          {error && <Alert type="error">{error}</Alert>}

          <form onSubmit={submit}>
            {tab==='register'&&(
              <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:12,marginBottom:16}}>
                <div><label className="fl">First Name</label><input className="fi" placeholder="Alice" value={form.first_name} onChange={e=>set('first_name',e.target.value)} required/></div>
                <div><label className="fl">Last Name</label><input className="fi" placeholder="Johnson" value={form.last_name} onChange={e=>set('last_name',e.target.value)} required/></div>
              </div>
            )}
            <div className="fg">
              <label className="fl">Email Address</label>
              <input className="fi" type="email" placeholder="you@example.com" value={form.email} onChange={e=>set('email',e.target.value)} required/>
            </div>
            <div className="fg">
              <label className="fl">Password</label>
              <input className="fi" type="password" placeholder={tab==='register'?'Min 8 chars, 1 uppercase, 1 digit':'••••••••'} value={form.password} onChange={e=>set('password',e.target.value)} required/>
            </div>
            {tab==='register'&&(
              <div className="fg">
                <label className="fl">I am a</label>
                <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:10}}>
                  {['patient','doctor'].map(r=>(
                    <button key={r} type="button" onClick={()=>set('role',r)} style={{padding:'12px',border:`2px solid ${form.role===r?'var(--ac)':'var(--bor2)'}`,borderRadius:10,background:form.role===r?'rgba(0,200,150,.08)':'transparent',cursor:'pointer',fontWeight:600,fontSize:14,color:form.role===r?'var(--ac2)':'var(--tx2)',transition:'all .15s'}}>
                      {r==='patient'?'🧑‍⚕️':'👨‍⚕️'} {r.charAt(0).toUpperCase()+r.slice(1)}
                    </button>
                  ))}
                </div>
              </div>
            )}
            <button className="btn btn-p btn-lg" type="submit" style={{width:'100%',marginTop:8,justifyContent:'center'}} disabled={loading}>
              {loading?<Spinner/>:(tab==='login'?'Sign In':'Create Account')}
            </button>
          </form>

          {/* Quick test credentials */}
          <div style={{marginTop:20,padding:16,background:'var(--bg)',borderRadius:10}}>
            <div style={{fontSize:11,fontWeight:600,color:'var(--tx3)',marginBottom:10,textTransform:'uppercase',letterSpacing:'.5px'}}>One-click test logins</div>
            <div style={{display:'flex',flexDirection:'column',gap:6}}>
              {CREDS.map(c=>(
                <button key={c.email} type="button" onClick={()=>quickLogin(c.email,c.pw)}
                  style={{display:'flex',alignItems:'center',gap:10,padding:'7px 10px',borderRadius:7,border:'1px solid var(--bor)',background:'var(--card)',cursor:'pointer',textAlign:'left',transition:'all .15s',width:'100%'}}
                  onMouseEnter={e=>e.currentTarget.style.borderColor='var(--ac)'}
                  onMouseLeave={e=>e.currentTarget.style.borderColor='var(--bor)'}>
                  <span className={`rpill rpill-${c.role}`} style={{width:56,textAlign:'center',fontSize:11}}>{c.role}</span>
                  <span style={{fontSize:12.5,color:'var(--tx)',flex:1}}>{c.label}</span>
                  <span style={{fontSize:11.5,color:'var(--tx3)',fontFamily:'monospace'}}>{c.email}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
