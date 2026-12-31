import os, re, uuid
from datetime import datetime, date
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlalchemy import create_engine, String, Integer, DateTime, Date, Text, ForeignKey, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, relationship
from pypdf import PdfReader

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./jobportal.db')
# Use the installed psycopg v3 driver for Neon/PostgreSQL URLs.
if DATABASE_URL.startswith('postgresql://'):
    DATABASE_URL = DATABASE_URL.replace('postgresql://', 'postgresql+psycopg://', 1)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(bind=engine, expire_on_commit=False)
UPLOAD_DIR = Path('/app/uploads')
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DAILY_LIMIT = int(os.getenv('DAILY_APPLICATION_LIMIT', '100'))

class Base(DeclarativeBase): pass
class User(Base):
    __tablename__='users'
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(120), default='Job Seeker')
    email: Mapped[str]=mapped_column(String(255), unique=True)
    target_role: Mapped[str]=mapped_column(String(120), default='Data Analyst')
    location: Mapped[str]=mapped_column(String(120), default='Anywhere in India')
    skills: Mapped[str]=mapped_column(Text, default='Python, SQL, Excel, Power BI')
    resume_file: Mapped[Optional[str]]=mapped_column(String(255), nullable=True)
    resume_text: Mapped[str]=mapped_column(Text, default='')
class Job(Base):
    __tablename__='jobs'
    id: Mapped[int]=mapped_column(primary_key=True)
    title: Mapped[str]=mapped_column(String(180))
    company: Mapped[str]=mapped_column(String(180))
    location: Mapped[str]=mapped_column(String(120), default='India')
    source: Mapped[str]=mapped_column(String(80), default='Company Career Website')
    skills: Mapped[str]=mapped_column(Text, default='')
    url: Mapped[str]=mapped_column(Text, default='')
    description: Mapped[str]=mapped_column(Text, default='')
    created_at: Mapped[datetime]=mapped_column(DateTime, default=datetime.utcnow)
class Application(Base):
    __tablename__='applications'
    id: Mapped[int]=mapped_column(primary_key=True)
    user_id: Mapped[int]=mapped_column(Integer, default=1)
    job_id: Mapped[int]=mapped_column(ForeignKey('jobs.id'))
    status: Mapped[str]=mapped_column(String(40), default='Queued for permitted submission')
    applied_at: Mapped[datetime]=mapped_column(DateTime, default=datetime.utcnow)
    job: Mapped[Job]=relationship()
Base.metadata.create_all(engine)

