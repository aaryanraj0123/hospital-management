import { useState } from 'react'
import { useAuth } from './context/AuthContext'
import { Sidebar } from './components/layout/Sidebar'
import { TopBar } from './components/layout/TopBar'
import { Spinner } from './components/ui/Spinner'

import { AuthPage } from './pages/auth/AuthPage'
import { PatientDashboard } from './pages/patient/PatientDashboard'
import { BookAppointment } from './pages/patient/BookAppointment'
import { PatientProfile } from './pages/patient/PatientProfile'
import { AppointmentsList } from './pages/shared/AppointmentsList'
import { DoctorDashboard } from './pages/doctor/DoctorDashboard'
import { DoctorSchedule } from './pages/doctor/DoctorSchedule'
import { SlotGenerator } from './pages/doctor/SlotGenerator'
import { AdminDashboard } from './pages/admin/AdminDashboard'
import { UserManagement } from './pages/admin/UserManagement'
import { AuditLogs } from './pages/admin/AuditLogs'
import { DepartmentsPage } from './pages/admin/DepartmentsPage'

function Shell() {
  const { user } = useAuth()
  const [page, setPage] = useState('dashboard')

  function Page() {
    const r = user?.role
    if (r === 'patient') {
      if (page === 'dashboard')    return <PatientDashboard setPage={setPage} />
      if (page === 'book')         return <BookAppointment setPage={setPage} />
      if (page === 'appointments') return <AppointmentsList />
      if (page === 'profile')      return <PatientProfile />
    }
    if (r === 'doctor') {
      if (page === 'dashboard')    return <DoctorDashboard setPage={setPage} />
      if (page === 'appointments') return <AppointmentsList />
      if (page === 'schedule')     return <DoctorSchedule />
      if (page === 'slots')        return <SlotGenerator />
    }
    if (r === 'admin') {
      if (page === 'dashboard')    return <AdminDashboard setPage={setPage} />
      if (page === 'appointments') return <AppointmentsList />
      if (page === 'users')        return <UserManagement />
      if (page === 'audit')        return <AuditLogs />
      if (page === 'departments')  return <DepartmentsPage />
    }
    return <div style={{ padding: 40, color: 'var(--tx2)' }}>Page not found</div>
  }

  return (
    <div className="app">
      <Sidebar page={page} setPage={setPage} />
      <div className="main">
        <TopBar page={page} />
        <div className="content">
          <Page />
        </div>
      </div>
    </div>
  )
}

export default function App() {
  const { user, loading } = useAuth()

  if (loading) {
    return (
      <div style={{
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        height: '100vh', flexDirection: 'column', gap: 16,
        background: 'var(--bg)',
      }}>
        <div style={{
          width: 52, height: 52, background: 'var(--ac)', borderRadius: 16,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: 'Syne, sans-serif', fontWeight: 800, fontSize: 24, color: '#fff',
        }}>M</div>
        <Spinner lg />
        <div style={{ fontSize: 13, color: 'var(--tx3)' }}>Loading MediCore...</div>
      </div>
    )
  }

  if (!user) return <AuthPage />

  return <Shell />
}
