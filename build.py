#!/usr/bin/env python3
"""eatmap本体 (~/where-to-eat/akihabara/index.html) を型にして、とんかつ＆ラーメン7軒のページを作る。
CSS/JS/ヘッダー/ヒーロー/チップ/地図背景/カード構造は本体のものをそのまま使い、中身だけ差し替える。"""
import re,json,math,sys,urllib.parse as up,pathlib
sys.path.insert(0,'/Users/yuki/akiba-where-to-eat/engine')
import mapbg
R=pathlib.Path(__file__).parent
SRC=pathlib.Path('/Users/yuki/where-to-eat/akihabara/index.html').read_text(encoding='utf-8')
URL='https://yukitchy.github.io/akiba-tonkatsu-ramen/'
TB='https://tabelog.com/tokyo/'
CLOCK='<svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 4.5V8l2.5 1.8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
WALK='<svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><circle cx="9.6" cy="2.4" r="1.7" fill="currentColor"/><path d="M6 7.9 8.8 5.8 11.6 7.7M8.8 5.8 7.8 9.6M7.8 9.6 10.6 12 10.2 15M7.8 9.6 5.8 12.4 3.6 14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PIN_SVG='<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>'
MENU_SVG='<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="5" y="3.5" width="14" height="17" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 8.5h6M9 12h6M9 15.5h4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
ALL=[0,1,2,3,4,5,6]
# k=チップ名 / hours は本体 OPEN と同じ形式 / photos=(ファイル,ラベル)
P=[
 dict(id='wakou',tg='Cutlet sets',k='tonkatsu',en='WAKOU YODOBASHI AKIBA',short='Wakou',genre='Tonkatsu set meals',jp='とんかつ和幸 ヨドバシAkiba店',addr='東京都千代田区神田花岡町1-1 ヨドバシAkiba 8F',tb='A1310/A131001/13268426',
  lat=35.698519968707636,lng=139.77456216455334,walk=1,hrs=[dict(d=ALL,o='11:00',c='23:00')],
  note='Pork cutlet set meals on the 8th floor of Yodobashi Akiba, right by the station. Reviewers say the rice, miso soup and shredded cabbage are free to refill. Cards and QR payments accepted.',
  ph=[('wakou-1','Dish'),('wakou-2','Dish'),('wakou-3','Dish')]),
 dict(id='suzuya',tg='Cutlet chazuke',k='tonkatsu',en='SUZUYA AKIHABARA',short='Suzuya',genre='Tonkatsu chazuke',jp='すずや 秋葉原店',addr='東京都千代田区外神田4-14-1 秋葉原UDXビル 3F',tb='A1310/A131001/13021934',
  lat=35.700811637900244,lng=139.77284148341596,walk=2,hrs=[dict(d=ALL,o='11:00',c='22:00')],
  note='A pork cutlet shop open since 1954, on the 3rd floor of Akihabara UDX. The house dish is tonkatsu chazuke: cutlet with tea poured over it. Reviewers say rice, cabbage, miso soup and pickles can be refilled. Cards accepted, no QR payments.',
  ph=[('suzuya-1','Dish'),('suzuya-2','Dish'),('suzuya-3','Dish')]),
 dict(id='katsuya',tg='Budget cutlet',k='tonkatsu',en='KATSUYA AKIHABARA',short='Katsuya',genre='Budget pork cutlet',jp='かつや 秋葉原店',addr='東京都千代田区外神田1-4-11',tb='A1310/A131001/13121439',
  lat=35.6985492187064,lng=139.77075468455632,walk=3,hrs=[dict(d=ALL,o='07:00',c='23:00')],
  note='A cheap cutlet chain with about 20 seats, open from early morning to late night. You order at a touch-panel ticket machine that takes cards and QR payments.',
  ph=[('katsuya-1','Dish'),('katsuya-2','Dish'),('katsuya-3','Dish')]),
 dict(id='jangara',k='ramen',en='KYUSHU JANGARA AKIHABARA',short='Jangara',genre='Tonkotsu ramen',jp='九州じゃんがららあめん 秋葉原本店',addr='東京都千代田区外神田3-11-6',tb='A1310/A131001/13000344',
  lat=35.70079003789958,lng=139.77068818341723,walk=3,hrs=[dict(d=ALL,o='11:00',c='22:00')],
  note='Rich pork-bone ramen from Kyushu. Open every day.',
  ph=[('jangara-3','Dish'),('jangara-1','Dish'),('jangara-2','Outside')]),
 dict(id='ifu',k='ramen',en='IFU AKIHABARA',short='IFU',genre='Miso ramen',jp='威風 秋葉原店',addr='東京都千代田区神田佐久間町1-20',tb='A1310/A131001/13011834',
  lat=35.69768003790298,lng=139.77516408338266,walk=4,hrs=[dict(d=ALL,o='08:00',c='31:00')],
  note='Miso ramen specialist, open almost around the clock. The ticket machine has an English mode. Large noodles are free.',
  ph=[('ifu-1','Dish'),('ifu-2','Outside'),('ifu-3','Inside')]),
 dict(id='tanaka',k='ramen',en='TANAKA SOBA AKIHABARA',short='Tanaka Soba',genre='Chuka soba',jp='田中そば店 秋葉原店',addr='東京都千代田区外神田3-8-3 第1針谷ビル 1F',tb='A1311/A131101/13137336',
  lat=35.70235238870396,lng=139.77067340459482,walk=5,hrs=[dict(d=ALL,o='11:00',c='21:00')],
  note='Chuka soba in a clear, light pork broth, on the Suehirocho side of Akihabara. Open every day.',
  ph=[('tanaka-1','Dish'),('tanaka-2','Outside'),('tanaka-3','Inside')]),
 dict(id='kikanbo',tg='Spicy miso',k='ramen',en='KIKANBO KANDA HONTEN',short='Kikanbo',genre='Spicy miso ramen',jp='カラシビ味噌らー麺 鬼金棒 神田本店',addr='東京都千代田区鍛冶町2-10-9',tb='A1310/A131002/13097205',
  lat=35.69370647871,lng=139.77241424450625,walk=2,hrs=[dict(d=[1,2,3,4,5,6],o='11:00',c='21:30'),dict(d=[0],o='11:00',c='16:00')],
  note='Red miso broth with chili and Sichuan pepper. You can ask for it milder. It is a 2-minute walk from Kanda Station, one stop from Akihabara on the JR line.',
  ph=[('kikanbo-1','Dish'),('kikanbo-2','Outside'),('kikanbo-3','Inside')]),
]
HRS_TXT={'wakou':'11:00 to 23:00, last order 22:00','suzuya':'11:00 to 22:00, last order 21:30','katsuya':'07:00 to 23:00','jangara':'11:00 to 22:00, last order 21:45',
 'ifu':'08:00 to 07:00 (next morning)','tanaka':'11:00 to 21:00','kikanbo':'Mon to Sat and holidays 11:00 to 21:30, Sunday 11:00 to 16:00'}
