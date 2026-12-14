"""Generate cost planners and photo inspection guides. Uses the pinned common assets."""
import json,base64,re,math,hashlib
from pathlib import Path
from html import escape as e
from build import categories,external,dialog,cats,icon,slug,write,LIT,textlimit
HERE=Path(__file__).resolve().parent
THEMES='travel folio tape vinyl transit orbit block spread gallery gridline pavilion'.split()
LAYOUTS='tiles listing offset review shelf ledger'.split()
CITY='Rome|Venice|Los Angeles|Barcelona|Brooklyn|Amsterdam|Zermatt|Lisbon|Seattle'.split('|')
# A distinct commissioned cover treatment and color pair for each platform.
COLORS="""2339ae ffd765 eef0ff
492049 ffbfac fcebe4
301468 f9a9ff f7edff
064b49 ffc982 eff6dc
102860 8ce3ff e9f2ff
781f2a ffe7b3 fbeddf
173750 ffb999 e7f2fa
0b453b fff480 f9f2dc
482096 ffac71 f5ecff
1d3069 a7f1df dcebef
7a233a ffd883 fdeaea
203478 f4ff60 e9ecff
672043 ffa6c9 f5e7f0
0d493b bfff90 e0f6ea
13214e a5efff e7f1ff
802726 f9edb0 fff3eb
17467a fff473 edf4fa
483065 ffc096 f4eaf6
1e4367 fdaacf fceef7
372b93 fff1a0 f1eaff
3c2269 fcc9ff f2eaf7
0c485b f6be7e fcf0df
174d85 bbfca2 e9f3fb
76212f ffdf9e ffeeeb
134168 f8bba8 e8f4f7
613332 f7ff9b f4eee4
332c74 ffba6b eceeff
043555 ffb790 f0f7fc
831e47 fff09a fff5df
381870 86fdff f2ebff
0e4b42 ffe19b e5f8fa
292a72 bbfada f2f4ff
7a212b ffa5bb ffede3""".splitlines()
def identity(t):
 strokes=['M4 3h15v5H4zm0 7h10v5H4zm0 7h17v4H4z','M2 21v-9a10 10 0 0 1 20 0v9h-6v-9a4 4 0 0 0-8 0v9z','M1 5h7l-4 14H0zm9 0h6l-4 14H6zm9 0h5l-4 14h-5z','M12 1a11 11 0 1 0 .01 22A11 11 0 0 0 12 1M12 8a4 4 0 1 0 .01 8A4 4 0 0 0 12 8','M1 4h14v4H1zm7 6h15v4H8zm-7 6h14v4H1z','M1 12Q12 12 12 1Q12 12 23 12Q12 12 12 23Q12 12 1 12','M1 1h10v10H1zm12 12h10v10H13zM1 13h10v10H1z','M1 21 12 2l11 19H1zm8-5h6l-3-6z','M1 2 11 4v18L1 20zm12 2 10-2v18l-10 2z','M1 2h4v20H1zm6 0h2v20H7zm4 0h7v20h-7zm9 0h3v20h-3z','M12 1a6 6 0 0 1 6 6v2a7 7 0 0 1-3 13H9A7 7 0 0 1 6 9V7a6 6 0 0 1 6-6']
 return '<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" fill-rule="evenodd" d="'+strokes[t]+'"/></svg>'
ARR='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 12h18m-8-8 8 8-8 8"/></svg>'
def path(n,s):
 return slug(n,True)+'-planner' if s else slug(n,False)[:-6]+'-qc'
def articlepath(a):
 return re.sub('[^a-z0-9]+','-',a['title'].lower().replace('’','')).strip('-')+'/'
