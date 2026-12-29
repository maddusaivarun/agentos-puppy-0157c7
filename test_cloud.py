from fastapi.testclient import TestClient
from api.tools import app
import io,zipfile
from reportlab.pdfgen.canvas import Canvas
from openpyxl import Workbook
c=TestClient(app)
def send(k,b):return c.post('/api/tools?kind='+k,content=b,headers={'x-agentos':'1'})
assert c.get('/api/tools').json()['documents']
assert send('review',b'{}').status_code==403
assert send('pdf',b'broken').status_code==422
f=io.BytesIO();p=Canvas(f);p.drawString(30,500,'Retention policy');p.save()
assert 'Retention' in send('pdf',f.getvalue()).json()['notes']
f=io.BytesIO();b=Workbook();b.active.append(['month','revenue','cost','ad_spend','leads','customers']);b.save(f)
assert 'revenue' in send('xlsx',f.getvalue()).json()['ledger']
f=io.BytesIO()
with zipfile.ZipFile(f,'w') as z:z.writestr('word/document.xml','<w:p xmlns:w="urn:test"><w:t>Marketing</w:t></w:p>')
assert 'Marketing' in send('docx',f.getvalue()).json()['notes']
print('API tests passed')

import os,httpx
from unittest.mock import patch,AsyncMock
headers={'x-agentos':'1','authorization':'Bearer owner-fixture'}
with patch.dict(os.environ,clear=True,OPENAI_API_KEY='provider-fixture',AGENTOS_TOKEN='owner-fixture',NVIDIA_API_KEY='',NVIDIA_MODEL=''):
    assert c.get('/api/tools').json()['provider']=='OpenAI'
    assert send('ask',b'{}').status_code==403
    with patch('httpx.AsyncClient.get',new_callable=AsyncMock,return_value=httpx.Response(200)):
        assert c.post('/api/tools?kind=connect',headers=headers,json={}).status_code==200
    req=httpx.Request('POST','https://api.openai.com/v1/responses')
    with patch('httpx.AsyncClient.post',new_callable=AsyncMock) as call:
        call.return_value=httpx.Response(200,request=req,json={'status':'completed','output':[{'content':[{'type':'output_text','text':'Hello from test'}]}]})
        ans=c.post('/api/tools?kind=ask',headers=headers,json={'question':'Hello','reports':[]})
        assert ans.json()=={'text':'Hello from test'}
        assert call.call_args.kwargs['json']['store'] is False
        assert call.call_args.kwargs['headers']['Authorization']=='Bearer provider-fixture'
        for code,expected in [(401,'rejected'),(429,'quota'),(404,'not found')]:
            call.return_value=httpx.Response(code,request=req,json={'error':{'code':'insufficient_quota'}})
            ans=c.post('/api/tools?kind=ask',headers=headers,json={'question':'Hi'})
            assert expected in ans.json()['detail']
print('OpenAI mock tests passed')
with patch.dict(os.environ,clear=True,sai='  fixture  ',AGENTOS_TOKEN='owner-fixture'):
    assert c.get('/api/tools').json()['provider']=='OpenAI'
    with patch('httpx.AsyncClient.get',new_callable=AsyncMock,return_value=httpx.Response(200)) as call:
        assert c.post('/api/tools?kind=connect',headers=headers,json={}).status_code==200
        assert call.call_args.kwargs['headers']['Authorization']=='Bearer fixture'
print('Production alias test passed')
with patch.dict(os.environ,clear=True,sai='fixture',CHAT_LIMIT_SECRET='limit-fixture',AGENTOS_TOKEN='owner-fixture'):
    with patch('httpx.AsyncClient.post',new_callable=AsyncMock) as call:
        call.side_effect=[httpx.Response(200,request=req,json=True),httpx.Response(200,request=req,json={'status':'completed','output':[{'content':[{'type':'output_text','text':'guest answer'}]}]}),httpx.Response(200,request=req,json=False)]
        assert send('ask',b'{"question":"hello"}').json()['text']=='guest answer'
        assert send('ask',b'{"question":"hello"}').status_code==429
        assert send('review',b'{}').status_code==403
        assert call.call_count==3
print('Guest tests passed')
with patch.dict(os.environ,clear=True,sai='fixture',CHAT_LIMIT_SECRET='limit-fixture',AGENTOS_TOKEN='owner-fixture'):
    with patch('httpx.AsyncClient.post',new_callable=AsyncMock) as call, patch('api.tools.load_model') as load:
        load.return_value.tokenize.return_value=[1]
        load.return_value.create_chat_completion.return_value={'choices':[{'message':{'content':'Test fallback'}}]}
        call.side_effect=[httpx.Response(200,request=req,json=True),httpx.Response(429,request=req,json={'error':{'code':'insufficient_quota'}}),httpx.Response(200,request=req,json=False)]
        assert send('ask',b'{"question":"Who are you?"}').json()['model']=='Qwen 2.5 0.5B'
        assert send('ask',b'{"question":"Again?"}').status_code==429
        assert load.return_value.create_chat_completion.call_count==1
print('Server fallback test passed')
from api.tools import TEAM
import json
with patch.dict(os.environ,clear=True,CHAT_LIMIT_SECRET='test'):
    with patch('api.tools.reserve',new_callable=AsyncMock) as reserve, patch('api.tools.load_model') as load:
        from api import tools
        tools._model=None
        model=load.return_value
        model.tokenize.return_value=[0]
        model.create_chat_completion.side_effect=[{'choices':[{'message':{'content':'finding '+role}}]} for role in TEAM]
        payload={'goal':'test','reports':{r:'data '+r for r in TEAM}}
        assert send('team',b'{}').status_code==400
        reserve.assert_not_called()
        response=send('team',json.dumps(payload).encode())
        events=[json.loads(line) for line in response.text.splitlines()]
        assert events[-1]['count']==7,events
        assert [e['role'] for e in events if e['state']=='done']==list(TEAM)
        assert 'finding FINANCE' in model.create_chat_completion.call_args.kwargs['messages'][-1]['content']
        reserve.assert_awaited_once()
print('Seven-role stream and CEO handoff passed')
from api.tools import supported_suggestion
assert not supported_suggestion('Margin 45%','Margin 10%')
assert not supported_suggestion('Proceed with outreach','Consent pending')
with patch.dict(os.environ,clear=True,CHAT_LIMIT_SECRET='test'), patch('api.tools.reserve',new_callable=AsyncMock), patch('api.tools.server_answer') as inference:
    from fastapi.responses import JSONResponse
    inference.return_value=JSONResponse({'text':'Compare acquisition cost'})
    for role in TEAM:
        assert send('specialist',json.dumps(dict(role=role,request='next action',report='test')).encode()).status_code==200
    assert send('specialist',b'{"role":"admin","request":"test","report":"test"}').status_code==400
print('Specialist and numeric guards passed')
