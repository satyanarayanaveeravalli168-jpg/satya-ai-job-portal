'use client';
import {useEffect,useMemo,useState} from 'react';
const API=process.env.NEXT_PUBLIC_API_URL||'http://localhost:8000';
type Job={id:number;title:string;company:string;location:string;source:string;skills:string;url:string;match_score:number};
export default function Home(){
 const [jobs,setJobs]=useState<Job[]>([]);
 const [stats,setStats]=useState({jobs_found:0,applications:0,interviews:0,pending:0});
 const [q,setQ]=useState('');
 const [error,setError]=useState('');
 useEffect(()=>{(async()=>{try{const [a,b]=await Promise.all([fetch(API+'/stats'),fetch(API+'/jobs')]);if(!a.ok||!b.ok)throw new Error('API unavailable');setStats(await a.json());setJobs(await b.json());}catch{setError('Job data is temporarily unavailable. Please refresh later.');}})();},[]);
 const shown=useMemo(()=>jobs.filter(j=>(j.title+' '+j.company+' '+j.skills+' '+j.location).toLowerCase().includes(q.toLowerCase())),[jobs,q]);
 return <main className="wrap">
  <header className="top"><div><div className="brand">✦ SATYA AI JOB PORTAL</div><div className="muted">Your Career. Powered by AI.</div></div><span className="pill">PUBLIC PREVIEW</span></header>
  <div className="notice">Jobs are loaded from configured public employer career pages and verified job links. Select “Apply on Company Website” to open the employer’s own application page. Check the role details and eligibility before submitting. Applications are completed on the employer website.</div>
  {error&&<p className="muted">{error}</p>}
  <section className="grid section">{[['Jobs listed',stats.jobs_found],['Applications',stats.applications],['Interview calls',stats.interviews],['Pending',stats.pending]].map(([label,val])=><div className="card" key={String(label)}><div className="muted">{label}</div><div className="stat">{val}</div></div>)}</section>
  <section className="card section"><h2>Official Company Career Pages</h2><p className="muted">Open the employer’s official website, search for Data Analyst / Graduate / Fresher roles, and apply there directly.</p><div className="company-links">
   {[
    ['TCS','https://www.tcs.com/careers/india'],
    ['Infosys','https://www.infosys.com/careers/'],
    ['Wipro','https://careers.wipro.com/'],
    ['Accenture','https://www.accenture.com/in-en/careers/jobsearch'],
    ['Cognizant','https://careers.cognizant.com/global/en'],
    ['HCLTech','https://www.hcltech.com/careers'],
    ['Tech Mahindra','https://careers.techmahindra.com/'],
    ['Capgemini','https://www.capgemini.com/in-en/careers/'],
    ['IBM','https://www.ibm.com/in-en/careers'],
    ['Zoho','https://www.zoho.com/careers/']
   ].map(([name,url])=><a key={name} href={url} target="_blank" rel="noopener noreferrer">{name} Careers ↗</a>)}
  </div></section>
  <section className="card section"><div className="row" style={{justifyContent:'space-between'}}><h2>Job listings</h2><input className="input" placeholder="Search role, company or skill..." value={q} onChange={e=>setQ(e.target.value)}/></div>
   {shown.map(j=><div className="job" key={j.id}><div><b>{j.title}</b><div className="muted">{j.company} · {j.location} · {j.source}</div><small className="muted">Skills: {j.skills}</small></div><div className="row"><span className="score">{j.match_score}% match</span>{j.url&&!j.url.includes('example.com')&&<a className="apply-link" href={j.url} target="_blank" rel="noopener noreferrer">Apply on Company Website ↗</a>}</div></div>)}
   {shown.length===0&&<p className="muted">No matching jobs found.</p>}
  </section>
  <footer className="section muted" style={{fontSize:12}}>SATYA AI JOB PORTAL · Public demo preview · Verify every employer and vacancy before applying.</footer>
 </main>;
}
