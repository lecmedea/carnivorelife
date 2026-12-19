# -*- coding: utf-8 -*-
"""Build the static multi-page site from one catalog and shared page shell."""
from pathlib import Path
from html import escape as e
import json,re
ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT/'site-config.json').read_text())
MAX_CHANNEL=CONFIG['max_url'];MAX=CONFIG['max_message_url'];BASE=CONFIG['base_url']
VK=CONFIG['vk_message_url']
SOCIALS=CONFIG['socials']
PAGES={}
NAV=[('about','Обо мне'),('services','Услуги'),('reviews','Отзывы'),('events','Афиша'),('club','Клуб'),('retreats','Ретриты')]

CHAT_URLS='|'.join(re.escape(e(url,quote=True)) for url in (MAX,VK) if url)
CHAT_LINK=re.compile(r'<a\b[^>]*\shref="(?:'+CHAT_URLS+r')"[^>]*>')

def chat_link_in_new_tab(match):
 anchor=match.group(0)
 rel=re.search(r'\srel="([^"]*)"',anchor)
 relations=dict.fromkeys((rel[1].split() if rel else [])+['noopener','noreferrer'])
 anchor=re.sub(r'\s(?:target|rel)="[^"]*"','',anchor)
 return anchor[:-1]+' target="_blank" rel="'+' '.join(relations)+'">'

def icon(name):
 return f'<svg class="icon" aria-hidden="true" focusable="false"><use href="icons.svg?v=20261111-mobile-top2#{name}"></use></svg>'
def link(href,label,cls='text-link'):
 return f'<a class="{cls}" href="{e(href,quote=True)}">{label} {icon("arrow")}</a>'
def contact_buttons(max_label='Написать в MAX', vk_label='Написать ВКонтакте'):
 buttons=[link(MAX_CHANNEL,'Канал в MAX','button primary')]
 if MAX:
  buttons.append(link(MAX,max_label,'button'))
 buttons.append(link(VK,vk_label))
 return '<div class="contact-buttons">'+''.join(buttons)+'</div>'

def social_links():
 return '<div class="socials">'+''.join(f'<a href="{e(url,quote=True)}">{icon(symbol) if symbol else ""}<span>{e(label)}</span></a>' for label,url,symbol in SOCIALS)+'</div>'

PORTRAITS={'about': {'alt': 'Алёна в тёмном костюме и зелёной блузке с блокнотом', 'size': 'medium'}, 'services': {'alt': 'Алёна в светлой блузке и чёрной юбке с планшетом', 'size': 'large'}, 'events': {'alt': 'Алёна в бронзовом платье и коричневом пальто', 'size': 'large'}, 'club': {'alt': 'Алёна в малиновой кофте со стеклянным контейнером еды', 'size': 'small'}, 'retreats': {'alt': 'Алёна в чёрном брючном костюме', 'size': 'medium'}, 'nutrition': {'alt': 'Алёна в платье в горошек и красном фартуке', 'size': 'large'}}
SERVICE_SCENES={
 'individual': 'Алёна с личным планом сопровождения',
 'marathons': 'Алёна ведёт программу групповой поддержки',
 'menu': 'Алёна составляет меню с мясом и яйцами',
 'consultation': 'Алёна на личной онлайн-консультации',
 'analyses': 'Алёна объясняет обозначения в результатах анализов'
}
SERVICE_SIZES={'individual': (1024, 1536), 'marathons': (1078, 1459), 'menu': (1312, 1199), 'consultation': (1199, 1312), 'analyses': (1312, 1199)}
def sprite(variant='wine',cls=''):
 if variant in SERVICE_SCENES:
  return f'<img class="service-scene" src="assets/services/alena-{variant}.webp" alt="{SERVICE_SCENES[variant]}" width="{SERVICE_SIZES[variant][0]}" height="{SERVICE_SIZES[variant][1]}" fetchpriority="high">'
 if variant=='retreats':
  return '<figure class="retreat-scene"><img src="assets/retreats-campfire.webp" alt="Алёна и участники сидят у костра в лесу" width="1440" height="960" fetchpriority="high"><figcaption>Иллюстрация будущего ретрита</figcaption></figure>'
 if variant=='club':
  portrait=PORTRAITS[variant]
  return f'<img class="page-portrait portrait-{portrait["size"]} portrait-cutout" src="assets/alena-{variant}-cutout.webp" alt="{portrait["alt"]}" width="1024" height="1536" fetchpriority="high">'

 if variant in PORTRAITS:
  portrait=PORTRAITS[variant]
  return f'<img class="page-portrait portrait-{portrait["size"]}" src="assets/alena-{variant}-20261203.jpg" alt="{portrait["alt"]}" width="941" height="1672" fetchpriority="high">'
 return f'<div class="fashion-sprite {variant} {cls}" role="img" aria-label="Постановочный образ Алёны в вечернем платье с чёрной пантерой"></div>'
def hero(kicker,title,text,variant='wine'):
 stage_caption='' if variant=='retreats' else '<span class="stage-caption">ДНЕВНИК ХИЩНИЦЫ · ХАРАКТЕР И ВКУС</span>'
 return f'<section class="editorial-hero{" retreat-hero" if variant=="retreats" else ""}"><div class="editorial-copy"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p class="hero-description">{text}</p>{contact_buttons()}</div><div class="fashion-stage">{sprite(variant)}{stage_caption}</div></section>'
def section(title,body,kicker=''):
 return f'<section class="content-section"><div class="eyebrow">{kicker}</div><h2>{title}</h2>{body}</section>'
