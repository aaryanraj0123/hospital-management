export const fmtDate=(d)=>{
  if(!d)return'—'
  const dt=new Date(d+'T00:00:00')
  return dt.toLocaleDateString('en-IN',{weekday:'short',day:'numeric',month:'short',year:'numeric'})
}
export const fmtTime=(t)=>{
  if(!t)return'—'
  const[h,m]=String(t).split(':')
  const hr=parseInt(h)
  return`${hr===0?12:hr>12?hr-12:hr}:${m||'00'} ${hr>=12?'PM':'AM'}`
}
export const fmtCurrency=(p)=>`₹${((p||0)/100).toLocaleString('en-IN')}`
export const initials=(n)=>(n||'').split(' ').filter(Boolean).map(w=>w[0]).join('').toUpperCase().slice(0,2)||'?'
export const todayStr=()=>new Date().toISOString().split('T')[0]