N=len(P); NT=sum(1 for s in P if s['k']=='tonkatsu'); NR=N-NT
t=SRC
# ---- head / パス
t=t.replace('<title>Where to eat in Akihabara | EAT MAP</title>','<title>Tonkatsu and ramen in Akihabara | EAT MAP</title>')
DESC=f'{NT} tonkatsu and {NR} ramen places in Akihabara that are open at 14:00 on a Thursday, with hours, a sketch map and the Japanese name to show at the door.'
t=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{DESC}">',t,1)
t=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="Tonkatsu and ramen in Akihabara">',t,1)
t=re.sub(r'<meta property="og:description" content="[^"]*">',f'<meta property="og:description" content="{DESC}"><meta property="og:url" content="{URL}"><meta property="og:type" content="website">',t,1)
t=t.replace('https://yukitchy.github.io/where-to-eat/akihabara/og.png',URL+'og.jpg')
t=t.replace('<meta name="twitter:card" content="summary_large_image">','<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="'+URL+'og.jpg">')
t=t.replace('../brand/','brand/').replace('../loading/','https://yukitchy.github.io/where-to-eat/loading/')
t=re.sub(r'href="\.\./([a-z-]+)/"',r'href="https://yukitchy.github.io/where-to-eat/\1/"',t)
t=t.replace('<a class="lg" href="../"','<a class="lg" href="https://yukitchy.github.io/where-to-eat/akihabara/"')
# ---- ここから本文差し替え: ヒーロー〜カード末尾(.know の手前)
a=t.index('<div class="col" style="padding:0"><div class="hero mos">'); b=t.index('<div class="know">')
old=t[a:b]
by={s['id']:i for i,s in enumerate(P,1)}
hero=''.join(f'<a href="#p{by[i]}" aria-label="Go to this place"><img src="img/{f}.jpg" alt="" referrerpolicy="no-referrer"></a>' for i,f in [('suzuya','suzuya-1'),('kikanbo','kikanbo-1'),('tanaka','tanaka-1')])
head=f'<div class="col" style="padding:0"><div class="hero mos">{hero}<div class="vt">秋葉原</div></div>\n<div class="hb"><span>{NT} tonkatsu</span><b>{NR} ramen</b></div></div>\n'
chip=lambda k,ic,lab,n:f'<button type="button" data-mood="{k}" aria-pressed="false"><img src="brand/mood/{ic}.png" alt="" width="44" height="30">{lab}<small>{n}</small></button>'
mood=f'<div class="col mood"><p class="mt">I feel like</p><div class="chips" role="group" aria-label="Pick what you feel like eating">{chip("tonkatsu","meat","Tonkatsu",NT)}{chip("ramen","noodle","Ramen",NR)}</div><p class="mn" id="mn" hidden></p></div>'
# 地図: 本体のSVGから背景だけ残してピンと引き出し線を入れ替える
svg=re.search(r'<svg id="map".*?</svg>',old,flags=re.S).group(0)
svg=re.sub(r'<a class="pin".*?</a>','',svg,flags=re.S)
svg=re.sub(r'<g data-k="[^"]*">.*?</g>','',svg,flags=re.S)
f,sc=mapbg.affine(23130.85,-3232681.39,-32262.40,1151948.68)
pin=[list(f(s['lat'],s['lng'])) for s in P]
for _ in range(60):
    for i in range(len(pin)):
        for j in range(i):
            dx,dy=pin[i][0]-pin[j][0],pin[i][1]-pin[j][1]; d=math.hypot(dx,dy) or .1
            if d<36: m=(36-d)/2; pin[i][0]+=dx/d*m; pin[i][1]+=dy/d*m; pin[j][0]-=dx/d*m; pin[j][1]-=dy/d*m
