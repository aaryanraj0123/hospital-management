import{useCallback,useEffect,useState}from'react'
import{auditApi}from'../../api/client'
import{Spinner}from'../../components/ui/Spinner'
import{EmptyState}from'../../components/ui/EmptyState'
import{Pagination}from'../../components/ui/Pagination'
import{Modal}from'../../components/ui/Modal'

const AC={register:'#eff6ff',login:'#eff6ff',login_failed:'#fef2f2',book:'#eff6ff',cancel:'#fef2f2',confirm:'#ecfdf5',complete:'#f0fdf4',reschedule:'#f5f3ff',payment_initiate:'#fffbeb',payment_complete:'#ecfdf5',refund:'#fffbeb'}
const ATC={register:'#2563eb',login:'#2563eb',login_failed:'#dc2626',book:'#2563eb',cancel:'#dc2626',confirm:'#059669',complete:'#15803d',reschedule:'#7c3aed',payment_initiate:'#d97706',payment_complete:'#059669',refund:'#d97706'}

export function AuditLogs(){
  const[data,setData]=useState({items:[],total:0,pages:1})
  const[loading,setLoading]=useState(true)
  const[action,setAction]=useState('')
  const[entity,setEntity]=useState('')
  const[page,setPage]=useState(1)
  const[sel,setSel]=useState(null)
  const load=useCallback(()=>{
    setLoading(true)
    auditApi.list({action:action||undefined,entity_type:entity||undefined,page,page_size:20}).then(setData).catch(()=>{}).finally(()=>setLoading(false))
  },[action,entity,page])
  useEffect(()=>{load()},[load])
  return(
    <div>
      {sel&&(
        <Modal title="Audit Log Detail" onClose={()=>setSel(null)}>
          <div style={{display:'grid',gap:10}}>
            {[['ID',sel.id],['Action',sel.action],['Entity',`${sel.entity_type} / ${sel.entity_id||'—'}`],['Actor',sel.actor_id||'System'],['IP',sel.ip_address||'—'],['Time',new Date(sel.created_at).toLocaleString()]].map(([k,v])=>(
              <div key={k} className="row" style={{alignItems:'flex-start'}}>
                <span style={{width:60,fontSize:11.5,color:'var(--tx3)',flexShrink:0,paddingTop:2}}>{k}</span>
                <span style={{fontSize:13.5,fontWeight:500,wordBreak:'break-all'}}>{v}</span>
              </div>
            ))}
            {sel.old_value&&<div><div style={{fontSize:11.5,color:'var(--tx3)',marginBottom:5}}>Before</div><pre style={{background:'var(--bg)',padding:'9px 12px',borderRadius:'var(--r)',fontSize:11.5,overflow:'auto',maxHeight:200}}>{JSON.stringify(sel.old_value,null,2)}</pre></div>}
            {sel.new_value&&<div><div style={{fontSize:11.5,color:'var(--tx3)',marginBottom:5}}>After</div><pre style={{background:'rgba(0,200,150,.06)',padding:'9px 12px',borderRadius:'var(--r)',fontSize:11.5,overflow:'auto',maxHeight:200}}>{JSON.stringify(sel.new_value,null,2)}</pre></div>}
          </div>
        </Modal>
      )}
      <div className="ph">
        <div><div className="ph-title">Audit Logs</div><div className="ph-sub">{data.total} immutable records</div></div>
        <div className="row">
          <select className="fsel" style={{height:34,fontSize:12.5,width:160}} value={action} onChange={e=>{setAction(e.target.value);setPage(1)}}>
            <option value="">All Actions</option>
            {['register','login','login_failed','book','cancel','confirm','complete','reschedule','payment_initiate','payment_complete','refund'].map(a=><option key={a} value={a}>{a}</option>)}
          </select>
          <select className="fsel" style={{height:34,fontSize:12.5,width:130}} value={entity} onChange={e=>{setEntity(e.target.value);setPage(1)}}>
            <option value="">All Entities</option>
            {['user','appointment','slot','payment','doctor','patient'].map(e=><option key={e} value={e}>{e}</option>)}
          </select>
        </div>
      </div>
      <div className="card">
        {loading?<div className="lc"><Spinner lg/></div>
          :data.items?.length===0?<EmptyState icon="📋" title="No audit logs" text="Actions will appear here."/>
          :(<>
              <div className="tw">
                <table>
                  <thead><tr><th>Time</th><th>Action</th><th>Entity</th><th>Entity ID</th><th>Actor</th><th></th></tr></thead>
                  <tbody>{data.items?.map(log=>(
                    <tr key={log.id} onClick={()=>setSel(log)} style={{cursor:'pointer'}}>
                      <td className="tm" style={{fontSize:11.5}}>{new Date(log.created_at).toLocaleString()}</td>
                      <td><span style={{background:AC[log.action]||'var(--bg)',color:ATC[log.action]||'var(--tx2)',padding:'3px 10px',borderRadius:'var(--r-full)',fontSize:12,fontWeight:600}}>{log.action}</span></td>
                      <td className="tm">{log.entity_type}</td>
                      <td className="tm" style={{fontSize:11.5,fontFamily:'monospace'}}>{log.entity_id?.slice(0,10)||'—'}</td>
                      <td className="tm" style={{fontSize:11.5,fontFamily:'monospace'}}>{log.actor_id?.slice(0,10)||'System'}</td>
                      <td style={{color:'var(--ac)',fontSize:12.5}}>View →</td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
              <Pagination page={page} pages={data.pages} onChange={setPage}/>
            </>)}
      </div>
    </div>
  )
}