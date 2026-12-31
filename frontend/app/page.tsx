'use client';
import {useEffect,useMemo,useState} from 'react';
const API=process.env.NEXT_PUBLIC_API_URL||'http://localhost:8000';
type Job={id:number;title:string;company:string;location:string;source:string;skills:string;url:string;match_score:number};
export default function Home(){
 const [jobs,setJobs]=useState<Job[]>([]);
 const [stats,setStats]=useState({jobs_found:0,applications:0,interviews:0,pending:0});
 const [q,setQ]=useState('');
 const [error,setError]=useState('');
 const [resume,setResume]=useState<File|null>(null);
 const [queue,setQueue]=useState<Job[]>([]);
 const [autoReview,setAutoReview]=useState(false);
 const [notice,setNotice]=useState('');
 const [openedUrls,setOpenedUrls]=useState<string[]>([]);
 const openNextApplication=()=>{const next=queue.find(j=>!openedUrls.includes(j.url));if(!next){setNotice('All queued application pages have been opened. Check each employer page to complete or confirm submission.');return;}const tab=window.open(next.url,'_blank','noopener,noreferrer');if(tab){setOpenedUrls(old=>[...old,next.url]);setNotice('Opened '+next.company+' application page. Complete the employer form and final submit there.');}else{setNotice('Your browser blocked the new tab. Allow pop-ups for this portal and try again.');}};
 useEffect(()=>{(async()=>{try{const [a,b]=await Promise.all([fetch(API+'/stats'),fetch(API+'/jobs')]);if(!a.ok||!b.ok)throw new Error('API unavailable');setStats(await a.json());setJobs(await b.json());}catch{setError('Job data is temporarily unavailable. Please refresh later.');}})();},[]);
 const shown=useMemo(()=>jobs.filter(j=>(j.title+' '+j.company+' '+j.skills+' '+j.location).toLowerCase().includes(q.toLowerCase())),[jobs,q]);
 const addToQueue=(job:Job)=>{setQueue(old=>old.some(x=>x.url===job.url)?old:[...old,job]);setNotice('Job added to your review queue. Please verify the details before applying.');};
 const shortlist=()=>{setAutoReview(true);const matched=jobs.filter(j=>j.match_score>=30);setQueue(old=>[...old,...matched.filter(j=>!old.some(x=>x.url===j.url))]);setNotice(matched.length?'AI matching shortlist prepared. Review each job and apply on the employer website.':'No matching live jobs are available yet.');};
 return <main className="wrap">
  <header className="top"><div><div className="brand">✦ SATYA AI JOB PORTAL</div><div className="muted">Your Career. Powered by AI.</div></div><span className="pill">PUBLIC PREVIEW</span></header>
  <div className="notice">Review mode is enabled. The portal can shortlist jobs and prepare a review queue, but it does not submit applications or bypass employer logins, OTPs or CAPTCHAs. Final applications are completed on the employer website.</div>
  {error&&<p className="muted">{error}</p>}
  <section className="grid section">{[['Jobs listed',stats.jobs_found],['Applications submitted',stats.applications],['Interview calls',stats.interviews],['Pending',stats.pending]].map(([label,val])=><div className="card" key={String(label)}><div className="muted">{label}</div><div className="stat">{val}</div></div>)}</section>
  <section className="card section"><h2>Upload your resume</h2><p className="muted">Choose a PDF, DOC or DOCX resume from your device. For privacy, this preview only keeps the selected file in this browser session; secure cloud upload and resume storage are not enabled yet.</p><div className="row"><input className="input" type="file" accept=".pdf,.doc,.docx" onChange={e=>{setResume(e.target.files?.[0]||null);setNotice(e.target.files?.[0]?'Resume selected on this device. Secure upload is not enabled yet.':'')}}/><span className="muted">{resume?resume.name:'No resume selected'}</span></div></section>
  <section className="card section"><h2>AI job application assistant</h2><p className="muted">Prepare a shortlist using the job match scores, then review each vacancy before opening its official application page.</p><div className="row"><button className="btn" onClick={shortlist}>Auto-match & add to review queue</button><span className="pill">{queue.length} jobs in review queue</span></div>{notice&&<p className="muted">{notice}</p>}{autoReview&&<p className="muted">Shortlist prepared using available job/profile skill match data. No application has been submitted.</p>}</section>
  <section className="card section"><h2>Review queue</h2>{queue.length>0&&<div className="row" style={{marginBottom:12}}><button className="btn" onClick={openNextApplication}>Open next application automatically</button><span className="muted">{openedUrls.length} / {queue.length} opened</span></div>}{queue.length===0?<p className="muted">Your review queue is empty. Add jobs from the listings below.</p>:queue.map(j=><div className="job" key={j.url}><div><b>{j.title}</b><div className="muted">{j.company} · {j.location}</div></div><div className="row"><a className="apply-link" href={j.url} target="_blank" rel="noopener noreferrer">Review & apply ↗</a><button className="btn" onClick={()=>{const tab=window.open(j.url,"_blank","noopener,noreferrer");if(tab){setOpenedUrls(old=>old.includes(j.url)?old:[...old,j.url]);setNotice("Opened employer application page. Complete and submit the form there.");}else setNotice("Pop-up blocked. Allow pop-ups and try again.");}}>Open automatically</button><button className="btn" onClick={()=>{setQueue(old=>old.filter(x=>x.url!==j.url));setOpenedUrls(old=>old.filter(u=>u!==j.url));}}>Remove</button></div></div>)}</section>
  <section className="card section"><h2>Official Company Career Pages</h2><p className="muted">Open the employer’s official website, search for Data Analyst / Graduate / Fresher roles, and apply there directly.</p><div className="company-links">
   {[
    ['TCS','https://www.tcs.com/careers/india'],['Infosys','https://www.infosys.com/careers/'],['Wipro','https://careers.wipro.com/'],['Accenture','https://www.accenture.com/in-en/careers/jobsearch'],['Cognizant','https://careers.cognizant.com/india-en/'],['HCLTech','https://www.hcltech.com/careers'],['Tech Mahindra','https://careers.techmahindra.com/'],['Capgemini','https://www.capgemini.com/in-en/careers/'],['IBM','https://www.ibm.com/in-en/careers'],['Zoho','https://www.zoho.com/careers/']
   ].map(([name,url])=><a key={name} href={url} target="_blank" rel="noopener noreferrer">{name} Careers ↗</a>)}
  </div></section>
  <section className="card section"><div className="row" style={{justifyContent:'space-between'}}><h2>Job listings</h2><input className="input" placeholder="Search role, company or skill..." value={q} onChange={e=>setQ(e.target.value)}/></div>
   {shown.map(j=><div className="job" key={j.id+'-'+j.url}><div><b>{j.title}</b><div className="muted">{j.company} · {j.location} · {j.source}</div><small className="muted">Skills: {j.skills||'Not specified'}</small></div><div className="row"><span className="score">{j.match_score}% match</span><button className="btn" onClick={()=>addToQueue(j)}>Add to review queue</button>{j.url&&!j.url.includes('example.com')&&<a className="apply-link" href={j.url} target="_blank" rel="noopener noreferrer">Apply on Company Website ↗</a>}</div></div>)}
   {shown.length===0&&<p className="muted">No matching live jobs found. Public job feeds may be empty until more employer boards are configured.</p>}
  </section>
  <footer className="section muted" style={{fontSize:12}}>SATYA AI JOB PORTAL · Review mode · Verify every employer and vacancy before applying.</footer>
 </main>;
}