def note(text):return f'<p class="editorial-note">{text}</p>'
def cta(title='Давайте знакомиться',text='Расскажите о своём запросе. Вместе выберем следующий шаг.'):
 return f'<section class="page-cta"><div><span class="eyebrow">НА СВОЕЙ СТОРОНЕ</span><h2>{title}</h2><p>{text}</p></div>{contact_buttons()}</section>'
def cards(items):
 return '<div class="editorial-grid">'+''.join(f'<article class="editorial-card">{icon("calendar" if h=="marathons.html" else "diamond" if h in ["club.html","retreats.html"] else "spark")}<span class="eyebrow">{k}</span><h3>{t}</h3><p>{b}</p>{link(h,l,"button primary" if l=="Мой дневник" else "text-link")}</article>' for k,t,b,h,l in items)+'</div>'
def service_card(s,i):
 price=s.get('price_range') or ('Стоимость — '+str(s['price'])+' ₽' if s['price'] else 'Условия — лично')
 return f'<article class="editorial-card service-tile"><img class="service-scene-thumb" src="assets/services/alena-{s["id"]}.webp" alt="{SERVICE_SCENES[s["id"]]}" width="512" height="512" loading="lazy"><span class="eyebrow">0{i} / {s["eyebrow"]}</span><h3>{s["title"]}</h3><p>{s["intro"]}</p><span class="price">{price}</span>{link(s["id"]+".html","Подробнее")}</article>'
NAV_GROUPS=[('index','Главная','home',[]),('about','Обо мне','person',[]),('services','Услуги','diamond',[('individual','Сопровождение'),('marathons','Марафоны'),('menu','Меню питания'),('consultation','Консультация'),('analyses','Анализы'),('questionnaire-marathon','Анкета марафона')]),('reviews','Отзывы','gallery',[]),('events','Афиша','calendar',[]),('club','Клуб','spark',[]),('retreats','Ретриты','diamond',[]),('nutrition','О питании','leaf',[]),('food','Что мы едим','food',[]),('diary','Дневник','book',[]),('articles','Статьи','document',[]),('faq','Вопросы','question',[]),('contacts','Контакты','phone',[('documents','Документы'),('privacy','Приватность'),('consent','Согласие')])]
SUBPAGE_ICONS={'individual':'person','marathons':'calendar','menu':'food','consultation':'question','analyses':'spark','checkout':'shield','privacy':'shield','consent':'shield'}
def header(current=''):
 def item(p,t,symbol):
  if p=='diary':
   return f'<a href="{MAX_CHANNEL}">{icon(symbol)}<span>{t}</span></a>'
  return f'<a href="{p}.html"'+(' aria-current="page"' if p==current else '')+f'>{icon(symbol)}<span>{t}</span></a>'
 groups=[]
 for p,t,symbol,children in NAV_GROUPS:
  sub='<div class="nav-submenu">'+''.join(item(cp,ct,SUBPAGE_ICONS.get(cp,'document')) for cp,ct in children)+'</div>' if children else ''
  toggle=f'<button class="nav-expand" aria-label="Подразделы: {t}" aria-expanded="false">{icon("chevron")}</button>' if children else ''
  groups.append(f'<div class="nav-group">{item(p,t,symbol)}{toggle}{sub}</div>')
 rows=''.join(groups)
 def mobile_group(p,title,symbol,children):
  sublinks=''.join(item(cp,ct,SUBPAGE_ICONS.get(cp,'document')) for cp,ct in children)
  accordion=(f'<details class="mobile-submenu" name="mobile-sections"><summary aria-label="Подразделы: {title}">{icon("chevron")}</summary><div class="mobile-submenu-links">{sublinks}</div></details>' if children else '')
  return f'<div class="mobile-group">{item(p,title,symbol)}{accordion}</div>'
 mobile=''.join(mobile_group(*group) for group in NAV_GROUPS)
 return f'<a class="skip" href="#main">Перейти к содержанию</a><header class="site-header"><a class="brand" href="index.html" aria-label="Дневник Хищницы — на главную"><img src="assets/brand-paw.png" alt="" width="48" height="60"><span>Дневник<br><b>Хищницы</b></span></a><nav class="desktop-nav" aria-label="Основная навигация">{rows}</nav><div class="header-actions"><a class="home-shortcut" href="index.html" aria-label="Главная">{icon("home")}</a><button class="menu-toggle" aria-label="Открыть меню" aria-expanded="false" aria-controls="mobile-menu">Меню {icon("menu")}</button></div></header><nav id="mobile-menu" class="mobile-menu" aria-label="Мобильное меню" hidden>{mobile}</nav>'
def footer():
 return '<footer class="site-footer"><a class="brand" href="index.html"><img src="assets/brand-paw.png" width="48" height="60" alt="След львицы"><span>Дневник<br><b>Хищницы</b></span></a>'+social_links()+'<div class="footer-nav"><a href="documents.html">Документы и условия</a></div><p>Health-коучинг и личный опыт. Не медицинская помощь. Результаты индивидуальны.<br>© 2026 Дневник Хищницы</p><button class="effects" aria-pressed="true">Сочный кровавый режим: вкл.</button></footer>'

def head(slug,title,description):
 return f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#faf9f6"><title>{e(title)} — Дневник Хищницы</title><meta name="description" content="{e(description,quote=True)}"><link rel="canonical" href="{BASE}{slug}.html"><meta property="og:title" content="{e(title,quote=True)}"><meta property="og:description" content="{e(description,quote=True)}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE}{slug}.html"><meta property="og:image" content="{BASE}assets/alena-atlas.webp"><link rel="icon" href="logo.svg"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="luxury.css"><script src="ui.js" defer></script><script src="app.js" defer></script></head>'
