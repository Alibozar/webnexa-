'use client';
import {useEffect,useState} from 'react';
import Link from 'next/link';
import {ArrowLeft,RefreshCw,BarChart3,Users,BriefcaseBusiness,Wallet,ClipboardList,Download} from 'lucide-react';

const API=process.env.NEXT_PUBLIC_API_BASE_URL||'http://localhost:8000';
type Tot={currency:string;count:number;amount:number};
type Analytics={
 period:{from_date:string|null;to_date:string|null};
 leads:{total:number;new:number;in_progress:number;converted:number;lost:number;open:number;conversion_rate:number};
 deals:{total:number;won:number;lost:number;win_rate:number;pipeline:{stage:string;currency:string;count:number;amount:number;weighted_amount:number}[]};
 finance:{payments:Tot[];expenses:Tot[];invoices_issued:Tot[];outstanding_invoices:Tot[]};
 projects:{active:number;overdue:number;financials:{project_id:number;name:string;currency:string;budget:number;attributed_expenses:number;attributed_payments:number;cash_margin:number}[]};
 staff_workload:{user_id:number;name:string;role:string;assigned:number;completed:number;overdue:number}[];
 tasks:{in_period:number;completed_in_period:number;overdue_current:number};
};
const money=(n:number,c:string)=>`${n.toLocaleString()} ${c}`;
export default function AnalyticsPage(){
 const [token,setToken]=useState(''),[data,setData]=useState<Analytics|null>(null);
 const [from,setFrom]=useState(''),[to,setTo]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState('');
 useEffect(()=>setToken(sessionStorage.getItem('webnexa_admin_token')||''),[]);
 async function load(t=token){
  if(!t)return;setBusy(true);setError('');
  try{const params=new URLSearchParams();if(from)params.set('from_date',from);if(to)params.set('to_date',to);
   const r=await fetch(`${API}/api/v1/admin/analytics/overview?${params.toString()}`,{headers:{Authorization:`Bearer ${t}`}});
   const d=await r.json();if(!r.ok)throw new Error(d.detail||'Analytics request failed');setData(d);
  }catch(e){setError(e instanceof Error?e.message:'Could not load analytics')}finally{setBusy(false)}
 }
 useEffect(()=>{if(token)load(token)},[token]);
 if(!token)return <main className="admin-shell"><section className="admin-login"><h1>Admin session required</h1><Link href="/admin">Sign in at admin console</Link></section></main>;
 const cards=[['Leads',data?.leads.total??'—',<Users/>],['Lead conversion',data?`${data.leads.conversion_rate}%`:'—',<BarChart3/>],['Deal win rate',data?`${data.deals.win_rate}%`:'—',<BriefcaseBusiness/>],['Active projects',data?.projects.active??'—',<ClipboardList/>],['Overdue tasks',data?.tasks.overdue_current??'—',<Wallet/>]];
 return <main className="admin-shell"><header className="admin-top"><b>W. WEBNEXA</b><span>ANALYTICS & BI</span><Link href="/admin"><ArrowLeft size={15}/> Dashboard</Link><Link href="/admin/operations">Operations</Link><Link href="/admin/finance">Finance</Link></header><section className="admin-content">
 <div className="admin-heading"><div><small>MANAGEMENT INTELLIGENCE</small><h1>Analytics & KPI</h1><p>Sales, finance, projects and team workload in one view.</p></div><button className="admin-refresh" onClick={()=>load()} disabled={busy}><RefreshCw size={16}/> Refresh</button></div>
 <div className="cms-editor" style={{display:'flex',gap:12,alignItems:'end',flexWrap:'wrap',marginBottom:20}}><label>From date<input type="date" value={from} onChange={e=>setFrom(e.target.value)}/></label><label>To date<input type="date" value={to} onChange={e=>setTo(e.target.value)}/></label><button className="admin-refresh" onClick={()=>load()} disabled={busy}>Apply period</button><button className="admin-refresh" onClick={()=>{setFrom('');setTo('');setTimeout(()=>load(),0)}} disabled={busy}>All time</button></div>
 {error&&<p className="admin-error">{error}</p>}
 <div className="admin-stats">{cards.map(([label,value,ico])=><article key={String(label)}>{ico}<small>{label}</small><strong>{value}</strong></article>)}</div>
 <div className="cms-layout"><section className="cms-list"><h2>Lead funnel</h2><div className="admin-stats">{[['New',data?.leads.new??'—'],['In progress',data?.leads.in_progress??'—'],['Converted',data?.leads.converted??'—'],['Lost',data?.leads.lost??'—']].map(([k,v])=><article key={String(k)}><small>{k}</small><strong>{v}</strong></article>)}</div><h2>Sales pipeline</h2>{(data?.deals.pipeline||[]).map(x=><article className="cms-item" key={`${x.stage}-${x.currency}`}><div className="cms-item-main"><b>{x.stage} · {x.currency}</b><span>{x.count} deals · weighted {money(x.weighted_amount,x.currency)}</span><small>Pipeline value: {money(x.amount,x.currency)}</small></div></article>)}{!data?.deals.pipeline.length&&<p className="admin-empty">No deals in this period.</p>}</section>
 <section className="cms-list"><h2>Finance summary</h2><h3>Payments received</h3>{(data?.finance.payments||[]).map(x=><article className="cms-item" key={`p-${x.currency}`}><div className="cms-item-main"><b>{money(x.amount,x.currency)}</b><span>{x.count} payments</span></div></article>)}<h3>Expenses</h3>{(data?.finance.expenses||[]).map(x=><article className="cms-item" key={`e-${x.currency}`}><div className="cms-item-main"><b>{money(x.amount,x.currency)}</b><span>{x.count} expense records</span></div></article>)}<h3>Outstanding invoices</h3>{(data?.finance.outstanding_invoices||[]).map(x=><article className="cms-item" key={`o-${x.currency}`}><div className="cms-item-main"><b>{money(x.amount,x.currency)}</b><span>{x.count} unpaid balances</span></div></article>)}<p className="admin-footnote">Currencies are kept separate. Outstanding balances use recorded payments across all dates against invoices issued in the selected period.</p></section></div>
 <section className="cms-list"><h2>Project financials</h2><p className="admin-footnote">Only project-linked payments and expenses are attributed. Cash margin is not accounting profit.</p>{(data?.projects.financials||[]).map(x=><article className="cms-item" key={x.project_id}><div className="cms-item-main"><b>{x.name}</b><span>Budget: {money(x.budget,x.currency)} · Payments: {money(x.attributed_payments,x.currency)}</span><small>Expenses: {money(x.attributed_expenses,x.currency)} · Cash margin: {money(x.cash_margin,x.currency)}</small></div></article>)}{!data?.projects.financials.length&&<p className="admin-empty">No projects available.</p>}</section>
 <section className="cms-list"><h2>Staff workload</h2><p className="admin-footnote">Operational counts only; these are not employee performance ratings.</p><div className="admin-table-wrap"><table><thead><tr><th>Team member</th><th>Role</th><th>Assigned</th><th>Completed</th><th>Overdue</th></tr></thead><tbody>{(data?.staff_workload||[]).map(x=><tr key={x.user_id}><td>{x.name}</td><td>{x.role}</td><td>{x.assigned}</td><td>{x.completed}</td><td>{x.overdue}</td></tr>)}</tbody></table></div></section>
 <p className="admin-footnote">Reporting window: {data?.period.from_date||'All time'} — {data?.period.to_date||'Today'}. Historical records without a valid date are excluded from date-filtered metrics.</p>
 </section></main>;
}
