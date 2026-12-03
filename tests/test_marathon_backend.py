from io import BytesIO
from pathlib import Path
from unittest.mock import patch
import importlib.util,json,os,unittest,uuid
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('marathon_backend',ROOT/'backend/app.py');app=importlib.util.module_from_spec(spec);spec.loader.exec_module(app)

class ApplicationTests(unittest.TestCase):
 def setUp(self):
  app.RECENT.clear();app.RATES.clear()
  self.answers={f['id']:(f['options'][0] if f['type']=='select' else 'Тестовый ответ') for f in app.FIELDS}
  self.answers.update(name='Тестовый кандидат',age='35',weight='80.5',height='175',email='candidate@example.test',contact='',website='')
  self.payload={'version':app.SCHEMA['version'],'consent':True,'answers':self.answers}
  self.env={'FORMS_ENABLED':'true','SMTP_HOST':'smtp.example.test','SMTP_USER':'test','SMTP_PASSWORD':'test','MAIL_FROM':'sender@example.test','ALYONA_EMAIL':'alyona@example.test','PDF_FONT':'/System/Library/Fonts/Supplemental/Arial.ttf'}
 def request(self,payload=None,key=None,origin='https://lecmedea.github.io'):
  raw=json.dumps(self.payload if payload is None else payload).encode();result={}
  env={'REQUEST_METHOD':'POST','PATH_INFO':'/api/marathon','HTTP_ORIGIN':origin,'CONTENT_LENGTH':str(len(raw)),'wsgi.input':BytesIO(raw),'HTTP_IDEMPOTENCY_KEY':key or str(uuid.uuid4()),'REMOTE_ADDR':'test'}
  def start(status,headers):result.update(status=status,headers=dict(headers))
  result['body']=json.loads(b''.join(app.application(env,start)));return result
 def test_pdf_has_readable_cyrillic_and_every_answer(self):
  from pypdf import PdfReader
  with patch.dict(os.environ,self.env,clear=True):pdf=app.make_pdf(app.validate(self.payload),'test-application')
  text='\n'.join(p.extract_text() for p in PdfReader(BytesIO(pdf)).pages)
  self.assertIn('Тестовый кандидат',text);self.assertIn('80.5',text);self.assertIn('карнивор',text.lower());self.assertIn('Анкета марафона',text)
 def test_mail_is_pdf_attachment_and_idempotent(self):
  sent=[]
  class SMTP:
   def __init__(self,*a,**kw):pass
   def __enter__(self):return self
   def __exit__(self,*a):pass
   def login(self,*a):pass
   def send_message(self,m):sent.append(m)
  key=str(uuid.uuid4())
  with patch.dict(os.environ,self.env,clear=True),patch.object(app.smtplib,'SMTP_SSL',SMTP):
   first=self.request(key=key);second=self.request(key=key)
  self.assertEqual(first['status'],'200 OK');self.assertEqual(first['body'],second['body']);self.assertEqual(len(sent),1)
  attachment=list(sent[0].iter_attachments())[0];self.assertEqual(attachment.get_content_type(),'application/pdf');self.assertTrue(attachment.get_payload(decode=True).startswith(b'%PDF'))
  self.assertEqual(sent[0]['To'],'alyona@example.test')
 def test_refuses_without_consent_and_invalid_numbers(self):
  with patch.dict(os.environ,self.env,clear=True),patch.object(app,'deliver') as send:
   self.payload['consent']=False;self.assertEqual(self.request()['status'],'400 Bad Request');self.payload['consent']=True
   self.answers['weight']='nan';self.assertEqual(self.request()['status'],'400 Bad Request');self.assertFalse(send.called)
 def test_unconfigured_delivery_and_foreign_origin_are_blocked(self):
  with patch.dict(os.environ,{},clear=True):self.assertEqual(self.request()['status'],'503 Service Unavailable')
  with patch.dict(os.environ,self.env,clear=True):self.assertEqual(self.request(origin='https://example.test')['status'],'403 Forbidden')
 def test_mail_failure_never_reports_success(self):
  with patch.dict(os.environ,self.env,clear=True),patch.object(app,'deliver',side_effect=RuntimeError('test failure')):
   result=self.request();self.assertEqual(result['status'],'503 Service Unavailable');self.assertNotIn('accepted',result['body'])
 def test_malformed_payload_rejected(self):
  with patch.dict(os.environ,self.env,clear=True):self.assertEqual(self.request(payload=[])['status'],'400 Bad Request')
if __name__=='__main__':unittest.main()
