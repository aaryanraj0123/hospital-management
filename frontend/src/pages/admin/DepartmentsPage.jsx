import{useEffect,useState}from'react'
import{departmentsApi}from'../../api/client'
import{Modal}from'../../components/ui/Modal'
import{Alert}from'../../components/ui/Alert'
import{Spinner}from'../../components/ui/Spinner'
import{EmptyState}from'../../components/ui/EmptyState'

export function DepartmentsPage(){
  const[data,setData]=useState({items:[]})
  const[loading,setLoading]=useState(true)
  const[showAdd,setShowAdd]=useState(false)
  const[form,setForm]=useState({name:'',description:''})
  const[saving,setSaving]=useState(false)
  const[err,setErr]=useState('')
  const load=()=>departmentsApi.list().then(setData).catch(()=>{}).finally(()=>setLoading(false))
  useEffect(()=>{load()},[])
  async function add(e){
    e.preventDefault();setSaving(true);setErr('')
    try{await departmentsApi.create(form);await load();setShowAdd(false);setForm({name:'',description:''})}
    catch(e){setErr(e?.message||'Error')}finally{setSaving(false)}
  }
  return(
    <div>
      {showAdd&&<Modal title="Add Department" onClose={()=>setShowAdd(false)} footer={<><button className="btn btn-g" onClick={()=>setShowAdd(false)}>Cancel</button><button className="btn btn-p" disabled={saving} onClick={add}>{saving?<Spinner/>:'Create'}</button></>}>
        {err&&<Alert type="error">{err}</Alert>}
        <div className="fg"><label className="fl">Name</label><input className="fi" placeholder="Cardiology" value={form.name} onChange={e=>setForm(f=>({...f,name:e.target.value}))} required/></div>
        <div className="fg"><label className="fl">Description</label><textarea className="fi" rows={3} value={form.description} onChange={e=>setForm(f=>({...f,description:e.target.value}))}/></div>
      </Modal>}
      <div className="ph"><div className="ph-title">Departments</div><button className="btn btn-p" onClick={()=>setShowAdd(true)}>+ Add</button></div>
      <div className="card">
        {loading?<div className="lc"><Spinner lg/></div>
          :data.items?.length===0?<EmptyState icon="🏥" title="No departments" text="Add departments to organize doctors." action={<button className="btn btn-p" onClick={()=>setShowAdd(true)}>Add First</button>}/>
          :<div className="tw"><table>
            <thead><tr><th>Name</th><th>Description</th></tr></thead>
            <tbody>{data.items?.map(d=><tr key={d.id}><td style={{fontWeight:600}}>🏥 {d.name}</td><td className="tm">{d.description||'—'}</td></tr>)}</tbody>
          </table></div>}
      </div>
    </div>
  )
}