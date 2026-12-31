'use client';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, Plus, Save, Trash2, RefreshCw, FileText } from 'lucide-react';

const API=process.env.NEXT_PUBLIC_API_BASE_URL||'http://localhost:8000';
type Kind='service'|'portfolio'|'blog';
type Item={id:number;kind:Kind;title:string;slug:string;summary:string;body:string;status:'draft'|'published';featured:boolean;updated_at?:string};
const blank:Omit<Item,'id'>={kind:'service',title:'',slug:'',summary:'',body:'',status:'draft',featured:false};
export default function ContentAdmin(){
 const [token,setToken]=useState(''),[items,setItems]=useState<Item[]>([]),[kind,setKind]=useState<Kind|'all'>('all');
 const [form,setForm]=useState<Omit<Item,'id'>&{id?:number}>(blank),[editing,setEditing]=useState(false);
 const [message,setMessage]=useState(''),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 useEffect(()=>{const t=sessionStorage.getItem('webnexa_admin_token');if(t)setToken(t)},[]);
 async function load(t=token){
  if(!t)return;setBusy(true);setError('');
  try{const r=await fetch(`${API}/api/v1/admin/content${kind==='all'?'':`?kind=${kind}`}`,{headers:{Authorization:`Bearer ${t}`}});
   if(!r.ok)throw new Error('Session expired or API unavailable');setItems(await r.json());
  }catch(e){setError(e instanceof Error?e.message:'Unable to load content')}finally{setBusy(false)}
 }
 useEffect(()=>{if(token)load(token)},[token,kind]);
 function startNew(){setForm({...blank,kind:kind==='all'?'service':kind});setEditing(false);setMessage('')}
 function edit(item:Item){setForm({...item});setEditing(true);setMessage('')}
 async function save(e:React.FormEvent){
  e.preventDefault();setBusy(true);setError('');setMessage('');
  try{
   const url=form.id?`${API}/api/v1/admin/content/${form.id}`:`${API}/api/v1/admin/content`;
   const r=await fetch(url,{method:form.id?'PATCH':'POST',headers:{'Content-Type':'application/json',Authorization:`Bearer ${token}`},body:JSON.stringify({kind:form.kind,title:form.title,slug:form.slug,summary:form.summary,body:form.body,status:form.status,featured:form.featured})});
   const data=await r.json();if(!r.ok)throw new Error(data.detail||'Save failed');
   setMessage(form.status==='published'?'Content published.':'Draft saved.');setForm({...blank});setEditing(false);await load();
  }catch(e){setError(e instanceof Error?e.message:'Unable to save')}finally{setBusy(false)}
 }
 async function remove(item:Item){
  if(!window.confirm(`Delete “${item.title}”? This cannot be undone.`))return;
  setBusy(true);setError('');
  try{const r=await fetch(`${API}/api/v1/admin/content/${item.id}`,{method:'DELETE',headers:{Authorization:`Bearer ${token}`}});
   if(!r.ok)throw new Error('Delete failed');setMessage('Content deleted.');await load();
  }catch(e){setError(e instanceof Error?e.message:'Unable to delete')}finally{setBusy(false)}
 }
 if(!token)return <main className="admin-shell"><section className="admin-login"><div className="admin-logo"><FileText/> WEBNEXA / CMS</div><h1>Admin session required</h1><p>Sign in at the main admin console first. Then open this CMS in the same browser session.</p><Link href="/admin">← Open admin login</Link></section></main>;
 return <main className="admin-shell"><header className="admin-top"><b>W. WEBNEXA</b><span>CONTENT MANAGEMENT</span><Link href="/admin">← Dashboard</Link></header><section className="admin-content">
 <div className="admin-heading"><div><small>WEBSITE CONTENT</small><h1>Content studio</h1><p>Create and manage services, portfolio projects and blog posts.</p></div><button className="admin-refresh" onClick={()=>load()} disabled={busy}><RefreshCw size={16}/> Refresh</button></div>
 {message&&<p className="admin-success">{message}</p>}{error&&<p className="admin-error">{error}</p>}
 <div className="cms-layout"><section className="cms-list"><div className="cms-list-head"><h2>Content library</h2><button className="admin-refresh" onClick={startNew}><Plus size={16}/> New</button></div><div className="cms-filters">{(['all','service','portfolio','blog'] as const).map(k=><button className={kind===k?'active':''} key={k} onClick={()=>setKind(k)}>{k==='all'?'All':k[0].toUpperCase()+k.slice(1)}</button>)}</div>
 {items.map(item=><article className={`cms-item ${form.id===item.id?'selected':''}`} key={item.id}><button className="cms-item-main" onClick={()=>edit(item)}><b>{item.title}</b><span>{item.kind} · {item.status}</span><small>/{item.slug}</small></button><button className="cms-delete" title="Delete" onClick={()=>remove(item)}><Trash2 size={16}/></button></article>)}
 {!items.length&&<p className="admin-empty">No content items in this view.</p>}</section>
 <form className="cms-editor" onSubmit={save}><div className="cms-editor-head"><h2>{form.id?'Edit content':'Create content'}</h2><span>{form.status.toUpperCase()}</span></div>
 <label>Content type<select value={form.kind} onChange={e=>setForm({...form,kind:e.target.value as Kind})}><option value="service">Service</option><option value="portfolio">Portfolio</option><option value="blog">Blog</option></select></label>
 <label>Title<input required minLength={2} maxLength={180} value={form.title} onChange={e=>setForm({...form,title:e.target.value})} placeholder="Enterprise web development"/></label>
 <label>URL slug<input required pattern="[a-z0-9]+(?:-[a-z0-9]+)*" value={form.slug} onChange={e=>setForm({...form,slug:e.target.value})} placeholder="enterprise-web-development"/></label>
 <label>Short description<textarea rows={3} maxLength={2000} value={form.summary} onChange={e=>setForm({...form,summary:e.target.value})}/></label>
 <label>Full content<textarea rows={7} maxLength={20000} value={form.body} onChange={e=>setForm({...form,body:e.target.value})}/></label>
 <label>Publication status<select value={form.status} onChange={e=>setForm({...form,status:e.target.value as 'draft'|'published'})}><option value="draft">Draft</option><option value="published">Published</option></select></label>
 <label className="cms-featured"><input type="checkbox" checked={form.featured} onChange={e=>setForm({...form,featured:e.target.checked})}/> Feature this item</label>
 <div className="cms-actions"><button className="admin-refresh" type="button" onClick={startNew}>Clear</button><button className="admin-refresh" type="submit" disabled={busy}><Save size={16}/>{busy?'Saving…':'Save content'}</button></div>
 </form></div>
 <p className="admin-footnote">Published entries are available through the public content API. Drafts remain private to authenticated administrators.</p>
 </section></main>;
}
