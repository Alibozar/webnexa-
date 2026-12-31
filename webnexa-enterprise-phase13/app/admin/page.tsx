'use client';
import { useState } from 'react';
import Link from 'next/link';
import { LockKeyhole, LogOut, RefreshCw, LayoutDashboard, Inbox, FileText } from 'lucide-react';

const API = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
type Lead = {id:number;name:string;contact:string;message:string;status:string;crm_client_id:number|null;created_at:string};
type Stats = {leads_total:number;leads_new:number;leads_in_progress:number;content_published:number};
export default function AdminPage(){
 const [email,setEmail]=useState('admin@webnexa.uz'),[password,setPassword]=useState('');
 const [token,setToken]=useState(''),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const [stats,setStats]=useState<Stats|null>(null),[leads,setLeads]=useState<Lead[]>([]);
 async function load(t:string){
  setBusy(true);setError('');
  try{
   const headers={Authorization:`Bearer ${t}`};
   const [s,l]=await Promise.all([fetch(`${API}/api/v1/admin/dashboard`,{headers}),fetch(`${API}/api/v1/admin/leads`,{headers})]);
   if(!s.ok||!l.ok) throw new Error('Session expired or API unavailable. Sign in again.');
   setStats(await s.json());setLeads(await l.json());
  }catch(e){setError(e instanceof Error?e.message:'Unable to load dashboard');}
  finally{setBusy(false);}
 }
 async function login(e:React.FormEvent){
  e.preventDefault();setBusy(true);setError('');
  try{
   const r=await fetch(`${API}/api/v1/admin/login`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email,password})});
   const data=await r.json();if(!r.ok)throw new Error(data.detail||'Login failed');
   setToken(data.access_token);sessionStorage.setItem('webnexa_admin_token',data.access_token);setPassword('');await load(data.access_token);
  }catch(e){setError(e instanceof Error?e.message:'Login failed');}finally{setBusy(false);}
 }
 async function convertLead(id:number){
  if(!token)return;
  setBusy(true);setError('');
  try{const r=await fetch(`${API}/api/v1/admin/leads/${id}/convert`,{method:'POST',headers:{'Content-Type':'application/json',Authorization:`Bearer ${token}`},body:JSON.stringify({})});const d=await r.json();if(!r.ok)throw new Error(d.detail||'Lead conversion failed');await load(token);}
  catch(e){setError(e instanceof Error?e.message:'Lead conversion failed')}finally{setBusy(false)}
 }
 async function updateStatus(id:number,status:string){
  if(!token)return;
  const r=await fetch(`${API}/api/v1/admin/leads/${id}`,{method:'PATCH',headers:{'Content-Type':'application/json',Authorization:`Bearer ${token}`},body:JSON.stringify({status})});
  if(!r.ok){setError('Could not update lead status');return;} await load(token);
 }
 if(!token)return <main className="admin-shell"><form className="admin-login" onSubmit={login}><div className="admin-logo"><LockKeyhole/> WEBNEXA / ADMIN</div><h1>Sign in</h1><p>Secure access to the company workspace.</p><label>Email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label><label>Password<input type="password" minLength={12} required value={password} onChange={e=>setPassword(e.target.value)}/></label><button disabled={busy}>{busy?'Signing in…':'Sign in'}</button>{error&&<small className="admin-error">{error}</small>}<a href="/">← Back to website</a></form></main>;
 return <main className="admin-shell"><header className="admin-top"><b>W. WEBNEXA</b><span>ADMIN CONSOLE</span><Link href="/admin/content">Content Studio</Link><Link href="/admin/users">Team</Link><Link href="/admin/crm">CRM Workspace</Link><Link href="/admin/finance">Finance</Link><Link href="/admin/operations">Operations</Link><Link href="/admin/analytics">Analytics & KPI</Link><Link href="/admin/accounting">Accounting & Payroll</Link><button onClick={()=>{setToken('');sessionStorage.removeItem('webnexa_admin_token');setStats(null);setLeads([])}}><LogOut size={16}/> Sign out</button></header><section className="admin-content"><div className="admin-heading"><div><small>OVERVIEW</small><h1>Dashboard</h1><p>Manage enquiries and monitor website activity.</p></div><button className="admin-refresh" onClick={()=>load(token)} disabled={busy}><RefreshCw size={16}/> Refresh</button></div>{error&&<p className="admin-error">{error}</p>}<div className="admin-stats">{[{label:'All enquiries',value:stats?.leads_total??'—',icon:<Inbox/>},{label:'New enquiries',value:stats?.leads_new??'—',icon:<LayoutDashboard/>},{label:'In progress',value:stats?.leads_in_progress??'—',icon:<RefreshCw/>},{label:'Published content',value:stats?.content_published??'—',icon:<FileText/>}].map(x=><article key={x.label}>{x.icon}<small>{x.label}</small><strong>{x.value}</strong></article>)}</div><div className="admin-table-wrap"><div className="admin-table-title"><h2>Recent enquiries</h2><span>{leads.length} shown</span></div><table><thead><tr><th>Client</th><th>Contact</th><th>Request</th><th>Status</th><th>Received</th><th>CRM</th></tr></thead><tbody>{leads.map(x=><tr key={x.id}><td>{x.name}</td><td>{x.contact}</td><td className="admin-message">{x.message}</td><td><select value={x.status} onChange={e=>updateStatus(x.id,e.target.value)}><option value="new">New</option><option value="in_progress">In progress</option><option value="won">Won</option><option value="lost">Lost</option></select></td><td>{new Date(x.created_at).toLocaleDateString()}</td><td>{x.crm_client_id?<span>Client #{x.crm_client_id}</span>:<button className="admin-refresh" disabled={busy} onClick={()=>convertLead(x.id)}>Convert to client</button>}</td></tr>)}</tbody></table>{!leads.length&&<p className="admin-empty">No enquiries have been received yet.</p>}</div><p className="admin-footnote">Content API is available for service, portfolio and blog records. The visual CMS editor is the next implementation step.</p></section></main>;
}
