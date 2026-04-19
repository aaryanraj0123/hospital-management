import{createContext,useContext,useState,useEffect}from 'react'
import{authApi}from '../api/client'
const C=createContext(null)
export function AuthProvider({children}){
  const[user,setUser]=useState(null)
  const[loading,setLoading]=useState(true)
  useEffect(()=>{
    const t=localStorage.getItem('hms_token')
    if(!t){setLoading(false);return}
    authApi.me().then(setUser).catch(()=>localStorage.removeItem('hms_token')).finally(()=>setLoading(false))
  },[])
  const login=(token,u)=>{localStorage.setItem('hms_token',token);setUser(u)}
  const logout=()=>{localStorage.removeItem('hms_token');setUser(null)}
  return<C.Provider value={{user,loading,login,logout}}>{children}</C.Provider>
}
export const useAuth=()=>{const c=useContext(C);if(!c)throw new Error('useAuth outside AuthProvider');return c}