'use strict';
(async()=>{
 const form=document.querySelector('#marathon-form');if(!form)return;
 const status=document.querySelector('#marathon-status'),error=document.querySelector('#marathon-error'),send=document.querySelector('#marathon-send');
 let config=null,schema=null,submissionId=crypto.randomUUID();
 try{[config,schema]=await Promise.all([fetch('marathon-config.json').then(r=>{if(!r.ok)throw Error();return r.json()}),fetch('questionnaires/marathon.json').then(r=>{if(!r.ok)throw Error();return r.json()})]);
  const url=config.api_url?new URL(config.api_url):null;
  if(config.accepting_applications&&url?.protocol==='https:'){
   const health=await fetch(url.href.replace(/\/$/,'')+'/status',{mode:'cors'}).then(r=>r.ok?r.json():null);
   if(health?.enabled&&health.version===schema.version){send.disabled=false;status.textContent='Приём открыт. После отправки Алёна получит PDF с вашей анкетой.';}
  }
 }catch{status.textContent='Отправка временно недоступна. Заполненную анкету можно сохранить в PDF.';}
 function answers(){return Object.fromEntries(new FormData(form))}
 function valid(){error.textContent='';if(!form.reportValidity())return false;return !!schema;}
 function printPdf(){
  if(!valid())return;
  document.querySelector('#marathon-printout')?.remove();const article=document.createElement('article');article.id='marathon-printout';
  const h=document.createElement('h1');h.textContent='Анкета марафона · Дневник Хищницы';article.append(h);
  const a=answers();for(const s of schema.sections){const title=document.createElement('h2');title.textContent=s.title;article.append(title);for(const f of s.fields){const q=document.createElement('h3');q.textContent=f.label;const p=document.createElement('p');p.textContent=a[f.id]||'—';article.append(q,p);}}
  const note=document.createElement('p');note.textContent='Согласие на обработку данных: дано. Дата: '+new Date().toLocaleDateString('ru-RU');article.append(note);document.body.append(article);window.print();
 }
 document.querySelector('#marathon-pdf').addEventListener('click',printPdf);window.addEventListener('afterprint',()=>document.querySelector('#marathon-printout')?.remove());
 form.addEventListener('submit',async event=>{event.preventDefault();if(send.disabled||!valid())return;send.disabled=true;
  try{const r=await fetch(config.api_url,{method:'POST',mode:'cors',headers:{'Content-Type':'application/json','Idempotency-Key':submissionId},body:JSON.stringify({version:schema.version,answers:answers(),consent:true})});if(!r.ok)throw Error();const result=await r.json();if(!result.accepted)throw Error();status.textContent='Анкета отправлена Алёне. Номер заявки: '+result.id;form.reset();submissionId=crypto.randomUUID();}
  catch{error.textContent='Не удалось отправить анкету. Ответы сохранены в этой вкладке; попробуйте ещё раз или сохраните PDF.';}
  finally{send.disabled=false;}
 });
 window.addEventListener('pagehide',()=>form.reset());
})();
