from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import unittest,re,json
ROOT=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=[];self.anchors=[];self.h1=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='a':self.anchors.append(a)
  if tag=='h1':self.h1+=1
  for key in ('href','src'):
   if key in a:self.links.append(a[key])
class SiteChecks(unittest.TestCase):
 def test_pages_are_reachable(self):
  for page in ['about','services','individual','marathons','menu','consultation','analyses','reviews','nutrition','diary','articles','food','faq','contacts','events','club','retreats','documents','questionnaire-marathon']:
   self.assertTrue((ROOT/f'{page}.html').exists(),page)
 def test_links_and_images_resolve(self):
  config=json.loads((ROOT/'site-config.json').read_text())
  chats={config['max_message_url'],config['vk_message_url']}
  found=set()
  for path in ROOT.glob('*.html'):
   p=Links();p.feed(path.read_text());self.assertEqual(p.h1,1,path.name)
   self.assertEqual(len(p.ids),len(set(p.ids)),path.name)
   for anchor in p.anchors:
    if anchor.get('href') in chats:
     found.add(anchor['href'])
     self.assertEqual(anchor.get('target'),'_blank',path.name)
     self.assertTrue({'noopener','noreferrer'}.issubset(anchor.get('rel','').split()),path.name)
   for link in p.links:
    u=urlparse(link)
    if u.scheme or link.startswith('//'):continue
    target=ROOT/unquote(u.path) if u.path else path
    self.assertTrue(target.exists(),f'{path.name}: {link}')
    if u.fragment and target.suffix=='.html':
     t=Links();t.feed(target.read_text());self.assertIn(u.fragment,t.ids,f'{path.name}: {link}')
  self.assertEqual(found,chats)
 def test_real_review_assets_exist(self):
  self.assertGreaterEqual(len(list((ROOT/'assets/reviews-redacted').glob('*.webp'))),20)
 def test_shared_navigation_and_clear_hero(self):
  buttons=[]
  for page in ROOT.glob('*.html'):
   if page.stem=='diary':continue
   html=page.read_text()
   buttons.append(re.search(r'<button class="menu-toggle".*?</button>',html).group())
   self.assertEqual(html.count('id="mobile-menu"'),1,page.name)
   self.assertIn('ui.js?v=20261219-v1',html,page.name)
   self.assertIn('luxury.css?v=20261219-v2',html,page.name)
  self.assertEqual(len(set(buttons)),1)
  self.assertNotIn('home-fashion',(ROOT/'index.html').read_text())
  self.assertIn('assets/alena-about-20261203.jpg',(ROOT/'about.html').read_text())
 def test_published_review_sources_are_redacted(self):
  html=(ROOT/'reviews.html').read_text()
  self.assertNotIn('assets/reviews/',html)
  self.assertEqual(html.count('data-review='),len(json.loads((ROOT/'review-catalog.json').read_text())['items']))
 def test_salon_and_footer(self):
  html=(ROOT/'reviews.html').read_text()
  self.assertEqual(html.count('class="salon-frame '),len(json.loads((ROOT/'review-catalog.json').read_text())['items']))
  self.assertIn('class="salon-host"',html)
  self.assertIn('aria-label="Закрыть отзыв"',html)
  for page in ROOT.glob('*.html'):
   self.assertNotIn('Постановочные fashion-образы',page.read_text())
 def test_review_images_fully_decode(self):
  from PIL import Image
  for path in (ROOT/'assets/reviews-redacted').glob('*.webp'):
   with Image.open(path) as image:
    image.load()
    self.assertGreater(min(image.width,image.height),100,path.name)
 def test_review_catalog_covers_all_sources(self):
  catalog=json.loads((ROOT/'review-catalog.json').read_text())
  items=catalog['items']
  photos=[photo for item in items for photo in [item['image'],*item.get('continued_in', [])]]
  self.assertEqual(len(photos),len(set(photos)))
  for photo in photos:
   self.assertTrue((ROOT/'assets/reviews-redacted'/('review-'+photo)).exists())
  for number in [37,38,40,41]:
   self.assertNotIn(f'source-{number}.webp',photos)
  self.assertEqual(items[0]['continued_in'],['07-gallery.webp','06-gallery.webp'])
  self.assertEqual(items[1]['continued_in'],['source-28.webp'])

 def test_fireplace_has_transparent_surroundings_and_opening(self):
  from PIL import Image
  with Image.open(ROOT/'assets/palace-fireplace-cutout.webp') as image:
   self.assertEqual(image.mode,'RGBA')
   alpha=image.getchannel('A');w,h=image.size
   for point in [(0,0),(w-1,0),(0,h-1),(w-1,h-1),(w//2,h//2)]:self.assertEqual(alpha.getpixel(point),0)
   self.assertGreater(alpha.getpixel((w//2,h//5)),240)
 def test_circle_videos_use_only_native_controls(self):
  circles=[]
  for page in ROOT.glob('*.html'):
   html=page.read_text()
   self.assertNotIn('class="circle-play"',html,page.name)
   circles.extend(re.findall(r'<figure class="journal-video circle-video">.*?</figure>',html))
  self.assertEqual(len(circles),4)
  for circle in circles:self.assertIn('<video controls ',circle)
 def test_single_marathon_application(self):
  for retired in ['checkout.html','questionnaires.html','questionnaire-individual.html']:
   self.assertFalse((ROOT/retired).exists())
   for page in ROOT.glob('*.html'):
    self.assertNotIn('href="'+retired,page.read_text(),page.name)
  schema=json.loads((ROOT/'questionnaires/marathon.json').read_text())
  ids={f['id'] for section in schema['sections'] for f in section['fields']}
  self.assertTrue({'name','age','weight','height','experience','duration'}.issubset(ids))
  html=(ROOT/'questionnaire-marathon.html').read_text()
  self.assertIn('id="marathon-form"',html)
  self.assertNotIn('intake.js',html)
  self.assertNotIn('app.js',html)
 def test_recipe_images_are_individual_and_lazy(self):
  recipes=json.loads((ROOT/'recipes.json').read_text());self.assertEqual(len(recipes),100)
  self.assertFalse(any('image_cell' in x for x in recipes))
  for x in recipes:self.assertTrue((ROOT/x['image']).exists())
  self.assertNotIn('recipe-atlas',(ROOT/'food.html').read_text())
  self.assertEqual(len(re.findall(r'<img class="recipe-photo"[^>]*loading="lazy"',(ROOT/'food.html').read_text())),100)
if __name__=='__main__':unittest.main()