def add(slug,title,desc,body,theme='light'):
 PAGES[slug]=(title,desc,body,theme)
REVIEW_QUOTES=json.loads((ROOT/'review-quotes.json').read_text())
REVIEW_CATALOG=json.loads((ROOT/'review-catalog.json').read_text())['items']
FEATURED_REVIEWS=REVIEW_CATALOG[:7]
EXTRA_REVIEWS=REVIEW_CATALOG[7:]
def review_card(item,i=0):
 n=item['image']
 parts=','.join(item.get('continued_in', []))
 w,h=item['width'],item['height']
 return f'<figure class="salon-frame frame-{i+1} finish-{i%4}"><a href="assets/reviews-redacted/review-{n}" style="--image-ratio:{w/h:.8f}" data-review="{n}" data-review-parts="{parts}" aria-label="Увеличить отзыв {i+1}"><span class="frame-mat"><img src="assets/reviews-redacted/review-{n}" alt="Скриншот отзыва {i+1}, личные данные скрыты" width="{w}" height="{h}" loading="{"eager" if i<7 else "lazy"}" decoding="async"></span><span class="frame-zoom">{icon("arrow")}<span>Читать отзыв {i+1}</span></span></a></figure>'
def home_review_markup():
 frames=[]
 for item in REVIEW_CATALOG[:3]:
  w,h=item['width'],item['height']
  frames.append(f'<a class="review-frame" href="reviews.html" style="--image-ratio:{w/h:.8f}"><img src="assets/reviews-redacted/review-{item["image"]}" alt="Скриншот отзыва с закрытыми личными данными" width="{w}" height="{h}" loading="lazy"></a>')
 return '<div class="home-review-preview">'+''.join(frames)+'</div>'

def reviews_markup():
 return '<section class="salon-section palace-room" aria-label="Картинная галерея отзывов"><div class="salon-stage"><div class="pendant pendant-1"><span class="lamp-beam" aria-hidden="true"></span><button class="lamp-button" type="button" aria-label="Покачать светильник 1"><img src="assets/palace-lantern.webp" alt="" width="724" height="2172"><span class="lamp-flame" aria-hidden="true"></span></button></div><div class="pendant pendant-2"><span class="lamp-beam" aria-hidden="true"></span><button class="lamp-button" type="button" aria-label="Покачать светильник 2"><img src="assets/palace-lantern.webp" alt="" width="724" height="2172"><span class="lamp-flame" aria-hidden="true"></span></button></div><div class="salon-wall">'+''.join(review_card(n,i) for i,n in enumerate(FEATURED_REVIEWS))+'</div><div class="salon-host" aria-hidden="true">'+'<img class="salon-portrait" src="assets/alena-reviews-complete.webp" alt="" width="1024" height="1536">'+'</div><div class="room-light" aria-hidden="true"></div></div><p class="salon-signature">Галерея тёплых слов</p><div class="salon-continuation" aria-label="Продолжение галереи">'+''.join(review_card(n,i+len(FEATURED_REVIEWS)) for i,n in enumerate(EXTRA_REVIEWS))+'</div></section><dialog id="review-dialog" class="review-dialog" aria-label="Просмотр отзыва"><div class="review-toolbar"><span id="review-counter" aria-live="polite"></span><button type="button" class="review-size" aria-pressed="false">Увеличить</button><button type="button" class="review-close" aria-label="Закрыть отзыв">'+icon('close')+'</button></div><div class="review-scroll"><img id="review-full" alt="Увеличенный скриншот отзыва" decoding="sync"><p id="review-status" role="status"></p><div id="review-parts"></div></div><div class="review-controls"><button type="button" data-review-step="-1" aria-label="Предыдущий отзыв">'+icon('back')+'<span>Предыдущий</span></button><button type="button" data-review-step="1" aria-label="Следующий отзыв"><span>Следующий</span>'+icon('next')+'</button></div></dialog>'

def updates(kind,title):
 actions=''
 if kind=='marathons':
  actions='<template data-update-actions>'+contact_buttons('Записаться в MAX','Записаться ВКонтакте')+'</template>'
 return f'<section class="content-section editorial-updates" data-updates="{kind}" hidden><h2>{title}</h2><div class="editorial-grid" data-update-items></div>{actions}<script src="editorial-updates.js?v=max-contact" defer></script></section>'