app=FastAPI(title='AI Job Portal API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

class ProfileIn(BaseModel):
    name: str='Job Seeker'; email: EmailStr='candidate@example.com'; target_role: str='Data Analyst'; location: str='Anywhere in India'; skills: str='Python, SQL, Excel, Power BI'
class JobIn(BaseModel):
    title: str; company: str; location: str='India'; source: str='Company Career Website'; skills: str=''; url: str=''; description: str=''
class ApplyIn(BaseModel):
    job_ids: list[int]

def seed():
    with Session() as s:
        if s.scalar(select(func.count(Job.id))) == 0:
            rows=[
              ('Junior Data Analyst','Sample Analytics Pvt Ltd','Hyderabad','Company Career Website','SQL, Excel, Power BI, Python','https://example.com/jobs/analyst'),
              ('MIS Executive','Sample Services','Bengaluru','Company Career Website','Excel, SQL, Reporting','https://example.com/jobs/mis'),
              ('Business Data Associate','Sample Tech','Remote India','Company Career Website','Python, SQL, Data Cleaning','https://example.com/jobs/data-associate'),
              ('Power BI Analyst - Fresher','Sample BI','Pune','Company Career Website','Power BI, Excel, SQL','https://example.com/jobs/powerbi')]
            for title,company,loc,src,skills,url in rows: s.add(Job(title=title,company=company,location=loc,source=src,skills=skills,url=url))
        if not s.scalar(select(User).where(User.id==1)):
            s.add(User(id=1,name='Job Seeker',email='candidate@example.com'))
        s.commit()
seed()

@app.get('/health')
def health(): return {'status':'ok','daily_application_limit':DAILY_LIMIT}
@app.get('/profile')
def get_profile():
    with Session() as s:
        u=s.get(User,1); return {'id':u.id,'name':u.name,'email':u.email,'target_role':u.target_role,'location':u.location,'skills':u.skills,'resume_file':u.resume_file}
@app.put('/profile')
def update_profile(p:ProfileIn):
    with Session() as s:
        u=s.get(User,1); u.name=p.name; u.email=str(p.email); u.target_role=p.target_role; u.location=p.location; u.skills=p.skills; s.commit(); return {'message':'Profile updated'}
@app.post('/resume')
async def upload_resume(file:UploadFile=File(...)):
    if not file.filename.lower().endswith('.pdf'): raise HTTPException(400,'Please upload a PDF resume.')
    data=await file.read()
    if len(data)>8*1024*1024: raise HTTPException(413,'Resume must be 8 MB or smaller.')
    path=UPLOAD_DIR/f'{uuid.uuid4().hex}.pdf'; path.write_bytes(data)
    try:
        reader=PdfReader(str(path)); content='\n'.join(page.extract_text() or '' for page in reader.pages)
    except Exception:
        path.unlink(missing_ok=True); raise HTTPException(400,'Could not read this PDF.')
    with Session() as s:
        u=s.get(User,1); u.resume_file=file.filename; u.resume_text=content[:100000]; s.commit()
    return {'message':'Resume uploaded and text extracted','filename':file.filename,'characters_extracted':len(content)}
@app.get('/jobs')
def list_jobs(q:Optional[str]=None):
    with Session() as s:
        jobs=s.scalars(select(Job).order_by(Job.created_at.desc())).all()
        if q: jobs=[j for j in jobs if q.lower() in (j.title+' '+j.company+' '+j.skills+' '+j.location).lower()]
        return [{'id':j.id,'title':j.title,'company':j.company,'location':j.location,'source':j.source,'skills':j.skills,'url':j.url,'match_score':score(j.skills)} for j in jobs]
def score(job_skills):
    with Session() as s:
        u=s.get(User,1); mine={x.strip().lower() for x in u.skills.split(',') if x.strip()}; theirs={x.strip().lower() for x in job_skills.split(',') if x.strip()}
        return round(100*len(mine&theirs)/max(1,len(theirs)))
@app.post('/jobs')
def add_job(j:JobIn):
    with Session() as s:
        obj=Job(**j.model_dump()); s.add(obj); s.commit(); s.refresh(obj); return {'id':obj.id,'message':'Job added'}
@app.post('/applications/auto-queue')
def auto_queue():
    with Session() as s:
        jobs=s.scalars(select(Job)).all(); existing=set(s.scalars(select(Application.job_id).where(Application.user_id==1)).all())
        ranked=sorted(((score(j.skills),j) for j in jobs if j.id not in existing),key=lambda x:x[0],reverse=True)
        already=s.scalar(select(func.count(Application.id)).where(Application.user_id==1,func.date(Application.applied_at)==date.today().isoformat())) or 0
        remaining=max(0,DAILY_LIMIT-already); chosen=[j for sc,j in ranked if sc>=40][:remaining]
        for j in chosen: s.add(Application(user_id=1,job_id=j.id,status='Queued — awaiting permitted submission integration'))
        s.commit(); return {'queued':len(chosen),'daily_limit':DAILY_LIMIT,'already_counted_today':already,'note':'Queue created. Actual external submission requires a permitted platform/employer integration; no CAPTCHA or OTP bypass is performed.'}
@app.get('/applications')
def applications():
    with Session() as s:
        rows=s.scalars(select(Application).order_by(Application.applied_at.desc())).all()
        return [{'id':a.id,'job_title':a.job.title,'company':a.job.company,'status':a.status,'applied_at':a.applied_at.isoformat()} for a in rows]
@app.get('/stats')
def stats():
    with Session() as s:
        return {'jobs_found':s.scalar(select(func.count(Job.id))) or 0,'applications':s.scalar(select(func.count(Application.id))) or 0,'interviews':s.scalar(select(func.count(Application.id)).where(Application.status.ilike('%interview%'))) or 0,'pending':s.scalar(select(func.count(Application.id)).where(Application.status.ilike('%queued%'))) or 0}
