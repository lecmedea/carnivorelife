"""Minimal WSGI PDF-and-email application handler. No answer database or disk uploads."""
from pathlib import Path
from io import BytesIO
from html import escape
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import parseaddr
import hashlib,json,math,os,re,smtplib,ssl,time,threading,uuid

ROOT=Path(__file__).resolve().parents[1]
SCHEMA=json.loads((ROOT/'questionnaires/marathon.json').read_text())
FIELDS=[f for section in SCHEMA['sections'] for f in section['fields']]
LOCK=threading.Lock();RECENT={};RATES={}

def enabled():
 return os.getenv('FORMS_ENABLED')=='true' and all(os.getenv(k) for k in ['SMTP_HOST','SMTP_USER','SMTP_PASSWORD','MAIL_FROM','ALYONA_EMAIL'])
def validate(payload):
 if not isinstance(payload,dict):raise ValueError('invalid_payload')
 if payload.get('version')!=SCHEMA['version'] or payload.get('consent') is not True:raise ValueError('consent_or_version')
 source=payload.get('answers');clean={}
 if not isinstance(source,dict) or source.get('website'):raise ValueError('invalid_form')
 for field in FIELDS:
  value=source.get(field['id'],'')
  if not isinstance(value,(str,int,float)) or isinstance(value,bool):raise ValueError(field['id'])
  value=str(value).strip()
  if not value:
   if field.get('required'):raise ValueError(field['id'])
   clean[field['id']]='';continue
  if len(value)>field.get('maxLength',2000) or '\x00' in value:raise ValueError(field['id'])
  if field['type']=='number':
   number=float(value.replace(',','.'))
   if not math.isfinite(number) or not field['min']<=number<=field['max']:raise ValueError(field['id'])
   if field.get('step')==1 and number!=int(number):raise ValueError(field['id'])
  if field['type']=='email' and (not re.fullmatch(r'[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+',value) or '\r' in value or '\n' in value):raise ValueError(field['id'])
  if field['type']=='select' and value not in field['options']:raise ValueError(field['id'])
  clean[field['id']]=value
 return clean

