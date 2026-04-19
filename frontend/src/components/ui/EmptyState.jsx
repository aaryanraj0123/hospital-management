export function EmptyState({icon,title,text,action}){
  return(<div className="empty"><div className="empty-ic">{icon}</div><div className="empty-t">{title}</div><div className="empty-s">{text}</div>{action}</div>)
}