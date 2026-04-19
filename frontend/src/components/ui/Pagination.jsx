export function Pagination({page,pages,onChange}){
  if(!pages||pages<=1)return null
  return(<div className="pg">{Array.from({length:Math.min(pages,8)},(_,i)=>i+1).map(n=>(<button key={n} className={`btn btn-sm ${page===n?'btn-p':'btn-g'}`} onClick={()=>onChange(n)}>{n}</button>))}</div>)
}