services=CONFIG['services']
add('services','Услуги Алёны','Индивидуальное сопровождение, марафоны, меню и образовательные консультации с Алёной.',hero('ЛИЧНО И В КРУГУ СВОИХ','Ваш путь.<br><em>Моя поддержка.</em>','Выберите формат, в котором вам будет комфортно. Начать можно с простого разговора.','services')+section('Внимание <em>к вам.</em>','<div class="editorial-grid">'+''.join(service_card(s,i) for i,s in enumerate(services,1))+'</div>')+note('Я не врач. Не ставлю диагнозы, не назначаю лечение и не отменяю назначения. Изменения питания при заболеваниях обсуждайте с лечащим врачом.')+cta())
for s in services:
 body=hero(s['eyebrow'],s['title'],s['intro'],s['id'])
 body+=section('Как это <em>устроено.</em>','<ol class="steps">'+''.join(f'<li><span>0{i}</span><p>{text}</p></li>' for i,text in enumerate(s['items'],1))+'</ol>')
 if s['id']=='analyses':body+=section('Вопросы, с которыми<br>можно <em>пойти к врачу.</em>','<p>В прошедших марафонах я бесплатно помогала участникам разобраться в обозначениях показателей и подготовить вопросы специалисту. Это мой рассказ о работе в группе, а не отзыв клиента и не медицинское заключение.</p><p>Образовательная консультация — 500–2 500 ₽. Итоговая стоимость зависит от согласованного объёма.</p>')
 if s['id']=='marathons':
  body=body.replace('</section>', '</section>'+updates('marathons','Ближайшие марафоны'),1)
  body+=section('Как записаться','<p>Анонсы выходят в канале MAX. Чтобы обсудить участие и задать вопросы, напишите Алёне в личный чат.</p>'+contact_buttons('Записаться в MAX','Записаться ВКонтакте'))
 else:
  body+=section('Следующий шаг','<p>Уточним запрос, длительность, объём и стоимость до начала работы.</p>'+contact_buttons())
 body+=note('Сопровождение и образовательные консультации не заменяют медицинскую помощь. При противопоказаниях формат может не подойти; порядок отказа и возврата определяется условиями услуги.')
 add(s['id'],s['title'],s['intro'],body)
