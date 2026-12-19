"""Render supplied collages as separate photo windows with uniform gutters."""
from html import escape

def transformations():
 counter=0
 def photo(source,box,label,cls=''):
  nonlocal counter
  counter+=1
  x,y,w,h=box
  return f'<figure class="transformation-photo {cls}"><svg viewBox="{x} {y} {w} {h}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="{escape(label,quote=True)}"><defs><clipPath id="archive-crop-{counter}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><image data-src="assets/transformations/story-{source}.webp" clip-path="url(#archive-crop-{counter})" x="0" y="0" width="1280" height="1280"/></svg><figcaption>{label}</figcaption></figure>'

 groups=[
  (1,[(8,8,628,1256),(644,8,628,1264)],[]),
  (2,[(431,12,417,1242),(9,10,413,1260)],[((874,10,369,411),"Портрет Алёны с розой"),((859,435,407,410),"Алёна на берегу моря"),((858,889,411,380),"Алёна с букетом тюльпанов")]),
  (3,[(645,12,624,598),(9,10,627,1260)],[((646,647,624,609),"Алёна на фоне цветущего куста")]),
  (4,[(431,11,417,1259),(10,10,412,1259)],[((859,10,409,411),"Алёна за столом"),((922,451,246,396),"Алёна в чёрном платье рядом с ёлкой"),((859,862,389,406),"Алёна в розовом костюме")])
 ]
 blocks=[];archive=[]
 for source,main,extras in groups:
  before=photo(source,main[0],'Тогда','then')
  after=photo(source,main[1],'Сейчас','now')
  archive.extend(photo(source,box,label,'archive') for box,label in extras)
  blocks.append(f'<article class="transformation-pair"><div class="transformation-pair-title"><span>Личный архив / 0{source}</span><b>Тогда → Сейчас</b></div><div class="transformation-duo">{before}{after}</div></article>')
 return '<section id="before-after" class="transformation-section" aria-labelledby="transformation-title"><div class="transformation-intro"><div><span class="eyebrow">ДО И ПОСЛЕ · МОЯ ИСТОРИЯ В КАДРАХ</span><h2 id="transformation-title">Хватит ждать.<br><em>Пора брать своё.</em></h2></div><div><p class="transformation-lead">Однажды я перестала прятать свой характер.<br>И вышла на охоту за собственной жизнью.</p><p>Здесь я — тогда и сейчас. На отдыхе, дома, без парадных декораций. За этими кадрами мои решения, привычки и время. Хищница во мне проснулась, когда я решила: хватит откладывать себя на потом.</p><a class="text-link" href="individual.html">Готовы сделать свой первый шаг? →</a></div></div><div class="transformation-mosaic">'+''.join(blocks)+'</div><div class="transformation-archive" aria-label="Ещё кадры личной истории">'+''.join(archive)+'</div><p class="transformation-note">Личные фотографии Алёны в разные периоды жизни. Результат индивидуален; фотографии не являются обещанием такого же результата. Снимки сделаны в разных условиях, позах и освещении.</p></section>'