def cover(name,k,t,v):
 # Six art-directed sequences. Each cover and module layout occurs once.
 dark,accent,soft=COLORS[(k+13*(k//33))%33].split()
 if k>=33:
  accent=COLORS[(k+7)%33].split()[1]
 return f'--dark:#{dark};--accent:#{accent};--soft:#{soft}'
def costs(items):
 labels=['Item','Qty','Unit cost','Other costs','Row total']
 table='<div class="columns" aria-hidden="true">'+''.join(f'<span>{x}</span>' for x in labels)+'</div><div class="rows">'
 total=0
 for i,row in enumerate(items):
  table+='<div class="entry">'
  for j,x in enumerate(row):
   setting=['type="text" maxlength="100"','type="number" step="1" min="1" max="99999" required','type="number" step="any" min="0" max="9999999" required','type="number" step="any" min="0" max="9999999" required'][j]
   table+=f'<label><span>{labels[j]}</span><input {setting} data-label="{labels[j]}" aria-label="{labels[j]} row {i+1}" value="{e(str(x))}"></label>'
  s=row[1]*row[2]+row[3]
  table+=f'<output>{s:,.2f}</output><button class="delete" aria-label="Remove row {i+1}">{icon("close")}</button></div>'
  total+=s
 table+='</div><p id="error" hidden>Check the highlighted fields. Enter whole quantities above zero and nonnegative costs.</p>'
 table+=f'<div class="bar"><div class="flex"><button class="rowbtn" id="add">{icon("plus")}Add row</button><button class="quiet" id="reset">Reset example</button></div><button class="rowbtn mainbtn" id="export">{icon("sheet")}Download CSV</button></div>'
 return 'Cost planner', 'Edit the example in one currency. Each row adds other costs once to quantity × unit cost. The sum includes every row. Remove alternatives before totaling an order.', f'<span>All rows</span><strong id="sum">{total:,.2f}</strong>',table
def photos(items):
 form=f'''<details class="photos" open><summary>Compare two photos {icon("down")}</summary><p>Choose up to two JPEG, PNG or WebP images. Tap a photo to enlarge. Your images stay on this device.</p><input id="upload" aria-label="Choose comparison photos" type="file" accept="image/jpeg,image/png,image/webp" multiple><button class="quiet" id="clear-pics" hidden>Remove photos</button><div id="view"></div></details><div class="checks">'''
 for i,(h,p) in enumerate(items):
  tests=''.join(f'<label><input type="radio" name="mark{i}" value="{value}"><span>{value}</span></label>' for value in ['Clear','Ask','Issue'])
  form+=f'<fieldset class="test"><legend>{e(h)}</legend><p>{e(p)}</p><div class="flex">{tests}</div></fieldset>'
 form+='''</div><label class="memo">Inspection notes<textarea id="note" placeholder="Order reference, photo number and what you still need to see"></textarea></label><div class="bar"><p id="advice" role="status"></p><button id="notes-file" class="rowbtn mainbtn">Save QC report ↓</button></div>'''
 return 'Photo review','Use Clear for visible matches, Ask for missing evidence and Issue for a visible problem. The report saves your ratings and notes as text.',f'<strong id="score">0 / {len(items)} reviewed</strong><progress value="0" max="{len(items)}" aria-label="Review progress"></progress>',form
def tool(d,kind,siteid):
 label,note,tally,content=(costs if kind=='sheet' else photos)(d['items'])
 return f'''<section class="wrap sect toolbox" id="tool" data-kind="{kind}" data-id="{siteid}">
 <div class="toolhead"><div><p class="smallcaps">{label}</p><h2>{e(d["topic"])}</h2><p>{note}</p></div><div class="metric" aria-live="polite">{tally}</div></div>
 <div class="toolbody">{content}<noscript>Enable JavaScript to use local tools and save your results.</noscript></div></section>'''
def cards(d,back,active,brand):
 lines=[]
 for j,a in enumerate(d['articles']):
  if j==active:continue
  teaser=textlimit(re.split(r'(?<=[.!?])\s+',a['parts'][0][1])[0],125)
  lines.append(f'''<a class="story" href="{back+articlepath(a)}"><div class="meta"><b>{j+1:02d}</b> 2 min read</div><h3>{e(a['title'])}</h3><p>{e(teaser)}</p><span class="more">Read article{ARR}</span></a>''')
 label='More from '+brand if active>=0 else ('Cost studies' if 'Spreadsheet' in brand else 'QC field notes')
 return f'<section class="wrap reading" id="articles"><div class="line"><h2>{e(label)}</h2><span class="hint">Independent analysis</span></div><div class="stories">{"".join(lines)}</div></section>'
def studio(out,base,media,names):
 data=json.loads((HERE/'features.json').read_text())
 assert [d['name'] for d in data]==names
 pics=[base64.b64decode(''.join(z),validate=True) for z in json.loads((HERE/'landmarks.json').read_text())]
 style=(HERE/'studio.css').read_text()
 js=(HERE/'interaction.js').read_text()
 urls=[];texts=set();titles=set();designs=set();sizes=[]
 for ix,rec in enumerate(data):
  name=rec['name']
  for sheet in [True,False]:
   kind='sheet' if sheet else 'qc'
   k=ix+(0 if sheet else 33)
   v=k//11;t=(k+v*3)%11;city=(ix*5+3*(not sheet)+ix//9)%9
   designs.add((t,v))
   mood=THEMES[t]+' '+LAYOUTS[v]+' '+kind
   palette=cover(name,k,t,v)+';--len:'+str(len(name))
   sid=path(name,sheet);origin=base+sid+'/'
   folder=out/sid;d=rec[kind];title2='Spreadsheet 2027' if sheet else 'QC';brand=name+' '+title2
   action='Cost planner' if sheet else 'Photo review'
   alt='QC' if sheet else 'Spreadsheet 2027'
   mark=identity(t)
   for file in ('icons.webp','OFL.txt','display.woff'):write(folder/'assets'/file,media[file])
   for file,content in [('cover.webp',pics[city]),('mark.svg',mark.replace('currentColor','#ed713d')),('site.css',style),('studio.js',js)]:write(folder/'assets'/file,content)
   siteurls=[]
   assert len(d['articles'])==3 and len(d['items'])==(3 if sheet else 4)
   for idx in [-1,0,1,2]:
    home=idx<0
    back='./' if home else '../'
    asset=back+'assets/'
    cross=back+'../'+path(name,not sheet)+'/'
    a=None if home else d['articles'][idx]
    trail='' if home else articlepath(a)
    url=origin+trail;urls.append(url);siteurls.append(url)
    title=brand+' | '+d['topic'] if home else a['title']+' | '+brand
    desc=textlimit(d['intro']+(' Edit and export a CSV.' if sheet else ' Save a QC report.')) if home else textlimit(a['parts'][0][1])
    assert title not in titles
    titles.add(title)
    graph={'@context':'https://schema.org','@type':'WebPage' if home else 'Article','name':title,'url':url,'description':desc,'inLanguage':'en','image':origin+'assets/cover.webp','isPartOf':{'@type':'WebSite','name':brand,'url':origin}}
    if not home:graph.update(headline=a['title'],author={'@type':'Organization','name':'Agent Index','url':base},citation=[u for _,u in rec['sources']])
    structured=json.dumps(graph,ensure_ascii=False).replace('<',r'\u003c')
    nav=f'<a href="{back}">Home</a><a href="{back}#articles">Articles</a><a href="{cross}">{alt}</a>'
    menu=f'<details class="drop"><summary>Categories {icon("down")}</summary><div class="dropin"><strong>Categories on Litbuy</strong><div class="twocol">{cats()}</div></div></details>'
    logo=f'<a class="brand" href="{back}" aria-label="{e(brand)} home">{mark}{e(name)} <small>{title2}</small></a>'
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="theme-color" content="#141522">
<meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{url}">
<meta property="og:url" content="{url}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{'website' if home else 'article'}"><meta property="og:image" content="{origin}assets/cover.webp">
<link rel="icon" href="{asset}mark.svg"><link rel="preload" href="{asset}cover.webp" as="image" fetchpriority="high">
<link rel="stylesheet" href="{asset}site.css"><script defer src="{asset}studio.js"></script><script type="application/ld+json">{structured}</script></head>
<body class="{mood}" style="{palette}"><a class="skip" href="#main">Skip to content</a>
<header><div class="wrap navbar">{logo}<nav class="navset" aria-label="Main">{nav}{menu}</nav>
<a class="jump" href="{back}#tool">{action}{ARR}</a><button class="mobile" aria-label="Open navigation" data-open>{icon("menu")}</button></div></header>
<main id="main">'''
    if home:
     cta=external(LIT,icon('bag')+'buy spreadsheet','pill')+external(LIT,icon('sheet')+'View spreadsheet','pill')
     photo=f'<figure class="visual"><div class="print"></div><div class="citypic" role="img" aria-label="An illustrated view of {CITY[city]}"></div><figcaption class="place">{icon("pin")}{CITY[city]}</figcaption><span class="stamp">{mark}</span></figure>'
     label='Independent cost guide' if sheet else 'Independent quality check'
     copy=f'<div class="copy"><div class="eyebrow">{label}</div><h1><span>{e(name)}</span> <em>{title2}</em></h1><p>{e(d["intro"])}</p><div class="actions">{cta}</div><small>Both links open Litbuy in a new tab.</small></div>'
     html+=f'<section class="hero"><div class="wrap lead">{copy}{photo}</div></section>'
     blocks=[tool(d,kind,sid),cards(d,back,idx,brand),categories()]
     order=[(0,1,2),(2,0,1),(1,0,2),(0,2,1),(1,2,0),(2,1,0)][v]
     html+=''.join(blocks[z] for z in order)
    else:
     body=''.join(p.strip() for _,p in a['parts'])
     assert len(body)>1500 and body not in texts,(title,len(body))
     texts.add(body);sizes.append(len(body))
     prose=''.join(f'<section><h2>{e(head)}</h2><p>{e(p)}</p></section>' for head,p in a['parts'])
     html+=f'''<article><div class="hero"><div class="wrap feature"><div><div class="meta"><a href="../">{e(brand)}</a> · 2 min read</div>
<h1>{e(a['title'])}</h1><a class="textlink" href="../#tool">Open the {action.lower()} →</a></div><div class="citypic" role="img" aria-label="{CITY[city]}"></div></div></div>
<div class="prose">{prose}<div class="handoff"><a href="../">← Back to {e(brand)} home</a><a href="../{articlepath(d['articles'][(idx+1)%3])}">Next article →</a></div></div></article>'''
    sources=''.join(external(u,e(l)+' ↗') for l,u in rec['sources'])
    disclaimer='Examples use illustrative amounts in a single currency. Check the final quote in your account. Export your edits before leaving.' if sheet else 'Photos can show visible details. They cannot establish authenticity or durability. Save your notes before leaving.'
    html+=f'''<section id="sources" class="wrap refs"><p>Independent commentary on {e(name)}. {disclaimer}</p><div class="source"><b>Reference material</b>{sources}</div></section>'''
    if not home:html+=cards(d,back,idx,brand)
    popup=dialog("menu","Explore",'<div class="quick">'+nav+'</div><h3>Categories on Litbuy</h3><div class="twocol">'+cats()+'</div>')
    html+=f'''</main><footer><div class="wrap foot">{logo}<nav class="flex" aria-label="Resources">
<a href="{back}../{slug(name,False)}/">Buying guide</a><a href="{back}../{slug(name,True)}/">Original worksheet</a>
<a href="{cross}">{alt}</a><a href="{back}../">All platforms</a></nav></div></footer>
<nav class="dock" aria-label="Mobile"><a href="{back}">{icon("home")}Home</a><a href="{back}#tool">{icon("sheet" if sheet else "check")}{'Planner' if sheet else 'Review'}</a>
<a href="{back}#articles">{icon("book")}Articles</a><button data-open>{icon("grid")}Categories</button></nav>{popup}</body></html>'''
    write(folder/trail/'index.html',html)
   write(folder/'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f' <url><loc>{u}</loc></url>\n' for u in siteurls)+'</urlset>\n')
 assert len(texts)==198 and len(designs)==66 and len(set(urls))==264
 print('66 cover/layout combinations. 198 unique articles, body characters',min(sizes),max(sizes))
 return urls

