import json,os,urllib.request,datetime,re
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'kison-chart'})
    return json.load(urllib.request.urlopen(req,timeout=30))
# AI tokens from gist
gist=get('https://api.github.com/gists/5aee465ef8f51bcddc0bbed07ff52ed4')
content=list(gist['files'].values())[0]['content']
def num(label):
    m=re.search(label+r'\.+([\d.]+)([KM]?)',content)
    if not m: return 0
    v=float(m.group(1)); return v*(1000 if m.group(2)=='K' else 1000000 if m.group(2)=='M' else 1)
total=num('Tokens in')+num('Tokens out')
today=datetime.date.today().isoformat()
hist=[]
if os.path.exists('history.json'): hist=json.load(open('history.json'))
hist=[h for h in hist if h['date']!=today]+[{'date':today,'tokens':total}]
hist=sorted(hist,key=lambda h:h['date'])[-30:]
json.dump(hist,open('history.json','w'),indent=1)
# trend svg
W,H=720,260; pad=46
vals=[h['tokens']/1000 for h in hist]; mx=max(vals+[1])*1.15
pts=[]
for i,v in enumerate(vals):
    x=pad+(W-2*pad)*(i/(len(vals)-1) if len(vals)>1 else 0.5)
    y=H-40-(H-90)*v/mx; pts.append((x,y))
line=' '.join(f'{x:.0f},{y:.0f}' for x,y in pts)
area=f'{pad},{H-40} '+line+f' {pts[-1][0]:.0f},{H-40}'
dots=''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="#F5C542"/>' for x,y in pts)
labels=''.join(f'<text x="{x:.0f}" y="{H-16}" fill="#8B93A7" font-size="12" text-anchor="middle">{h["date"][5:]}</text>' for (x,y),h in zip(pts,hist))
svg=f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<rect width="{W}" height="{H}" rx="16" fill="#0B1026"/>
<text x="{pad}" y="36" fill="#F5C542" font-size="19" font-weight="700" font-family="Segoe UI,Arial">AI Tokens · Last 7 Days (rolling)</text>
<text x="{W-pad}" y="36" fill="#D6DEEB" font-size="17" font-weight="700" text-anchor="end" font-family="Segoe UI,Arial">{vals[-1]:.1f}K</text>
<polygon points="{area}" fill="#F5C542" fill-opacity="0.16"/>
<polyline points="{line}" fill="none" stroke="#F5C542" stroke-width="3" stroke-linejoin="round"/>
{dots}{labels}</svg>'''
open('ai-trend.svg','w').write(svg)
# languages donut
repos=get('https://api.github.com/users/Nanyangvibecoding/repos?per_page=100')
langs={}
for r in repos:
    if r['fork']: continue
    for k,v in get(r['languages_url']).items(): langs[k]=langs.get(k,0)+v
tot=sum(langs.values()) or 1
items=sorted(langs.items(),key=lambda x:-x[1])[:5]
colors=['#E4572E','#F5C542','#478CBF','#7BD88F','#B18CFF']
import math
cx,cy,R,r=150,140,95,58; a=-math.pi/2; paths=''; legend=''
for i,(k,v) in enumerate(items):
    frac=v/tot; a2=a+frac*2*math.pi; large=1 if frac>0.5 else 0
    x1,y1=cx+R*math.cos(a),cy+R*math.sin(a); x2,y2=cx+R*math.cos(a2),cy+R*math.sin(a2)
    x3,y3=cx+r*math.cos(a2),cy+r*math.sin(a2); x4,y4=cx+r*math.cos(a),cy+r*math.sin(a)
    if frac>0.999: paths+=f'<circle cx="{cx}" cy="{cy}" r="{(R+r)/2}" fill="none" stroke="{colors[i]}" stroke-width="{R-r}"/>'
    else: paths+=f'<path d="M{x1:.1f},{y1:.1f} A{R},{R} 0 {large} 1 {x2:.1f},{y2:.1f} L{x3:.1f},{y3:.1f} A{r},{r} 0 {large} 0 {x4:.1f},{y4:.1f} Z" fill="{colors[i]}"/>'
    legend+=f'<rect x="300" y="{78+i*36}" width="14" height="14" rx="3" fill="{colors[i]}"/><text x="324" y="{90+i*36}" fill="#D6DEEB" font-size="16" font-family="Segoe UI,Arial">{k} {frac*100:.1f}%</text>'
    a=a2
svg2=f'''<svg width="560" height="280" viewBox="0 0 560 280" xmlns="http://www.w3.org/2000/svg">
<rect width="560" height="280" rx="16" fill="#0B1026"/>
<text x="36" y="40" fill="#F5C542" font-size="19" font-weight="700" font-family="Segoe UI,Arial">Languages</text>
{paths}{legend}</svg>'''
open('languages.svg','w').write(svg2)
print(hist,items)
