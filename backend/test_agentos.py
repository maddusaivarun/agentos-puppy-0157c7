import unittest,tempfile,os,io,time
from unittest.mock import patch,MagicMock
from fastapi.testclient import TestClient
from openpyxl import Workbook
from reportlab.pdfgen import canvas
os.environ['AGENTOS_TEST']='1'
tmp=tempfile.TemporaryDirectory()
os.environ['AGENTOS_HOME']=tmp.name
for k in ['SUPABASE_URL','SUPABASE_OWNER_ID','SUPABASE_PUBLISHABLE_KEY','OPENAI_API_KEY']:os.environ.pop(k,None)
import server,engine
raw=engine.HEADER+'\n2026-01,80000,71000,6000,150,12\n2026-02,92000,76000,7000,180,16\n2026-03,108000,81000,8000,200,24'
job=dict(goal='Improve student conversion',ledger=raw,checks=[False]*4)
class Test(unittest.TestCase):
 def setUp(self):
    self.c=TestClient(server.app,headers={'Authorization':'Bearer '+server.TOKEN})
 @patch.dict(os.environ,RETRIEVER_SERVICE_URL='https://example.org')
 @patch('shutil.which',return_value='/opt/retriever')
 @patch('subprocess.run')
 def test_evidence(self,proc,which):
    proc.return_value.stdout='Source 1: test excerpt'
    assert self.c.post('/evidence',json={'question':'annual revenue'}).json()['notes']=='Source 1: test excerpt'
    assert proc.call_args.args[0][1:4]==['query','service','annual revenue']
    assert self.c.post('/evidence',json={'question':'--help'}).status_code==400
 def test_access(self):
    self.assertEqual(TestClient(server.app).get('/jobs').status_code,401)
    self.assertEqual(self.c.get('/').status_code,200)
 def test_data(self):
    for x in [raw.replace('-02','-04'),raw.replace(',150,',',1,'),raw.replace('71000','1')]:
        self.assertEqual(self.c.post('/jobs',json=dict(job,ledger=x)).status_code,400)
    out=engine.analyze(server.Job(**job).model_dump(),[],lambda _:None)
    self.assertEqual(out['facts']['Result'],'₹52,000.00')
    self.assertEqual(out['facts']['Conversion'],'9.81%')
    self.assertEqual(len(out['reports']),7)
 def test_routing(self):
    for goal,role in [('Outreach','Compliance'),('Forecast','Finance'),('Improve conversion','Marketing')]:
        out=engine.analyze(server.Job(**dict(job,goal=goal)).model_dump(),[],lambda _:None)
        self.assertIn(role+' leads',out['reports']['CEO'])
 def test_zero(self):
    zero=engine.HEADER+'\n2026-01,0,0,0,0,0\n2026-02,0,0,0,0,0'
    out=engine.analyze(server.Job(**dict(job,ledger=zero)).model_dump(),[],lambda _:None)
    self.assertIn('N/A',out['facts']['Margin'])
 def test_files(self):
    b=Workbook();stream=io.BytesIO()
    for line in raw.splitlines(): b.active.append(line.split(','))
    b.save(stream)
    for name,data in [('x.xlsx',stream.getvalue()),('x.csv',raw.encode())]:
        self.assertIn('108000',self.c.post('/import',files={'file':(name,data)}).json()['ledger'])
    f=io.BytesIO();p=canvas.Canvas(f);p.drawString(15,200,'Student research');p.save()
    self.assertIn('Student',self.c.post('/import',files={'file':('x.pdf',f.getvalue())}).json()['notes'])
 def test_cancel(self):
    rid=self.c.post('/jobs',json=dict(job,due=time.time()+120)).json()
    self.c.delete('/jobs/'+rid)
    self.assertEqual(server.run(rid)['stage'],'Cancelled')
 @patch.dict(os.environ,OPENAI_API_KEY='mock')
 @patch('engine.httpx.post')
 def test_model(self,post):
    post.return_value.json.return_value={'status':'completed','output':[{'content':[{'type':'output_text','text':'Example','annotations':[{'type':'url_citation','url':'https://example.org'}]}]}]}
    x=engine.analyze(server.Job(**job,ai=True,topic='Public only',notes='PRIVATE').model_dump(),[],lambda _:None)
    self.assertEqual(len(x['reviews']),7)
    self.assertEqual(post.call_args_list[0].kwargs['json']['input'],'"Public only"')
    self.assertEqual(len(x['links']),1)
 @patch.dict(os.environ,TEAM_EMAIL='team@example.org',SMTP_USER='me@example.org',SMTP_PASSWORD='test',SMTP_HOST='test')
 @patch('server.smtplib.SMTP_SSL')
 def test_worker(self,smtp):
    with self.c:
        for checked in (False,True):
            rid=self.c.post('/jobs',json=dict(job,checks=[checked]*4)).json()
            for _ in range(50):
                if server.run(rid)['stage']=='Done':break
                time.sleep(.05)
            self.assertEqual(server.run(rid)['stage'],'Done')
            path='/send/'+rid
            self.assertEqual(self.c.post(path,json={'approve':False,'recipient':'team@example.org'}).status_code,403)
            approve={'approve':True,'recipient':'team@example.org'}
            self.assertEqual(self.c.post(path,json=approve).status_code,200 if checked else 403)
        self.assertEqual(self.c.post(path,json=approve).status_code,409)
        smtp.return_value.__enter__.return_value.send_message.assert_called_once()
    self.assertIn('Previous run',self.c.get('/jobs/'+rid).json()['reports']['CEO'])
if __name__=='__main__':unittest.main()
