import { useAuth } from '../../context/AuthContext'
import { initials } from '../../utils'

const PATIENT_NAV = [
  { id:'dashboard', icon:'⊞', label:'Dashboard' },
  { id:'book',      icon:'＋', label:'Book Appointment' },
  { id:'appointments', icon:'📅', label:'My Appointments' },
  { id:'profile',   icon:'◉', label:'My Profile' },
]
const DOCTOR_NAV = [
  { id:'dashboard', icon:'⊞', label:'Dashboard' },
  { id:'appointments', icon:'📅', label:'Appointments' },
  { id:'schedule',  icon:'🗓', label:'My Schedule' },
  { id:'slots',     icon:'⏱', label:'Slot Generator' },
]
const ADMIN_NAV = [
  { id:'dashboard', icon:'⊞', label:'Dashboard' },
  { id:'appointments', icon:'📅', label:'Appointments' },
  { id:'users',     icon:'👥', label:'Users' },
  { id:'departments', icon:'🏥', label:'Departments' },
  { id:'audit',     icon:'🔍', label:'Audit Logs' },
]

export function Sidebar({ page, setPage }) {
  const { user, logout } = useAuth()
  const nav = user?.role === 'admin' ? ADMIN_NAV : user?.role === 'doctor' ? DOCTOR_NAV : PATIENT_NAV

  return (
    <div className="sidebar">
      <div className="sb-logo">
        <div className="sb-mark">M</div>
        <div className="sb-name">Medi<span>Core</span></div>
      </div>
      <div className="sb-nav">
        <span className="sb-section-label">Navigation</span>
        {nav.map(item => (
          <button key={item.id} className={`sb-item${page === item.id ? ' active' : ''}`} onClick={() => setPage(item.id)}>
            <span className="sb-icon">{item.icon}</span>{item.label}
          </button>
        ))}
      </div>
      <div className="sb-foot">
        <div className="sb-avatar">{initials(`${user?.first_name || ''} ${user?.last_name || ''}`)}</div>
        <div style={{ flex: 1, overflow: 'hidden' }}>
          <div className="sb-uname">{user?.first_name} {user?.last_name}</div>
          <div className="sb-urole">{user?.role}</div>
        </div>
        <button className="sb-out" onClick={logout} title="Sign out">⏻</button>
      </div>
    </div>
  )
}