def make_pdf(answers,application_id):
 from reportlab.lib import colors
 from reportlab.lib.styles import ParagraphStyle
 from reportlab.lib.pagesizes import A4
 from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,KeepTogether
 from reportlab.pdfbase import pdfmetrics
 from reportlab.pdfbase.ttfonts import TTFont
 font_path=os.getenv('PDF_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
 if 'ApplicationSans' not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont('ApplicationSans',font_path))
 styles={
  'title':ParagraphStyle('title',fontName='ApplicationSans',fontSize=20,leading=25,textColor=colors.HexColor('#781326'),spaceAfter=20),
  'section':ParagraphStyle('section',fontName='ApplicationSans',fontSize=14,leading=20,spaceBefore=14,spaceAfter=10),
  'question':ParagraphStyle('question',fontName='ApplicationSans',fontSize=10,leading=14,textColor=colors.HexColor('#666666'),spaceAfter=4),
  'answer':ParagraphStyle('answer',fontName='ApplicationSans',fontSize=11,leading=16,spaceAfter=12)}
 out=BytesIO();story=[Paragraph('Анкета марафона · Дневник Хищницы',styles['title']),Paragraph('Заявка '+escape(application_id),styles['question'])]
 for section in SCHEMA['sections']:
  story.append(Paragraph(escape(section['title']),styles['section']))
  for f in section['fields']:
   value=escape(answers.get(f['id'],'') or '—').replace('\n','<br/>')
   story.append(KeepTogether([Paragraph(escape(f['label']),styles['question']),Paragraph(value,styles['answer'])]))
 story.extend([Spacer(1,10),Paragraph('Согласие на обработку данных: дано при отправке анкеты.',styles['question']),Paragraph('Дата отправки (UTC): '+datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M'),styles['question'])])
 SimpleDocTemplate(out,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42,title='Анкета марафона',author='Дневник Хищницы').build(story)
 return out.getvalue()

def deliver(answers,application_id):
 recipient=os.environ['ALYONA_EMAIL'];sender=os.environ['MAIL_FROM']
 for address in [recipient,sender]:
  if parseaddr(address)[1]!=address or '\r' in address or '\n' in address:raise ValueError('invalid_mail_configuration')
 message=EmailMessage();message['Subject']='Новая анкета марафона · '+application_id;message['From']=sender;message['To']=recipient;message['Reply-To']=answers['email']
 message.set_content('Получена новая заявка на марафон. Анкета во вложенном PDF. Номер заявки: '+application_id)
 message.add_attachment(make_pdf(answers,application_id),maintype='application',subtype='pdf',filename='marathon-'+application_id+'.pdf')
 context=ssl.create_default_context();port=int(os.getenv('SMTP_PORT','465'))
 if port==465:
  with smtplib.SMTP_SSL(os.environ['SMTP_HOST'],port,timeout=25,context=context) as smtp:
   smtp.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD']);smtp.send_message(message)
 else:
  with smtplib.SMTP(os.environ['SMTP_HOST'],port,timeout=25) as smtp:
   smtp.ehlo();smtp.starttls(context=context);smtp.ehlo();smtp.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD']);smtp.send_message(message)

def application(environ,start_response):
 origin=environ.get('HTTP_ORIGIN','');allowed=os.getenv('ALLOW_ORIGIN','https://lecmedea.github.io')
 headers=[('Content-Type','application/json; charset=utf-8'),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff')]
 if origin==allowed:headers.extend([('Access-Control-Allow-Origin',allowed),('Vary','Origin')])
 def response(code,data):
  start_response(code,headers);return [json.dumps(data,ensure_ascii=False).encode()]
 method=environ.get('REQUEST_METHOD','GET');path=environ.get('PATH_INFO','')
 if method=='GET' and path in ['/api/marathon/status','/status']:return response('200 OK',{'enabled':enabled(),'version':SCHEMA['version']})
 if method=='OPTIONS':
  if origin!=allowed:return response('403 Forbidden',{'error':'origin'})
  headers.extend([('Access-Control-Allow-Methods','POST, OPTIONS'),('Access-Control-Allow-Headers','Content-Type, Idempotency-Key')]);return response('204 No Content',{})
 if method!='POST' or path not in ['/api/marathon','/']:return response('404 Not Found',{'error':'not_found'})
 if origin!=allowed:return response('403 Forbidden',{'error':'origin'})
 if not enabled():return response('503 Service Unavailable',{'error':'applications_closed'})
 try:
  size=int(environ.get('CONTENT_LENGTH','0'))
  if not 0<size<=65536:return response('413 Payload Too Large',{'error':'size'})
  raw=environ['wsgi.input'].read(size);answers=validate(json.loads(raw))
 except (ValueError,TypeError,UnicodeDecodeError):return response('400 Bad Request',{'error':'invalid_answers'})
 key=environ.get('HTTP_IDEMPOTENCY_KEY','')
 if not re.fullmatch(r'[a-fA-F0-9-]{36}',key):return response('400 Bad Request',{'error':'submission_id'})
 digest=hashlib.sha256(raw).hexdigest();now=time.monotonic();ip=environ.get('REMOTE_ADDR','unknown')
 with LOCK:
  for k in list(RECENT):
   if now-RECENT[k]['at']>3600:del RECENT[k]
  old=RECENT.get(key)
  if old:
   if old['digest']!=digest:return response('409 Conflict',{'error':'changed_submission'})
   return response('200 OK',{'accepted':True,'id':old['id']}) if old['done'] else response('409 Conflict',{'error':'in_progress'})
  hits=[t for t in RATES.get(ip,[]) if now-t<3600]
  if len(hits)>=5:return response('429 Too Many Requests',{'error':'rate_limit'})
  RATES[ip]=hits+[now];application_id=uuid.uuid4().hex[:12];RECENT[key]={'at':now,'digest':digest,'id':application_id,'done':False}
 try:deliver(answers,application_id)
 except Exception:
  with LOCK:RECENT.pop(key,None)
  return response('503 Service Unavailable',{'error':'delivery_unavailable'})
 with LOCK:RECENT[key]['done']=True
 return response('200 OK',{'accepted':True,'id':application_id})

if __name__=='__main__':
 from wsgiref.simple_server import make_server
 with make_server('127.0.0.1',int(os.getenv('PORT','8081')),application) as server:server.serve_forever()
