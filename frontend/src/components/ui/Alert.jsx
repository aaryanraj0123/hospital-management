export function Alert({type='error',children}){
  const ic={error:'✕',success:'✓',info:'ℹ',warning:'⚠'}
  const cls={error:'al-e',success:'al-ok',info:'al-i',warning:'al-w'}
  return(<div className={`alert ${cls[type]||'al-i'}`}><span style={{fontWeight:700,flexShrink:0}}>{ic[type]}</span><span>{children}</span></div>)
}