import os,sqlite3,secrets,json,time,threading,smtplib,ssl,webbrowser
from contextlib import asynccontextmanager,closing
from pathlib import Path
from email.message import EmailMessage
from uuid import uuid4
import httpx
from fastapi import FastAPI,Request,HTTPException,UploadFile
from fastapi.responses import FileResponse,JSONResponse
from pydantic import BaseModel,Field
from dotenv import load_dotenv
if os.getenv('AGENTOS_TEST')!='1': load_dotenv(Path(__file__).with_name('.env'))
from engine import analyze,extract,parse,model
ROOT=Path(__file__).parent
HOME=Path(os.getenv('AGENTOS_HOME',Path.home()/'.agentos'))
HOME.mkdir(parents=True,exist_ok=True,mode=0o700)
DB=HOME/'runs.sqlite'
TOKEN=os.getenv('AGENTOS_TOKEN') or secrets.token_urlsafe(32)
OWNER=os.getenv('SUPABASE_OWNER_ID')
BASE=os.getenv('SUPABASE_URL','').rstrip('/')
PUB=os.getenv('SUPABASE_PUBLISHABLE_KEY','')
if any((BASE,PUB,OWNER)) and not all((BASE,PUB,OWNER)): raise RuntimeError('Incomplete Supabase configuration')
sessions={}
def sql(query,args=()):
    with closing(sqlite3.connect(DB,timeout=10)) as c:
        c.row_factory=sqlite3.Row
        rows=[dict(r) for r in c.execute(query,args)]
        c.commit()
        return rows
sql("CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, due REAL, stage TEXT, job TEXT, result TEXT, mail TEXT DEFAULT '')")
def run(rid):
    rows=sql("select * from runs where id=?",(rid,))
    if not rows: raise HTTPException(404,'Unknown run')
    return rows[0]
def worker(stop):
    while not stop.wait(.4):
        jobs=sql("UPDATE runs SET stage='Starting' WHERE id=(SELECT id FROM runs WHERE stage='Queued' AND due<=? ORDER BY due LIMIT 1) RETURNING *",(time.time(),))
        if not jobs: continue
        row=jobs[0];rid=row['id']
        def step(stage):
            if not sql("UPDATE runs SET stage=? WHERE id=? AND stage!='Cancelled' RETURNING id",(stage,rid)): raise InterruptedError()
        try:
            history=[json.loads(r['result']) for r in sql("SELECT result FROM runs WHERE stage='Done' ORDER BY due DESC LIMIT 1")]
            out=analyze(json.loads(row['job']),history,step)
            sql("UPDATE runs SET stage='Done',result=?,job=NULL WHERE id=? AND stage!='Cancelled'",(json.dumps(out),rid))
        except InterruptedError: pass
        except Exception: sql("UPDATE runs SET stage='Failed',job=NULL WHERE id=? AND stage!='Cancelled'",(rid,))
@asynccontextmanager
async def lifecycle(app):
    sql("UPDATE runs SET stage='Queued' WHERE stage NOT IN ('Done','Cancelled','Failed')")
    stop=threading.Event()
    threading.Thread(target=worker,args=(stop,),daemon=True).start()
    yield
    stop.set()
app=FastAPI(lifespan=lifecycle,docs_url=None,redoc_url=None,openapi_url=None)
@app.middleware('http')
async def auth(req:Request,nxt):
    if req.url.path not in ('/','/login','/mode'):
        auth_header=req.headers.get('authorization','')
        valid=sessions.get(auth_header,0)>time.time() if OWNER else secrets.compare_digest(auth_header.encode(),('Bearer '+TOKEN).encode())
        if not valid:
            return JSONResponse({'detail':'Unlock this workspace first'},401)
    if int(req.headers.get('content-length',0))>3200000: return JSONResponse({'detail':'File exceeds limit'},413)
    response=await nxt(req)
    response.headers.update({'Cache-Control':'no-store','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer'})
    return response
@app.get('/')
def home(): return FileResponse(ROOT/'index.html')
@app.get('/mode')
def mode(): return {'cloud':bool(OWNER)}
class Login(BaseModel):
    email:str
    password:str
@app.post('/login')
def login(x:Login):
    if not OWNER: raise HTTPException(403,'Cloud disabled')
    r=httpx.post(BASE+'/auth/v1/token?grant_type=password',headers={'apikey':PUB},json=x.model_dump(),timeout=10)
    if not r.is_success or r.json()['user']['id']!=OWNER: raise HTTPException(403,'Owner login required')
    key=secrets.token_urlsafe(32)
    sessions['Bearer '+key]=time.time()+min(3600,r.json().get('expires_in',3600))
    return {'token':key,'jwt':r.json()['access_token']}
@app.post('/backup/{rid}')
def backup(rid:str,req:Request):
    row=run(rid)
    if not OWNER or not row['result']: raise HTTPException(400,'Cloud or result unavailable')
    h={'apikey':PUB,'Authorization':'Bearer '+req.headers.get('x-user-token','')}
    u=httpx.get(BASE+'/auth/v1/user',headers=h)
    if not u.is_success or u.json()['id']!=OWNER: raise HTTPException(401,'Sign in again')
    h['Prefer']='resolution=merge-duplicates'
    r=httpx.post(BASE+'/rest/v1/agentos_reports',headers=h,json={'id':rid,'owner':OWNER,'report':json.loads(row['result'])})
    if not r.is_success: raise HTTPException(502,'Check backup table and permissions')
    return True
