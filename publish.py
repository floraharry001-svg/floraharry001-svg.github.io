"""Publish each guide and worksheet directly at its GitHub Pages project path."""
from pathlib import Path
from html import escape as esc
from xml.etree import ElementTree as ET
from urllib.request import urlopen,Request
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
import base64, json, os, re, sys, time

SOURCE=Path(__file__).resolve().parent/'independent'
sys.path.insert(0,str(SOURCE))
from build import Site, DATA, CSS, JS, MARK, write, verify, icon, slug, categories, cats, dialog, external, LIT

from studio import studio,path as newpath

BASE='https://floraharry001-svg.github.io/'
OUT=Path('public')
BING='FBBE1C0881DB8F5B6CF9D380C5705AE3'
GOOGLE='google56fc916d9d6674d0.html'
KEY='416d51b862668e943b2665234d15a2b8'

def report(message):
 print(message,flush=True)
 if os.getenv('GITHUB_STEP_SUMMARY'):
  with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f: f.write(message+'\n\n')

def directory(media):
 colors=['#ffdc47','#bba0fb','#6be2d5','#ff9eaa','#b6e7ff','#ffad64']
 items=[];listing=[]
 for i,d in enumerate(DATA):
  name=esc(d['name']);topic=esc(d['topic'])
  g=slug(d['name'],False)+'/';s=slug(d['name'],True)+'/'
  p=newpath(d['name'],True)+'/';q=newpath(d['name'],False)+'/'
  for u,k in ((g,name+' Guide'),(s,name+' Spreadsheet 2027'),(p,name+' Spreadsheet 2027 Planner'),(q,name+' QC')):
   listing.append({'@type':'ListItem','position':len(listing)+1,'name':k,'url':BASE+u})
  items.append(f"""<article class="card" data-search="{esc((name+' '+d['topic']).lower())}" style="--paint:{colors[i%6]}"><div class="cardtop"><span class="letter">{name[:2].upper()}</span><div><h3>{name}</h3><p>{topic}</p></div></div><div class="pair"><a href="{g}" aria-label="{name} guide">{icon('book')}Guide</a><a href="{s}" aria-label="{name} spreadsheet 2027">{icon('sheet')}Worksheet</a><a class="planner" href="{p}" aria-label="{name} spreadsheet 2027 cost planner">{icon('plus')}Cost planner</a><a class="photoqc" href="{q}" aria-label="{name} QC">{icon('check')}QC photos</a></div></article>""")
 title='33 Shopping Agents | 2027 Spreadsheets, QC & Guides'
 description='Compare 33 buying agents with practical guides, editable 2027 worksheets, interactive cost planners and photo quality checks for each platform.'
 graph=json.dumps({'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':BASE,'description':description,'mainEntity':{'@type':'ItemList','numberOfItems':132,'itemListElement':listing}},ensure_ascii=False)
 brand=f'<a class="brand" href="./">{MARK}<span>Agent<b>Index</b></span></a>'
 intro=external(LIT,icon('bag')+'buy spreadsheet','btn lime')+external(LIT,icon('sheet')+'View spreadsheet','btn white')
 links='<div class="quick"><a href="./">Home</a><a href="#platforms">Platforms</a><a href="#about">About</a></div>'
 popup=dialog('menu','Explore',links+'<h3>Categories on Litbuy</h3><div class="twocol">'+cats()+'</div>')
 write(OUT/'index.html',f"""<!doctype html><html lang="en"><head>
 <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
 <meta name="msvalidate.01" content="{BING}"><title>{esc(title)}</title><meta name="description" content="{description}"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="theme-color" content="#111125">
 <link rel="canonical" href="{BASE}"><link rel="icon" href="assets/mark.svg"><link rel="preload" href="assets/display.woff" as="font" type="font/woff" crossorigin><link rel="preload" href="assets/cover.webp" as="image" fetchpriority="high">
 <link rel="stylesheet" href="assets/site.css"><script defer src="assets/app.js"></script>
 <meta property="og:url" content="{BASE}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{description}"><meta property="og:type" content="website"><meta property="og:image" content="{BASE}assets/cover.webp">
 <script type="application/ld+json">{graph}</script></head>
 <body><a class="skip" href="#platforms">Skip to directory</a>
 <header><div class="wide nav">{brand}<nav aria-label="Main"><a href="#platforms">Platforms</a><details class="drop"><summary>Categories {icon("down")}</summary><div class="dropbox"><strong>Categories on Litbuy</strong><div>{cats()}</div></div></details><a href="#about">About</a></nav>
 <a class="jump" href="#search">{icon("search")}Find a platform</a><button class="menuicon" aria-label="Open navigation" data-open="menu">{icon('menu')}</button></div></header>
 <main><section class="hero"><div class="wide hero-inner"><div class="copy"><span class="kicker">{icon("star")}Independent field guides</span><h1><span>Shopping agents</span> <em>2027 directory</em></h1>
 <p>Choose a platform to read the guide, edit a worksheet, calculate costs or review QC photos.</p><div class="actions">{intro}</div><small>Both links open Litbuy in a new tab</small></div><span class="city">{icon("pin")}London, UK</span></div></section>
 <section class="wide platforms" id="platforms"><div class="line"><h2>{icon('grid')}Platforms <span id="count" aria-live="polite">33</span></h2>
 <div class="controls"><label class="query">{icon('search')}<input type="search" id="search" aria-label="Filter by platform or topic" placeholder="Name or topic"></label><label class="sort"><select id="order" aria-label="Platform order"><option value="featured">Featured</option><option value="alpha">A to Z</option></select>{icon("down")}</label></div></div>
 <div id="cards">{''.join(items)}</div><div id="empty" hidden>No matches. <button id="clear">Clear search</button></div></section>
 {categories()}
 <section class="wide notes" id="about"><h2>Using the directory</h2><details open><summary>Where should I start?</summary><p>Start with Guide for buying advice or Worksheet for the original 2027 examples. Cost planner calculates row totals and exports a CSV. QC photos helps you compare two images on your device and save an inspection report.</p></details><details><summary>How do I save an edited table?</summary><p>Use Download CSV before leaving the page. The entries are stored in the current tab while you work. Open the CSV in your preferred spreadsheet app.</p></details></section></main>
 <footer><div class="wide">{brand}<p>Independent guides and practice data. No endorsement by the listed platforms. Shopping buttons and categories open Litbuy in a new tab.</p><a href="#platforms">Platforms</a></div></footer>
 <nav class="dock" aria-label="Mobile"><a href="./">{icon("home")}Home</a><a href="#platforms">{icon("book")}Platforms</a><button data-open="menu">{icon("grid")}Categories</button><a href="#search">{icon("search")}Search</a></nav>{popup}</body></html>""")
 for n in ['display.woff','OFL.txt','icons.webp']:write(OUT/'assets'/n,media[n])
 write(OUT/'assets/cover.webp',media['london.webp'])
 write(OUT/'assets/mark.svg',MARK)
 write(OUT/'assets/site.css',CSS+"""
 .pair{display:grid;grid-template-columns:1fr 1fr;gap:.45rem}
 .pair a{font-size:.875rem;min-height:44px;padding:.62rem .2rem}
 .pair a.planner{background:#203dab;color:white}
 .pair a.photoqc{background:#f9cc45;color:#14132a}
 .pair a:hover{color:#111329;background:#f0ebff}
 .pair a:nth-child(3){border-left:0}
 .pair{gap:0}
 .pair a:nth-child(n+3){border-top:var(--line)}
 @media(max-width:540px){.platforms .card{display:block}.platforms .card .pair{border-left:none;border-top:var(--line);display:grid;background:white}.platforms .pair a{justify-content:center;border-top:0}.platforms .pair a:nth-child(even){border-left:var(--line)}.platforms .pair a:nth-child(n+3){border-top:var(--line)}}
 @media(max-width:1150px){.pair a svg{display:none}}
 @media(max-width:420px){.pair a{font-size:.82rem}}
 .cardtop p{margin:4px 0 0;letter-spacing:normal;line-height:1.25;font-size:.93rem;color:#191632}
 .cardtop h3{overflow-wrap:anywhere}
 #search{scroll-margin-top:6.75rem}
 @media(min-width:761px){.hero:before{background:linear-gradient(90deg,#110a3c66 10%,#150d4652 32%,transparent 64%)}}
 @media(max-width:540px){.cardtop p{font-size:.86rem}.cardtop h3{font-size:1.22rem}.cardtop>div{min-width:0}.cardtop{gap:.55rem;padding-inline:.7rem}}
 """)
 write(OUT/'assets/app.js',JS+"""
 const search=one('#search'),list=one('#cards'),items=all('[data-search]',list);
 const update=()=>{
   const f=search.value.toLowerCase().trim();
   items.forEach(el=>el.hidden=!el.dataset.search.includes(f));
   const count=items.filter(x=>!x.hidden).length;
   one('#count').textContent=count;
   one('#empty').hidden=!!count;
 };
 search.oninput=update;
 one('#clear').onclick=()=>{search.value='';update();search.focus()};
 one('#order').onchange=e=>{
  const nodes=items.slice();
  if(e.target.value==='alpha')nodes.sort((a,b)=>a.dataset.search.localeCompare(b.dataset.search));
  nodes.forEach(n=>list.append(n));
 };
 update();
 """)

