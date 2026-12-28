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