pins=''
for i,(s,(x,y)) in enumerate(zip(P,pin),1):
    x,y=round(x),round(y); fill='#121212' if s['k']=='tonkatsu' else '#1B8A3F'
    w=round(len(s['short'])*8.4+20); lx=min(max(x-w//2,4),596-w); ly=y-42 if y>50 else y+14
    pins+=f'<a class="pin" href="#p{i}" data-n="{i}" data-k="{s["k"]}"><circle cx="{x}" cy="{y}" r="16" fill="{fill}" stroke="#fff" stroke-width="3"/><text x="{x}" y="{y+6}" text-anchor="middle" font-size="16" font-weight="900" fill="#fff">{i}</text><g class="lbl"><rect x="{lx}" y="{ly}" width="{w}" height="28" fill="#121212"/><text x="{lx+w//2}" y="{ly+19}" text-anchor="middle" font-size="14" font-weight="800" fill="#fff">{s["short"]}</text></g></a>'
assert '<g class="bgl"' in svg
svg=svg.replace('<g class="bgl"',pins+'<g class="bgl"',1)
svg=re.sub(r'aria-label="[^"]*"',f'aria-label="Simple sketch map of the {N} places"',svg,1)
q=up.quote
def tile(i,s,c): return f'<a class="tile {c}" href="#p{i}" data-id="{s["id"]}" data-k="{s["k"]}"><img src="img/{s["ph"][0][0]}.jpg" alt="" loading="lazy"><b class="no">{i:02d}</b><span class="tt">{s.get("tg",s["genre"])}</span><span class="tn">{s["en"].split(" ")[0]}</span></a>'
def card(i,s,c):
    im=''.join(f'<img src="img/{f}.jpg" alt="" loading="{"eager" if k==0 else "lazy"}" referrerpolicy="no-referrer" draggable="false" data-l="{l}">' for k,(f,l) in enumerate(s['ph']))
    act=f'<div class="photo-actions"><a class="icon-btn menu-btn" href="{TB}{s["tb"]}/dtlmenu/" rel="noopener" aria-label="Menu on Tabelog" title="Menu">{MENU_SVG}</a><a class="icon-btn maps-btn" href="https://www.google.com/maps/search/?api=1&amp;query={q(s["jp"]+" "+s["addr"].replace("東京都千代田区",""))}" aria-label="Google Maps" title="Google Maps">{PIN_SVG}</a></div>'
    return f'''<article class="card {c}" id="p{i}" data-id="{s["id"]}" data-k="{s["k"]}">
<div class="hd"><span class="big">{i:02d}</span><div><span class="genre">{s["genre"]}</span><h3>{s["en"]}</h3></div></div>
<div class="car"><div class="trk">{im}</div><button type="button" class="cb pv" aria-label="Previous photo">&lsaquo;</button><button type="button" class="cb nx" aria-label="Next photo">&rsaquo;</button><span class="cn"><b>{s["ph"][0][1]}</b> 1/{len(s["ph"])}</span>{act}</div>
<p class="jp" lang="ja">{s["jp"]}</p>
<p class="tx">{s["note"]}</p>
<p class="strip" data-id="{s["id"]}"><span class="hr">{CLOCK}<b class="today">{HRS_TXT[s["id"]]}</b></span><span class="wk">{WALK}{s["walk"]} min walk</span></p>
</article>'''
cl=lambda s:'' if s['k']=='tonkatsu' else 'r'
tiles={k:''.join(tile(i,s,cl(s)) for i,s in enumerate(P,1) if s['k']==k) for k in('tonkatsu','ramen')}
sec=lambda k,name,rng,gp,r:f'<section><div class="bar {r}"><h2>{name}</h2><span>{rng}</span></div><p class="gp">{gp}</p><div class="wall w2">{tiles[k]}</div></section>'
body=head+mood+f'''<div class="col"><div class="maphd"><h2 class="map">The map</h2><span class="nowmini"><span>Open now</span><button class="sw" id="sw" role="switch" aria-checked="false" aria-label="Show only places open now"></button></span></div><p class="gp">Tap a pin to see the name, tap again to jump to the place.</p><p class="nowlist off" id="nowlist"></p>{svg}
<div class="lg"><span><i class=""></i>1-{NT} Tonkatsu, all near the station</span><span><i class="r"></i>{NT+1}-{N} Ramen</span></div>
'''+sec('tonkatsu','TONKATSU',f'1-{NT}','Pork cutlets, fried to order. All three are within 3 minutes on foot of Akihabara Station.','')+sec('ramen','RAMEN',f'{NT+1}-{N}','Four ramen shops, each a different style. The last one is one stop away.','r')
body+=f'<div class="bar "><h2>TONKATSU</h2><span>1-{NT}</span></div>'+''.join(card(i,s,cl(s)) for i,s in enumerate(P,1) if s['k']=='tonkatsu')
body+=f'<div class="bar r"><h2>RAMEN</h2><span>{NT+1}-{N}</span></div>'+''.join(card(i,s,cl(s)) for i,s in enumerate(P,1) if s['k']=='ramen')+'</div>\n'
t=t[:a]+body+t[b:]
# ---- Good to know / credits
know=('<div class="know"><div class="col"><h2>Good to know</h2><ul>'
 '<li>Checked for Thursday 3 December 2026. Every place here is open at 14:00 and keeps serving through the afternoon.</li>'
 '<li>Marugo, a famous tonkatsu shop in Akihabara, takes its last order at 14:00 on Thursdays, so we left it off. Fukuyoshi and Yamaichi close at 14:00 and 13:30.</li>'
 '<li>Hours can change. Tap the pin icon on a photo to open the place in Google Maps and check before you go.</li>'
 '<li>Suzuya does not take QR payments. Wakou and Katsuya take cards and QR payments.</li>'
 '</ul></div></div>\n'
 '<details class="crd"><summary>Photo credits and sources</summary><p class="cr">Tonkatsu photos (Wakou, Suzuya, Katsuya): Tabelog, posted by users and the shops; they show the kind of dish, and the menu may differ. Ramen photos: Google Maps, posted by users. Hours, addresses and payment checked on Tabelog on 2026-12-03; ramen hours also from Google Maps. The map is a simple sketch, not to scale.</p></details>\n')
a=t.index('<div class="know">'); b=t.index('<script>',a)
t=t[:a]+know+t[b:]
# ---- OPEN / SHORT / ピン写真
OPEN={s['id']:s['hrs'] for s in P}; SHORT={s['id']:s['short'] for s in P}
t,n=re.subn(r'const OPEN=.*?;const SHORT=\{.*?\};\n',lambda m:'const OPEN='+json.dumps(OPEN)+';const SHORT='+json.dumps(SHORT,ensure_ascii=False)+';\n',t,count=1,flags=re.S); assert n==1
PH={str(i):f'img/{s["ph"][0][0]}.jpg' for i,s in enumerate(P,1)}
t,n=re.subn(r'window\.__PH=\{.*?\};\n',lambda m:'window.__PH='+json.dumps(PH)+';\n',t,count=1,flags=re.S); assert n==1
(R/'index.html').write_text(t,encoding='utf-8'); print('ok',len(t))
