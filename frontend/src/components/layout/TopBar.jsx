import { useAuth } from '../../context/AuthContext'

const TITLES = {
  dashboard:'Dashboard', book:'Book Appointment', appointments:'Appointments',
  profile:'My Profile', schedule:'My Schedule', slots:'Slot Generator',
  users:'Users', audit:'Audit Logs', departments:'Departments',
}

export function TopBar({ page }) {
  const { user } = useAuth()
  return (
    <div className="topbar">
      <div className="topbar-title">{TITLES[page] || 'MediCore'}</div>
      <span className={`rpill rpill-${user?.role}`}>{user?.role}</span>
      <span className="muted" style={{ fontSize:12 }}>{user?.email}</span>
    </div>
  )
}