class Job(BaseModel):
    goal:str=Field(min_length=1,max_length=400)
    ledger:str=Field(max_length=50000)
    notes:str=Field(default='',max_length=12000)
    topic:str=Field(default='',max_length=250)
    checks:tuple[bool,bool,bool,bool]
    ai:bool=False
    due:float=Field(default=0,ge=0,le=4102444800)
@app.post('/jobs')
def submit(x:Job):
    if not x.goal.strip(): raise HTTPException(400,'Enter a goal')
    if (x.topic.strip() or x.ai) and not os.getenv('OPENAI_API_KEY'): raise HTTPException(400,'Configure OpenAI or clear AI and search')
    try: parse(x.ledger)
    except ValueError as e: raise HTTPException(400,str(e))
    rid=str(uuid4())
    sql("INSERT INTO runs(id,due,stage,job) VALUES(?,?,'Queued',?)",(rid,max(time.time(),x.due),x.model_dump_json()))
    return rid
@app.get('/jobs')
def jobs():
    return dict(rows=sql("SELECT id,due,stage,mail,coalesce(json_extract(result,'$.goal'),json_extract(job,'$.goal'),stage) goal FROM runs ORDER BY due DESC LIMIT 100"),
        ai=bool(os.getenv('OPENAI_API_KEY')),email=os.getenv('TEAM_EMAIL') if all(os.getenv(k) for k in ('SMTP_HOST','SMTP_USER','SMTP_PASSWORD')) else None)
@app.get('/jobs/{rid}')
def get(rid:str):
    row=run(rid)
    return json.loads(row['result']) if row['result'] else None
@app.delete('/jobs/{rid}')
def cancel(rid:str):
    sql("UPDATE runs SET stage='Cancelled',job=NULL WHERE id=? AND stage NOT IN ('Done','Failed')",(rid,))
    return True
@app.post('/import')
def upload(file:UploadFile):
    try:return extract(file.filename.lower(),file.file.read(3000001))
    except Exception:raise HTTPException(400,'Check file format, limits and monthly data. PDFs require selectable text.')
class Question(BaseModel):
    question:str=Field(min_length=1,max_length=500)
@app.post('/ask/{rid}')
def ask(rid:str,x:Question):
    if not os.getenv('OPENAI_API_KEY'): raise HTTPException(400,'AI offline')
    try:return model('Answer only from this saved report. Identify missing evidence.',dict(report=get(rid),question=x.question))[0]
    except Exception:raise HTTPException(502,'Model request failed')
class Approval(BaseModel):
    recipient:str
    approve:bool
@app.post('/send/{rid}')
def send(rid:str,x:Approval):
    out=get(rid)
    if not out or out['blocked'] or not x.approve or not x.recipient or x.recipient!=os.getenv('TEAM_EMAIL'): raise HTTPException(403,'Approval or controls missing')
    if not sql("UPDATE runs SET mail='Sending' WHERE id=? AND mail='' RETURNING id",(rid,)): raise HTTPException(409,'Already attempted. Check mail logs.')
    try:
        msg=EmailMessage()
        msg['From']=os.environ['SMTP_USER'];msg['To']=x.recipient;msg['Subject']='AgentOS • Team decision request'
        msg.set_content(out['reports']['Communication'])
        with smtplib.SMTP_SSL(os.environ['SMTP_HOST'],465,context=ssl.create_default_context(),timeout=15) as client:
            client.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD']);client.send_message(msg)
        sql("UPDATE runs SET mail='Accepted by SMTP' WHERE id=?",(rid,))
    except Exception:
        sql("UPDATE runs SET mail='Delivery unknown' WHERE id=?",(rid,))
        raise HTTPException(502,'Check SMTP logs before attempting another run')
    return True
# Optional private NeMo Retriever service for an existing owner-managed index.
@app.post('/evidence')
def evidence(x:Question):
    import subprocess,shutil
    service=os.getenv('RETRIEVER_SERVICE_URL','')
    cli=shutil.which('retriever')
    if not cli or not service.startswith(('https://','http://127.0.0.1:')):
        raise HTTPException(503,'Private NeMo Retriever is not configured.')
    question=x.question.strip()
    if not question or question.startswith('-'):raise HTTPException(400,'Enter a search question.')
    try:
        result=subprocess.run([cli,'query','service',question,'--service-url',service,'--top-k','5','--format','evidence'],capture_output=True,text=True,timeout=45,check=True)
    except (OSError,subprocess.SubprocessError):
        raise HTTPException(502,'Retriever failed. Check the service, index and CLI version.')
    return {'notes':result.stdout.strip()[:12000]}

if __name__=='__main__':
    import uvicorn
    url='http://127.0.0.1:8765/'
    if not OWNER: print('Workspace token:',TOKEN)
    import socket
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',8765))
        threading.Timer(1,webbrowser.open,args=(url+('' if OWNER else '#'+TOKEN),)).start()
        uvicorn.Server(uvicorn.Config(app)).run(sockets=[sock])