def build():
 if OUT.exists() and any(OUT.iterdir()):raise ValueError('Provide an empty build directory')
 media={}
 for f in ['graphics.json','covers.json']:
  for name,chunks in json.loads((SOURCE/f).read_text()).items():
   media[name]=base64.b64decode(''.join(chunks),validate=True)
 assert len(DATA)==33
 urls=[BASE]
 titles=set()
 for i,d in enumerate(DATA):
  for sheet in (False,True):
   site=Site(d,i,sheet,BASE.split('/')[2],OUT)
   site.origin=BASE+site.id+'/'
   site.export(media,False)
   (site.root/'404.html').unlink()
   for t in site.root.glob('*.txt'):
    if re.fullmatch('[a-f0-9]{32}.txt',t.name):t.unlink()
   assert verify(site)==4
   for url,title,desc in site.pages:
    assert title not in titles and url.startswith(site.origin)
    assert 'localhost' not in url
    titles.add(title);urls.append(url)
 assert len(urls)==len(set(urls))==265
 additions=studio(OUT,BASE,media,[d['name'] for d in DATA])
 urls+=additions
 assert len(urls)==len(set(urls))==529
 # Track the 132 editorial sites individually in Search Console. The root
 # directory remains in the full sitemap; it does not belong to a platform.
 maps=sorted(OUT.glob('*/sitemap.xml'))
 assert len(maps)==132
 pages=[]
 for path in maps:
  locs=[n.text for n in ET.parse(path).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
  assert len(locs)==4 and all(u.startswith(BASE+path.parent.name+'/') for u in locs)
  pages.extend(locs)
 assert sorted(pages)==sorted(urls[1:])
 index='<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
 index+=''.join(' <sitemap><loc>'+BASE+p.relative_to(OUT).as_posix()+'</loc></sitemap>\n' for p in maps)
 write(OUT/'sites-index.xml',index+'</sitemapindex>\n')
 directory(media)
 write(OUT/GOOGLE,'google-site-verification: '+GOOGLE)
 write(OUT/(KEY+'.txt'),KEY)
 write(OUT/'robots.txt',f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
 write(OUT/'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f' <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n')
 write(OUT/'.nojekyll','')
 write(OUT/'404.html','<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page missing | Agent Index</title><meta name="robots" content="noindex"></head><body><h1>Page not found</h1><a href="/">Find a platform</a></body></html>')
 report('Built 132 sites, including 66 new cost planners and photo guides. All 396 articles and 132 homepages plus the directory are in sitemap.xml.')

def get(url,attempts=3):
 assert url.startswith(BASE)
 for i in range(attempts):
  try:
   with urlopen(Request(url,headers={'User-Agent':'AgentIndex-DeploymentCheck/1.0'}),timeout=15) as r:
    assert r.status==200 and r.geturl()==url
    return r.read().decode('utf-8')
  except (OSError,AssertionError):
   if i+1==attempts:raise
   time.sleep(5+i)

def test(url):
 time.sleep(.18)
 html=get(url)
 if f'<link rel="canonical" href="{url}">' not in html or 'noindex' in html or '.localhost/' in html:
  raise ValueError('Incorrect page metadata at '+url)
 if re.search(r'-(?:planner|qc)/',url):
  assert 'data-kind=' in html or 'class="prose"' in html
 if url.count('/')==4:
  assert 'href="https://litbuycn.com/"' in html and 'noopener nofollow' in html
  assert html.count('class="cat"')==10
 return url

def online(send):
 attempts=12
 for i in range(attempts):
  try:
   if get(BASE+KEY+'.txt',1).strip()==KEY and all(get(BASE+p,1)==(OUT/p).read_text() for p in ('sitemap.xml','sites-index.xml')):break
  except (AssertionError,OSError):pass
  time.sleep(6)
 else:raise RuntimeError('Waiting for the new sitemap or key')
 assert get(BASE+GOOGLE).strip()=='google-site-verification: '+GOOGLE
 assert BING in get(BASE)
 urls=[n.text for n in ET.parse(OUT/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
 assert len(urls)==529
 maps=[n.text for n in ET.parse(OUT/'sites-index.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
 assert len(maps)==len(set(maps))==132
 def verify_map(u):
  time.sleep(.18)
  assert get(u)==(OUT/u.removeprefix(BASE)).read_text()
 with ThreadPoolExecutor(max_workers=3) as pool:
  list(pool.map(verify_map,maps))
 report('Verified the sitemap index and all 132 individual site maps online.')
 reports=[]
 with ThreadPoolExecutor(max_workers=3) as pool:
  for i,u in enumerate(pool.map(test,urls),1):
   if i%25==0:print(i,'public pages checked',flush=True)
   reports.append(u)
 report(f'HTTP 200 and matching canonical tags for {len(reports)} live URLs. Both webmaster verification markers are present.')
 if not send:return
 # The UTF-8 validation file is at /{key}.txt, the standard root location.
 assert urlsplit(BASE).path=='/' and re.fullmatch('[a-zA-Z0-9-]{8,128}',KEY)
 assert get(BASE+KEY+'.txt')==KEY
 urls=[BASE]+urls[265:]
 assert len(urls)==265 and all(re.search(r'-(?:planner|qc)/',url) for url in urls[1:])
 data=dict(host=urlsplit(BASE).hostname,key=KEY,urlList=urls)
 req=Request('https://api.indexnow.org/indexnow',data=json.dumps(data).encode(),headers={'Content-Type':'application/json; charset=utf-8','User-Agent':'AgentIndex-Publisher/1.0'})
 try:
  with urlopen(req,timeout=30) as response:
   assert response.status in (200,202)
   report(f'IndexNow · HTTP {response.status} · {len(urls)} URLs')
 except HTTPError as e:
  print(f'::warning::IndexNow rejected the notification (HTTP {e.code}). Review the key and the webmaster reports.')
  report(f'IndexNow notification failed (HTTP {e.code}). No retry scheduled. The Pages deployment and live checks passed.')
 except (URLError,TimeoutError) as e:
  print('::warning::IndexNow request could not be confirmed.')
  report(f'IndexNow response unconfirmed ({type(e).__name__}). Check webmaster reports before retrying.')

if __name__=='__main__':
 if '--test' in sys.argv:online('--notify' in sys.argv)
 else:build()
