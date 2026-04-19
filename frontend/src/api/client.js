import axios from 'axios'
const BASE=import.meta.env.VITE_API_URL||'http://localhost:8000/api/v1'
export const api=axios.create({baseURL:BASE,timeout:15000})
api.interceptors.request.use(c=>{const t=localStorage.getItem('hms_token');if(t)c.headers.Authorization=`Bearer ${t}`;return c})
api.interceptors.response.use(r=>r,err=>{
  const message=err.response?.data?.error?.message||err.response?.data?.detail||err.message||'Network error'
  return Promise.reject({message,status:err.response?.status||0})
})
export const authApi={
  register:d=>api.post('/auth/register',d).then(r=>r.data),
  login:(e,p)=>api.post('/auth/login',{email:e,password:p}).then(r=>r.data),
  me:()=>api.get('/auth/me').then(r=>r.data),
}
export const doctorsApi={
  search:p=>api.get('/doctors/',{params:p}).then(r=>r.data),
  get:id=>api.get(`/doctors/${id}`).then(r=>r.data),
  update:(id,d)=>api.put(`/doctors/${id}`,d).then(r=>r.data),
}
export const patientsApi={
  me:()=>api.get('/patients/me').then(r=>r.data),
  update:d=>api.put('/patients/me',d).then(r=>r.data),
}
export const schedulesApi={
  list:id=>api.get(`/schedules/doctor/${id}`).then(r=>r.data),
  create:(id,d)=>api.post(`/schedules/doctor/${id}`,d).then(r=>r.data),
  delete:id=>api.delete(`/schedules/${id}`).then(r=>r.data),
}
export const slotsApi={
  available:(docId,date)=>api.get('/slots/available',{params:{doctor_id:docId,date}}).then(r=>r.data),
  generate:d=>api.post('/slots/generate',d).then(r=>r.data),
}
export const appointmentsApi={
  list:p=>api.get('/appointments/',{params:p}).then(r=>r.data),
  book:d=>api.post('/appointments/',d).then(r=>r.data),
  cancel:(id,reason)=>api.patch(`/appointments/${id}/cancel`,{cancellation_reason:reason}).then(r=>r.data),
  confirm:id=>api.patch(`/appointments/${id}/confirm`).then(r=>r.data),
  complete:id=>api.patch(`/appointments/${id}/complete`).then(r=>r.data),
}
export const departmentsApi={
  list:()=>api.get('/departments/').then(r=>r.data),
  create:d=>api.post('/departments/',d).then(r=>r.data),
}
export const adminApi={
  users:p=>api.get('/admin/users',{params:p}).then(r=>r.data),
  deactivate:id=>api.patch(`/admin/users/${id}/deactivate`).then(r=>r.data),
  stats:()=>api.get('/admin/stats').then(r=>r.data),
}
export const auditApi={
  list:p=>api.get('/audit-logs/',{params:p}).then(r=>r.data),
}