add('reviews','Отзывы и результаты','Галерея скриншотов отзывов участников марафонов и сопровождения Алёны.','<section class="salon-intro"><div class="eyebrow">ГАЛЕРЕЯ ЖИВЫХ ИСТОРИЙ</div><h1>Слова, которые<br><em>остаются после Вас</em></h1></section>'+updates('reviews','Новые отзывы')+reviews_markup()+note('Имена, аватары и отдельные личные сведения в скриншотах закрыты. Части одного сообщения собраны в одной карточке. Опыт каждого человека индивидуален.')+cta('Пора написать<br><em>свою историю.</em>')+'<section class="palace-hearth" aria-label="Венецианский камин"><img src="assets/palace-fireplace-cutout.webp" alt="Резной мраморный камин со львом и позолотой" width="1536" height="1024" loading="lazy"><video class="hearth-fire" muted loop playsinline preload="none" poster="assets/real-fire-poster.jpg" aria-label="Настоящий огонь в камине" data-src="assets/real-fire.mp4"></video><button class="fire-toggle" type="button" hidden>Включить огонь</button><span class="hearth-glow" aria-hidden="true"></span></section><p class="fire-credit">Видео огня: <a href="https://commons.wikimedia.org/wiki/File:Kaminfeuer.webm">Larvis</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Кадрировано, без звука.</p><script src="salon.js?v=20261111-mobile-top2" defer></script>', 'gallery')
add('about','Об Алёне','Алёна — автор Дневника Хищницы, предприниматель и health-коуч.',hero('Я НАСТОЯЩАЯ','В своей жизни —<br><em>главная.</em>','Я Алёна Валериевна Лысенко. Предприниматель, мама, эксперт, практик и коуч по низкоуглеводному и кетогенному питанию. Я автор публичного канала «Дневник Хищницы» в MAX.','about')+section('Мой путь и <em>мой подход.</em>','<p>С 2023 года я придерживаюсь палео-карнивора. На собственном опыте познакомилась с разными низкоуглеводными и кетогенными подходами и практиками голодания.</p><p>Моя миссия — помогать людям выстраивать привычки в питании и образе жизни. Я делюсь опытом, который прошла сама, и поддерживаю тех, кто готов меняться.</p><p>Люблю жизнь с характером: настоящую еду, красивые вещи и людей, с которыми можно быть собой.</p>')+section('Где меня читать',social_links())+section('Свобода быть <em>собой.</em>',cards([('ХАРАКТЕР','Красота — тоже часть жизни','Мех, блеск бриллиантов и большие планы. Мне нравится выбирать то, что радует.',MAX_CHANNEL,'Мой дневник'),('ВНИМАНИЕ','Работа с человеком','Помогаю разбираться с повседневным питанием и не оставаться один на один с вопросами.','individual.html','О сопровождении')]))+cta())
add('nutrition','О кето и карниворе','Знакомство с подходом Алёны к питанию и границами health-коучинга.',hero('МОЙ ПОДХОД','Настоящая еда.<br><em>Осознанный выбор.</em>','Здесь — мой опыт и основные ориентиры для знакомства с питанием. Универсального рациона для всех не существует.','nutrition')+section('С чего <em>начать.</em>',cards([('01','Понять свой запрос','Подумайте, что именно вы хотите изменить в повседневных привычках и какой поддержки вам не хватает.','consultation.html','Обсудить запрос'),('02','Увидеть простую еду','В моём карниворе — простые животные продукты и понятные способы приготовления.','food.html','Что мы едим'),('03','Учесть здоровье','При заболеваниях и приёме лекарств изменения питания сначала обсуждают с лечащим врачом.','faq.html','Частые вопросы')]))+cta())
add('food','Что мы едим','Фотоиллюстрации простой еды в карниворе: мясо, яйца и приготовление на огне.',hero('ПРОСТО И СО ВКУСОМ','Еда без<br><em>лишнего шума.</em>','Мясо на огне. Яйца. Понятные продукты. Эта галерея — про вкус и простоту, а не сложные рецепты.','wine')+section('Ничего <em>лишнего.</em>','<div class="food-grid">'+''.join(f'<figure><div class="food-sprite food-{i}" role="img" aria-label="{title}"></div><figcaption>{title}</figcaption></figure>' for i,title in enumerate(['Стейк в керамической тарелке','Яйца и мясо','Рёбра на огне']))+'</div>')+note('Фотоиллюстрации созданы с помощью ИИ. Это примеры подачи, а не фотографии рационов клиентов или индивидуальная рекомендация.')+cta())
event_items=[('ГРУППОВАЯ ПОДДЕРЖКА','Марафоны','Актуальные даты, программа и запись на странице марафонов.','marathons.html','Узнать о группе'),('ВСТРЕЧИ','Клуб Хищниц','Первые встречи планируются в Москве. Город и место каждой встречи появятся в анонсе.','club.html','О клубе'),('ПУТЕШЕСТВИЯ','Ретриты с Хищницей','Лес, озёра, огонь и мясо. Будущие поездки в тёплый сезон, в Московскую и соседние области.','retreats.html','О поездках')]
add('events','Афиша','Предстоящие марафоны, встречи, эфиры и поездки Дневника Хищницы.',hero('ЖИЗНЬ ПРОДОЛЖАЕТСЯ','Есть повод<br><em>встретиться.</em>','Марафоны, живые встречи и будущие путешествия. Здесь появятся подтверждённые даты, программы эфиров и лекций.','events')+updates('marathons','Ближайшие марафоны')+section('Встречи и поездки',cards(event_items[1:]))+cta('Узнать <em>первой.</em>','Напишите, какое событие вам интересно. Алёна расскажет о ближайших планах.'))
add('club','Клуб Хищниц','Будущие реальные встречи с Алёной и сообществом Дневника Хищницы.',hero('СВОИ УЗНАЮТ СВОИХ','Клуб<br><em>Хищниц.</em>','Из переписки — в настоящую жизнь. Круг женщин, которым хочется общения, красивых встреч и поводов выбираться из повседневности.','club')+section('Увидимся <em>вживую.</em>','<div class="prose-columns"><p>Первые встречи планируются в Москве. Сам клуб не привязан к одному городу: географию будем расширять вместе с сообществом.</p><p>Дата, место, программа и стоимость будут указаны в анонсе каждой встречи. Сейчас можно сообщить Алёне о своём интересе.</p></div>')+cta('Хочу <em>в свой круг.</em>','Напишите Алёне, из какого вы города и какой формат встреч вам интересен.'),'club-theme')
add('retreats','Ретриты с Хищницей','Будущие групповые поездки с Алёной: природа, костры и общение.',hero('ПЛАНЫ НА ТЁПЛЫЙ СЕЗОН','Подальше<br><em>от суеты.</em>','Дремучий лес, озеро, огонь и мясо на углях. Несколько дней с людьми, которым хорошо вместе.','retreats')+section('Ретриты <em>с Хищницей.</em>','<div class="prose-columns"><p>Планируем групповые поездки в Московскую и соседние области: природа, уютный отель и время для себя.</p><p>Направления и программы готовятся. Точные даты, состав поездки и стоимость появятся после подтверждения. Сейчас можно оставить интерес, без оплаты места.</p></div>')+cta('Я бы <em>поехала.</em>','Расскажите Алёне, какие направления и продолжительность поездки вам интересны.'),'retreat-theme')
add('articles','Статьи и полезные материалы','Полные публикации Алёны в Дзене и материалы Дневника Хищницы.',hero('ЕСТЬ ЧТО ПОЧИТАТЬ','Мысли<br><em>со вкусом.</em>','Полные статьи собираю в Дзене. Здесь — путь к публикациям, которые можно спокойно прочитать и сохранить.','navy')+section('Длинные тексты —<br><em>в своём ритме.</em>',f'<p>Личный опыт, питание и повседневные привычки. Откройте канал, чтобы выбрать материал по интересующей теме.</p>{link("https://dzen.ru/carnivorelife","Читать в Дзене","button primary")}')+cta())
FAQ_EXPERT='Нет. Я эксперт, практик и коуч по низкоуглеводному и кетогенному питанию, а также консультант по образу жизни. Я делюсь личным опытом и системными знаниями. Диагностика, интерпретация анализов и лечение относятся к компетенции врача.'
FAQ_DURATION='Индивидуальное сопровождение длится от одного месяца. Продолжительность, объём поддержки, частота связи и стоимость согласуются до начала работы.'
questions=[('С чего начать?','Напишите Алёне в MAX и расскажите о своём запросе. Можно выбрать личную консультацию или обсудить сопровождение.'),('Ты врач или диетолог?',FAQ_EXPERT),('Как долго длится сопровождение?',FAQ_DURATION),('Подходит ли карнивор всем?','Нет. При заболеваниях, беременности, приёме лекарств и других обстоятельствах изменения питания необходимо обсудить с лечащим врачом.'),('Есть ли гарантированный результат?','Нет. Истории участников отражают личный опыт. Реакция на питание и результаты индивидуальны.'),('Как узнать стоимость?','Условия каждой услуги уточняются до покупки. Для образовательной консультации по анализам заявлен диапазон 500–2 500 ₽.'),('Как попасть на встречу или ретрит?','Пока собираем интерес. Напишите Алёне; даты, программа и условия участия будут опубликованы в афише после подтверждения.')]
add('faq','Частые вопросы','Ответы о сопровождении, питании и будущих встречах с Алёной.',section('Можно <em>спросить?</em>','<div class="faq-list">'+''.join(f'<details><summary>{q}<span>+</span></summary><p>{a}</p></details>' for q,a in questions)+'</div>','БЕЗ НЕДОСКАЗАННОСТИ')+cta())
email=CONFIG['business_email']
add('contacts','Контакты и запись','Откройте канал Алёны в MAX или напишите ей лично.',hero('Я НА СВЯЗИ','Начнём<br><em>с разговора.</em>','Укажите в сообщении интересующий формат и удобное время для связи.','emerald')+section('Реклама и сотрудничество',f'<p><a class="text-link" href="mailto:{email}">{email}</a></p>')+section('Социальные сети',social_links()))

