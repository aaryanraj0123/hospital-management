import{useCallback,useEffect,useState}from'react'
import{adminApi}from'../../api/client'
import{Badge}from'../../components/ui/Badge'
import{Spinner}from'../../components/ui/Spinner'
import{Pagination}from'../../components/ui/Pagination'
import{initials}from'../../utils'

export function UserManagement(){
  const[data,setData]=useState({items:[],total:0,pages:1})
  const[loading,setLoading]=useState(true)
  const[role,setRole]=useState('')
  const[page,setPage]=useState(1)
  const load=useCallback(()=>{
    setLoading(true)
    adminApi.users({role:role||undefined,page,page_size:15}).then(setData).catch(()=>{}).finally(()=>setLoading(false))
  },[role,page])
  useEffect(()=>{load()},[load])
  async function deactivate(id){try{await adminApi.deactivate(id);load()}catch{}}
  return(
    <div>
      <div className="ph">
        <div><div className="ph-title">User Management</div><div className="ph-sub">{data.total} users</div></div>
        <div className="row" style={{gap:6}}>
          {['','admin','doctor','patient'].map(r=><button key={r||'all'} className={`btn btn-sm ${role===r?'btn-p':'btn-g'}`} onClick={()=>{setRole(r);setPage(1)}}>{r?r.charAt(0).toUpperCase()+r.slice(1):'All'}</button>)}
        </div>
      </div>
      <div className="card">
        {loading?<div className="lc"><Spinner lg/></div>:(<>
          <div className="tw">
            <table>
              <thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Status</th><th>Joined</th><th>Actions</th></tr></thead>
              <tbody>{data.items?.map(u=>(
                <tr key={u.id}>
                  <td><div className="row"><div style={{width:30,height:30,borderRadius:'50%',background:'linear-gradient(135deg,var(--ac),#2563eb)',display:'flex',alignItems:'center',justifyContent:'center',fontSize:11,fontWeight:700,color:'#fff',flexShrink:0}}>{initials(`${u.first_name} ${u.last_name}`)}</div><span style={{fontWeight:500}}>{u.first_name} {u.last_name}</span></div></td>
                  <td className="tm">{u.email}</td>
                  <td><Badge status={u.role}/></td>
                  <td><span style={{fontSize:12,fontWeight:600,color:u.is_active?'var(--green)':'var(--red)'}}>● {u.is_active?'Active':'Inactive'}</span></td>
                  <td className="tm">{new Date(u.created_at).toLocaleDateString()}</td>
                  <td>{u.is_active&&u.role!=='admin'&&<button className="btn btn-d btn-sm" onClick={()=>deactivate(u.id)}>Deactivate</button>}</td>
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