docs=CONFIG['documents']
docsbody='<ul class="document-list">'+''.join(f'<li>{link(x["url"],e(x["title"]))}</li>' for x in docs)+'</ul>' if docs else '<p>Документы по выбранной услуге можно запросить у Алёны до оплаты: оферту, политику обработки персональных данных, необходимые согласия и условия возврата.</p>'+link(VK,'Получить документы ВКонтакте','button primary')
add('documents','Документы и условия','Оферты, согласия и условия оказания услуг Дневника Хищницы.',section('Документы<br>и <em>условия.</em>',docsbody,'ДО ПРИНЯТИЯ РЕШЕНИЯ')+section('Анкеты перед началом работы','<p>Для участия в марафоне предусмотрена одна анкета: знакомство, опыт питания и ожидания. Медицинские документы через неё не передаются.</p>')+cta())

from marathon_form import markup as marathon_markup
add('questionnaire-marathon','Анкета марафона','Заявка на участие: знакомство, опыт питания карнивор и ожидания от марафона.',marathon_markup(ROOT,MAX))

from content_pages import add_content
add_content(ROOT,PAGES,add,section)
title,desc,body,theme=PAGES['articles']
heading, articles=body.split('</section>',1)
PAGES['articles']=(title,desc,heading+'</section>'+updates('articles','Новые статьи')+articles,theme)
add('editor','Материалы сайта','Редактор анонсов, статей и отзывов.', '<section class="content-section editor-page">'+(ROOT/'tools/editor-template.txt').read_text()+'</section>')
(ROOT/'diary.html').write_text(f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={MAX_CHANNEL}"><title>Дневник Хищницы в MAX</title></head><body><main><h1><a href="{MAX_CHANNEL}">Открыть дневник в MAX</a></h1></main></body></html>')

for slug,(title,desc,body,theme) in PAGES.items():
 body=body.replace('<h2>', '<h1>',1).replace('</h2>', '</h1>',1) if '<h1>' not in body else body
 html=head(slug,title,desc).replace('</head>', '<link rel="stylesheet" href="salon.css?v=20261111-mobile-top2"></head>' if slug=='reviews' else '</head>')+f'<body class="inner-page {theme}">'+header(slug)+f'<main id="main">{body}</main>'+footer()+'<canvas id="liquid" aria-hidden="true"></canvas></body></html>'
 if slug=='editor':
  html=html.replace('</head>','<meta name="robots" content="noindex"></head>')
 (ROOT/f'{slug}.html').write_text(html)

# Preserve the existing home composition while adding real page navigation.
if (ROOT/'tools/home-original.html').exists():
 home=(ROOT/'tools/home-original.html').read_text()
 home=home.replace('<link rel="stylesheet" href="style.css">','<link rel="canonical" href="'+BASE+'"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="luxury.css"><script src="ui.js" defer></script>')
 home=re.sub(r'<a class="skip"[^>]*>.*?</a>', '', home)
 home=re.sub(r'<header>.*?</header>',header(),home,flags=re.S)
 home=home.replace('https://t.me/alenaladushki',VK).replace('напишите мне в Telegram','напишите мне ВКонтакте')
 home=home.replace('<b>42</b><span>посаженных дерева</span>','<b>Лично</b><span>внимание к вашему запросу</span>')
 home=home.replace('<a class="button primary" href="'+VK+'" target="_blank" rel="noopener">Открыть дневник <span>↗</span></a>','<a class="button primary" href="individual.html">Личное сопровождение <span>↗</span></a>')
 home=home.replace('href="#story">Давайте знакомиться','href="about.html">Давайте знакомиться')
 from transformations import transformations
 home=home.replace('<section class="manifesto section"',transformations()+'<section class="manifesto section"',1)
 # Replace the selfie paper hero with an integrated fashion sprite.
 home=re.sub(r'<figure class="photo hero-photo collision">.*?</figure>','',home,count=1,flags=re.S)
 home=home.replace('Стоимость и условия обсуждаем лично до начала работы.','Выберите формат и уточните условия до начала работы.')
 home=home.replace('Обсудить сопровождение <span>↗</span>','Подробнее о сопровождении <span>↗</span>',1)
 home=home.replace(f'<a href="{VK}" target="_blank" rel="noopener" class="text-link">Подробнее о сопровождении', '<a href="individual.html" class="text-link">Подробнее о сопровождении',1)
 home=home.replace(f'<a href="{VK}" target="_blank" rel="noopener" class="text-link">Узнать о ближайшей группе','<a href="marathons.html" class="text-link">Узнать о ближайшей группе',1)
 new=section('Встречи, которые<br><em>хочется ждать.</em>',cards(event_items),'АФИША · КЛУБ · РЕТРИТЫ')
 new+=section('Слова, которые <em>остаются.</em>',home_review_markup()+link('reviews.html','Войти в галерею отзывов','button primary'))
 home=home.replace('<section class="faq section">',new+'<section class="faq section">')
 home=re.sub(r'<footer>.*?</footer>',footer(),home,flags=re.S)
 # Keep the personal easter egg safely isolated from page functionality.
 home=home.replace('<button id="secret"','<button id="secret"')
 # Remove redundant channel CTAs, retain service navigation and the social footer.
 home=re.sub(r'<a[^>]*>Давайте знакомиться.*?</a>', '', home)
 home=re.sub(r'<a[^>]*>В дневник Хищницы.*?</a>', '', home)
 home=home.replace('<span class="small-star">✳</span>',icon('spark'))
 home=home.replace('<i>✳</i>',icon('spark'))
 (ROOT/'index.html').write_text(home)
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+p+'</loc></url>' for p in ['']+[f'{s}.html' for s in PAGES if s not in {'checkout','editor'}])+'</urlset>')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /checkout.html\nDisallow: /tools/\nDisallow: /tests/\nSitemap: '+BASE+'sitemap.xml\n')
try:
 from privacy_pages import build_privacy_pages
except ModuleNotFoundError:
 privacy_slugs=[p.stem for p in ROOT.glob('*.html') if p.stem not in PAGES and p.stem not in {'index','diary'}]
else:
 privacy_slugs=build_privacy_pages()
for path in ROOT.glob('*.html'):
 if path.stem=='diary':continue
 text=path.read_text()
 # Replace retired destinations even in preserved editorial/legal pages.
 text=text.replace('questionnaire-individual.html','questionnaire-marathon.html').replace('questionnaires.html','questionnaire-marathon.html')
 text=re.sub(r'href="checkout\.html(?:\?[^"]*)?"', 'href="services.html"',text)
 if path.stem=='articles':
  text=text.replace('<section class="content-section editorial-updates"', f'<section class="content-section"><p>{link(SOCIALS[3][1],"Читать новые публикации в Дзене","button primary")}</p></section><section class="content-section editorial-updates"',1)
 if path.stem=='privacy':
  text=text.replace('Приём анкет на сайте пока закрыт. Демо-заполнение работает только в памяти вашей вкладки и ничего не отправляет. Защищённый сбор будет открыт после настройки российского сервера и оформления необходимых документов.', 'Анкета марафона заполняется в браузере. Сайт формирует PDF на вашем устройстве. Передать его Алёне можно самостоятельно в личном чате MAX.')
  text=re.sub(r'<h2>Как будет устроен защищённый приём</h2><p>.*?</p>\s*<p>.*?</p>', '<h2>Как передаётся анкета</h2><p>Сайт не получает ответы анкеты и не сохраняет их в браузерном хранилище. Скачанный PDF остаётся на вашем устройстве до удаления. Прикрепляя файл в личном чате Алёны, вы передаёте его через MAX. Не включайте в него медицинские сведения.</p>',text,flags=re.S)
 if path.stem=='consent':
  text=text.replace('Сейчас доступно демонстрационное заполнение анкет без отправки ответов; приём реальных анкет ещё не открыт.', 'Анкета превращается в PDF на вашем устройстве. Вы сами прикрепляете PDF в личном чате Алёны в MAX.')
  text=text.replace('Перед передачей анкеты согласие подтверждается отдельно, без заранее установленной отметки; сервер фиксирует версию документа, время и связь с отправленной анкетой.', 'Согласие подтверждается отдельно, без заранее установленной отметки. Дата заполнения и отметка о согласии включаются в PDF.')
 if path.stem in {'consent','privacy'}:
  text=re.sub(r'<a href="https://max\.ru/(?:id503410262979_biz|u/[^"]+)">MAX(?: проекта)?</a>',lambda m:f'<a href="{MAX or VK}">{"MAX" if MAX else "ВКонтакте"}</a>',text)
 for image in ['hero','photo1','photo2','photo3','photo4','photo5']:
  text=text.replace(image+'.jpg','assets/site/'+image+'.webp')
 if path.stem in {'questionnaire-marathon','editor'}:
  text=re.sub(r'<script[^>]*src="(?:app|liquid-physics)\.js[^"]*"[^>]*></script>','',text)
  text=re.sub(r'<canvas id="liquid"[^>]*></canvas>','',text)
 if path.stem=='index':
  text=re.sub(r'(<img class="steak"[^>]*)(>)',lambda m:m[1].replace(' loading="lazy"','')+' fetchpriority="high" decoding="async"'+m[2] if 'fetchpriority=' not in m[1] else m[0],text)
  if 'id="steak-steam"' not in text:
   text=re.sub(r'(<img class="steak"[^>]*>)',r'\1<canvas id="steak-steam" aria-hidden="true"></canvas>',text,count=1)
  if 'src="steak-steam.js' not in text:text=text.replace('</head>','<script src="steak-steam.js?v=20261204-v1" defer></script></head>')
 if '<image data-src=' in text and 'src="lazy-media.js' not in text:
  text=text.replace('</head>','<script src="lazy-media.js?v=20261204-v1" defer></script></head>')
 text=re.sub(r'<footer.*?</footer>',footer(),text,flags=re.S)
 if 'class="back-to-top"' not in text:
  text=text.replace('</body>','<button class="back-to-top" type="button" aria-label="Наверх страницы" hidden>'+icon('chevron')+'</button></body>')
 if 'src="scroll-top.js' not in text:text=text.replace('</head>','<script src="scroll-top.js" defer></script></head>')
 if path.stem=='index':text=re.sub(r'<span class="round-stamp">.*?</span>','',text,flags=re.S)
 if path.stem=='index':
  for title,answer in [('Ты врач или диетолог?',FAQ_EXPERT),('Как долго длится сопровождение?',FAQ_DURATION)]:
   text=re.sub(r'(<summary>'+re.escape(title)+r'.*?</summary>)<p>.*?</p>',lambda m:m[1]+'<p>'+answer+'</p>',text)
  text=re.sub(r'<div class="home-review-preview">.*?</div>',lambda m:home_review_markup(),text,flags=re.S)
  if 'id="home-diary-link"' not in text:
   text=text.replace('<section class="journal section" id="diary">','<section class="journal section" id="diary"><div id="home-diary-link" class="contact-buttons">'+link(MAX_CHANNEL,'Мой дневник в MAX','button primary')+'</div>')
  text=text.replace('Ближайший набор, программа и условия — у Алёны. Дата следующей группы будет опубликована после подтверждения.',event_items[0][2])
  for label in ['Написать мне в MAX','Написать Алёне в MAX','Написать в MAX']:
   text=re.sub(r'<a[^>]*href="'+re.escape(MAX_CHANNEL)+r'"[^>]*>\s*'+label+r'(?:(?!</a>).)*</a>',lambda m:contact_buttons(),text,flags=re.S)
  from transformations import transformations
  text=re.sub(r'<section id="before-after".*?</section>','',text,flags=re.S)
  text=text.replace('<section class="manifesto section"',transformations()+'<section class="manifesto section"',1)
 credit=re.search(r'<p class="fire-credit">.*?</p>',text,re.S)
 if credit:
  text=text.replace(credit.group(0),'').replace('</footer>',credit.group(0)+'</footer>')
 text=re.sub(r'<link rel="icon"[^>]*>', '<link rel="icon" type="image/png" href="favicon.png?v=paw3">',text)
 text=re.sub(r'<a class="skip"[^>]*>.*?</a>','',text)
 text=re.sub(r'<header class="site-header">.*?</header><nav id="mobile-menu".*?</nav>',header(path.stem if path.stem!='index' else 'index'),text,flags=re.S)
 # Strip old cache keys before checking the shared asset tags.
 text=re.sub(r'((?:src|href)="(?:style|luxury|icons|privacy)\.(?:css|js)|src="(?:ui|app|liquid-physics|intake|commerce|scroll-top)\.js)\?v=[^"]*',r'\1',text)
 if 'src="privacy.js"' not in text:
  text=text.replace('</head>','<link rel="stylesheet" href="privacy.css"><script src="privacy.js" defer></script></head>')
 if path.stem in privacy_slugs:
  text=text.replace('</head>','<link rel="stylesheet" href="luxury.css"></head>') if 'href="luxury.css"' not in text else text
  text=text.replace('<body>', '<body>'+header()) if 'class="site-header"' not in text else text
  text=re.sub(r'<footer.*?</footer>',footer(),text,flags=re.S)
  if 'src="ui.js"' not in text:text=text.replace('</head>','<script src="ui.js" defer></script></head>')
 text=text.replace('href="logo.svg"><link rel="stylesheet"','href="favicon.svg?v=lion-2"><link rel="stylesheet"')
 text=text.replace('https://m.dzen.ru/carnivorelife','https://dzen.ru/carnivorelife')
 if 'href="icons.css"' not in text:text=text.replace('</head>','<link rel="stylesheet" href="icons.css"></head>')
 if 'src="app.js"' in text and 'src="liquid-physics.js"' not in text:text=text.replace('<script src="app.js"','<script src="liquid-physics.js" defer></script><script src="app.js"')
 text=text.replace('<span>↗</span>',icon('arrow'))
 text=text.replace('href="logo.svg"','href="favicon.svg?v=lion-2"') if '<link rel="icon" href="logo.svg"' in text else text
 for asset in ['style.css','luxury.css','icons.css','privacy.css','ui.js','app.js','liquid-physics.js','privacy.js','intake.js','commerce.js','scroll-top.js']:
  text=text.replace('="'+asset+'"','="'+asset+'?v=20261111-mobile-top2"')
 text=text.replace('luxury.css?v=20261111-mobile-top2','luxury.css?v=20261219-v2').replace('app.js?v=20261111-mobile-top2','app.js?v=20261204-v1').replace('liquid-physics.js?v=20261111-mobile-top2','liquid-physics.js?v=20261203-v2').replace('salon.css?v=20261111-mobile-top2','salon.css?v=20261219-v2')
 text=text.replace('style.css?v=20261111-mobile-top2','style.css?v=20261204-v1')
 text=text.replace('ui.js?v=20261111-mobile-top2','ui.js?v=20261219-v1')
 text=re.sub(r'(assets/services/alena-(?:marathons|analyses)\.webp)(?:\?v=[^"]*)?',r'\1?v=20261204-v1',text)
 text=text.replace('src="logo.svg"','src="logo.svg?v=lion-2"')
 # Keep repeated builds idempotent, including preserved legacy pages.
 seen_assets=set()
 def unique_asset(match):
  tag=match.group(0)
  if tag in seen_assets:return ''
  seen_assets.add(tag)
  return tag
 text=re.sub(r'<link[^>]*href="[^"]+\.css(?:\?[^"]*)?"[^>]*>|<script[^>]*src="[^"]+"[^>]*></script>',unique_asset,text)
 path.write_text(CHAT_LINK.sub(chat_link_in_new_tab,text))
# Append privacy routes to the sitemap without duplication.
sitemap=(ROOT/'sitemap.xml').read_text()
sitemap=sitemap.replace('</urlset>',''.join('<url><loc>'+BASE+slug+'.html</loc></url>' for slug in privacy_slugs)+'</urlset>')
(ROOT/'sitemap.xml').write_text(sitemap)
print(f'Built home + {len(PAGES)} editorial pages + {len(privacy_slugs)} privacy/intake pages')
