from pathlib import Path
import os,json,math,random,datetime as dt,urllib.request,base64,io,re,html
from PIL import Image,ImageOps
from fontTools.ttLib import TTFont
from fontTools import subset
P=Path(__file__).parent; OUT=P/'cards'; OUT.mkdir(exist_ok=True); U='Sadikjamadar83'; STATIC=os.getenv('STATIC')=='1'; C=['#FF8A3D','#FFD45C','#8FD694','#FF9EB1']; HEAT=['#1C1E22','#2E4429','#4C7A38','#8FD694','#FFD45C','#FF8A3D']; today=dt.date.today(); rng=random.Random(83)
def request(url, data=None):
 return urllib.request.urlopen(urllib.request.Request(url,data=data,headers={'User-Agent':'profile-render','Authorization':'Bearer '+os.environ['GITHUB_TOKEN']} if data else {'User-Agent':'profile-render'}),timeout=15).read()
q='''query($u:String!){user(login:$u){createdAt followers{totalCount} repositories(first:100,ownerAffiliations:OWNER,isFork:false){totalCount nodes{stargazerCount languages(first:20){edges{size node{name}}}}} repositoriesContributedTo{totalCount} contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
try:
 d=json.loads(request('https://api.github.com/graphql',json.dumps({'query':q,'variables':{'u':U}}).encode()))['data']['user']; cc=d['contributionsCollection']; cal=cc['contributionCalendar']; weeks=cal['weeks']; langs={}; repos=d['repositories'];
 for r in repos['nodes']:
  for e in r['languages']['edges']: langs[e['node']['name']]=langs.get(e['node']['name'],0)+e['size']
 vals=[cc['totalCommitContributions'],sum(r['stargazerCount'] for r in repos['nodes']),cc['totalPullRequestContributions'],repos['totalCount'],d['followers']['totalCount'],cc['totalIssueContributions'],(today-dt.date.fromisoformat(d['createdAt'][:10])).days//365]; total=cal['totalContributions']; source='LIVE · public API scope · first 100 repos'
except Exception:
 weeks=[{'contributionDays':[{'date':str(today-dt.timedelta(days=370-i*7-j)),'contributionCount':rng.choice([0,0,1,2,4,8])} for j in range(7)]} for i in range(53)]; vals=[128,12,18,5,9,7,2]; langs={'Python':70,'HTML':15,'SQL':10,'Other':5}; total=sum(x['contributionCount'] for w in weeks for x in w['contributionDays']); source='SAMPLE DATA · live API unavailable'
try: photo=Image.open(io.BytesIO(request('https://avatars.githubusercontent.com/'+U))) if os.getenv('GITHUB_TOKEN') else Image.open(P/'avatar.png')
except Exception: photo=Image.open(P/'avatar.png')
photo=ImageOps.fit(photo.convert('RGB'),(360,360),centering=(.5,.38)); buf=io.BytesIO();photo.save(buf,'JPEG',quality=88); avatar=base64.b64encode(buf.getvalue()).decode()
fonts={}; paths={}; fallback=Path('/usr/share/fonts/truetype/dejavu')
for k,package,file,fb in [('500','bricolage-grotesque','bricolage-grotesque-latin-500-normal.woff','DejaVuSans.ttf'),('700','bricolage-grotesque','bricolage-grotesque-latin-700-normal.woff','DejaVuSans-Bold.ttf'),('800','bricolage-grotesque','bricolage-grotesque-latin-800-normal.woff','DejaVuSans-Bold.ttf'),('mono','fragment-mono','fragment-mono-latin-400-normal.woff','DejaVuSansMono.ttf')]:
 p=P.parent/'node_modules'/'@fontsource'/package/'files'/file; paths[k]=p if p.exists() else fallback/fb; fonts[k]=TTFont(paths[k])
def esc(s):return html.escape(str(s),quote=True)
def width(s,size,k):
 f=fonts[k]; cmap=f.getBestCmap(); return sum(f['hmtx'].metrics[cmap.get(ord(c),'.notdef')][0] for c in str(s))*size/f['head'].unitsPerEm
used={}; parts=[]
def add(s):parts.append(s)
def text(x,y,s,size=24,k='500',color='#F3EEE6',anchor='start',maxw=None):
 s=str(s); used.setdefault(k,set()).update(s); size=min(size,maxw*size/max(1,width(s,size,k))) if maxw else size; add(f'<text x="{x}" y="{y}" font-family="f{k}" font-size="{size:.2f}" fill="{color}" text-anchor="{anchor}">{esc(s)}</text>')
def rect(x,y,w,h,fill='#1C1E22',r=12,extra=''):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>')
def begin(w,h,title,sub=''):
 global parts,used,W,H,T;parts=[];used={};W=w;H=h;T=title;rect(1,1,w-2,h-2,'#0F1012',18,'stroke="#26292E" stroke-width="2"');text(34,52,title,32,'800');
 if sub:text(34,79,sub,15,'mono','#A29C94')
def finish(name):
 css='';
 for k,chars in used.items():
  f=TTFont(paths[k]); o=subset.Options();o.flavor='woff';s=subset.Subsetter(options=o);s.populate(text=''.join(sorted(chars)));s.subset(f);f.flavor='woff';b=io.BytesIO();f.save(b);css+=f'@font-face{{font-family:f{k};src:url(data:font/woff;base64,{base64.b64encode(b.getvalue()).decode()})}}'
 css+='@keyframes pop{0%,8%{opacity:0;transform:translateY(-18px)}20%,85%{opacity:1;transform:translateY(0)}100%{opacity:0}}@keyframes pulse{50%{opacity:.45}}@keyframes spin{to{transform:rotate(360deg)}}@keyframes tile{0%,100%{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}22%,72%{transform:translate(0,0);opacity:1}85%{opacity:0}}@keyframes photo{0%,20%,90%,100%{opacity:0}35%,72%{opacity:1}}.pop{animation:pop 16s infinite;animation-delay:var(--delay,0s)}.pulse{animation:pulse 3s infinite}.tile{animation:tile 14s infinite;transform-box:fill-box;transform-origin:center}.photo{animation:photo 14s infinite}.spin{animation:spin 14s linear infinite;transform-origin:220px 240px}@media(prefers-reduced-motion:reduce){*{animation:none!important}.tile{opacity:0}.photo{opacity:1}}'
 if STATIC: css+='*{animation:none!important}.tile{opacity:0}.photo{opacity:1}'
 (OUT/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(T)}"><style>{css}</style>'+''.join(parts)+'</svg>')
def circle(x,y,r,fill,extra=''):add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>')
def metric(x,y,n,label):text(x,y,n,38,'800',C[0]);text(x,y+25,label,15,'mono','#A29C94')
# Header
begin(1280,470,'PROFILE / 01');add('<defs><clipPath id="avatar"><circle cx="220" cy="240" r="150"/></clipPath><linearGradient id="ring"><stop stop-color="#FF8A3D"/><stop offset=".5" stop-color="#FFD45C"/><stop offset="1" stop-color="#8FD694"/></linearGradient></defs>');circle(220,240,162,'none','stroke="url(#ring)" stroke-width="7" class="spin"');add('<g clip-path="url(#avatar)">');small=photo.resize((24,24));
for j in range(24):
 for i in range(24):
  if (i-11.5)**2+(j-11.5)**2>144:continue
  rgb=small.getpixel((i,j));rect(70+i*12.5,90+j*12.5,13,13,'#%02x%02x%02x'%rgb,0,f'class="tile" style="--dx:{rng.randint(-160,160)}px;--dy:{rng.randint(-140,140)}px;--r:{rng.randint(-180,180)}deg"')
add(f'<image class="photo" x="70" y="90" width="300" height="300" href="data:image/jpeg;base64,{avatar}"/></g>');
for i,w in enumerate(weeks[-52:]):
 a=i*math.tau/52; n=sum(d['contributionCount'] for d in w['contributionDays']); x=220+174*math.cos(a);y=240+174*math.sin(a);xx=220+(179+min(n,20))*math.cos(a);yy=240+(179+min(n,20))*math.sin(a);add(f'<path d="M{x} {y} L{xx} {yy}" stroke="{HEAT[min(5,n//5)]}" stroke-width="4"/>')
text(450,104,'~/github $ whoami',20,'mono',C[2]);text(450,185,'Sadik Jamadar',70,'800',maxw=790);text(450,235,'AI Engineering / Python Development',29,'700',C[0]);text(450,278,'Kolhapur, India · Sanjay Ghodawat University',19,'mono',maxw=780);text(450,311,'Learning: RAG, LLMOps and scalable AI systems',19,'mono','#A29C94',maxw=780)
for i,(n,l) in enumerate(zip([vals[4],vals[1],vals[3],total],['Followers','Stars','Repos','Year contributions'])):metric(450+i*195,382,n,l)
text(450,446,source,14,'mono','#A29C94');finish('header')
begin(1280,490,'About / conversation','online · usually replies in a commit'); chats=[('What do you build?','AI workflows and Python backend systems.'),('Your engineering focus?','LangGraph, MCP, RAG and FastAPI.'),('What is your background?','Aeronautical engineering and big data analytics.'),('What are you learning?','Reliable, scalable production AI systems.')];
for i,(a,b) in enumerate(chats):
 y=100+i*94;rect(34,y,530,38);text(50,y+26,a,20);rect(550,y+42,696,42,C[0]);text(570,y+70,b,20,'700','#0F1012',maxw=650)
finish('about')
begin(1280,390,'Technology stack','Tools and areas of practice'); groups=[['Python','LangGraph','LangChain','Gemini','MCP','RAG','PyTorch','scikit-learn','Pandas','NumPy','XGBoost','LightGBM'],['FastAPI','Flask','Pydantic','SQLAlchemy','PostgreSQL','MySQL','SQL Server','Alembic','HTTPX','PyTest','Uvicorn','Streamlit'],['Git','GitHub','Docker','PySpark','Kafka','Hive','HDFS','MapReduce','Power BI','Excel','Postman','Jupyter']];
for j,g in enumerate(groups):
 text(35,112+j*90,['AI / ML','BACKEND / DATA','ENGINEERING'][j],16,'mono',C[j]);
 for i,s in enumerate(g):
  x=35+i*101;rect(x,124+j*90,95,50,'#24272A');text(x+47,155+j*90,s,15,'700',anchor='middle',maxw=87)
finish('stack')
begin(630,400,'GitHub stats',source);
for i,(n,l) in enumerate(zip(vals[:6],['Commits','Stars','PRs','Repos','Followers','Issues'])):
 x=45+i*95;h=25+math.log1p(n)*27;rect(x,315-h,52,h,C[i%4],3);add(f'<path d="M{x} {315-h} l12 -10 h52 l-12 10z" fill="#F3EEE6" opacity=".65"/>');text(x+26,300-h,n,19,'700',anchor='middle');text(x+26,344,l,12,'mono',anchor='middle')
finish('stats')
begin(630,400,'Most used languages',source); ss=sorted(langs.items(),key=lambda x:-x[1])[:6];den=sum(langs.values()) or 1;offset=0
for i,(l,n) in enumerate(ss):
 pct=n/den;circle(175,215,100,'none',f'stroke="{C[i%4]}" stroke-width="45" stroke-dasharray="{pct*628.32} 628.32" stroke-dashoffset="{-offset*628.32}" transform="rotate(-90 175 215)"');offset+=pct;text(330,132+i*38,f'{l}  {pct:.1%}',18,'mono',C[i%4],maxw=270)
finish('languages')
days=sorted([d for w in weeks for d in w['contributionDays']],key=lambda d:d['date']); runs=[];run=[]
for d in days:
 if d['contributionCount'] and (not run or dt.date.fromisoformat(d['date'])-dt.date.fromisoformat(run[-1]['date'])==dt.timedelta(days=1)):run.append(d)
 else:
  if run:runs.append(run)
  run=[d] if d['contributionCount'] else []
if run:runs.append(run)
long=max(runs,key=len,default=[]);cur=run if run and (today-dt.date.fromisoformat(run[-1]['date'])).days<=1 else []
begin(1280,210,'Contribution streak',source)
for i,(n,l,r) in enumerate([(total,'Year contributions',days),(len(cur),'Current streak',cur),(len(long),'Longest streak',long)]):
 x=45+i*410;metric(x,135,n,l);text(x,190,(r[0]['date']+' to '+r[-1]['date']) if r else 'No active range',14,'mono','#A29C94')
finish('streak')
begin(1280,340,'Contribution Tetris',source);add('<path d="M65 104 H1230" stroke="#FFD45C" stroke-width="3"/>');rect(65,94,36,20,C[1],4,'class="pulse"');
for i,w in enumerate(weeks[-53:]):
 for j,d in enumerate(w['contributionDays']):
  n=d['contributionCount'];rect(65+i*22,125+j*22,19,19,HEAT[min(5,n)],3,f'class="pop" style="--delay:{i*.13}s"')
for j,l in enumerate(['Sun','Mon','Tue','Wed','Thu','Fri','Sat']):text(15,139+j*22,l,11,'mono','#A29C94')
text(65,310,'Less',14,'mono');
for i,c in enumerate(HEAT):rect(125+i*23,295,19,19,c,3)
text(275,310,'More',14,'mono');finish('tetris')
begin(1280,350,'Contribution activity / 60 days',source);last=days[-60:];peak=max([d['contributionCount'] for d in last]+[1]); pts=[(45+i*20,290-d['contributionCount']/peak*175) for i,d in enumerate(last)]; path=' '.join(f'{x},{y}' for x,y in pts);add(f'<polygon points="45,290 {path} {pts[-1][0]},290" fill="#FF8A3D" opacity=".55"/><polyline points="{path}" fill="none" stroke="#FFD45C" stroke-width="4"/>');text(45,330,'Peak: '+str(peak)+' contributions',16,'mono');finish('activity')
begin(1280,300,'Trophy cabinet','Custom milestones · not official GitHub awards · '+source)
for i,(n,l) in enumerate(zip(vals,['Commits','Stars','PRs','Repos','Followers','Issues','Years'])):
 x=105+i*175; c=C[1] if n>=100 else '#B7AD9E' if n>=10 else '#B77B53';add(f'<path d="M{x-35} 110 h70 v32 q0 36 -35 36 q-35 0 -35 -36z M{x-8} 178 h16 v25 h22 v10 h-60 v-10 h22z" fill="{c}"/>');text(x,240,n,26,'800',anchor='middle');text(x,265,l,15,'mono',anchor='middle')
finish('trophies')
begin(1280,180,'GitHub achievements','Achievement data unavailable — no badges claimed');text(35,135,'See the live GitHub achievements page for verified badges.',24);finish('achievements')
begin(1280,230,'Competitive programming','HackerRank achievement supplied · other platform counts unavailable')
for i,l in enumerate(['LeetCode','CodeChef','GeeksforGeeks','HackerRank']):
 x=34+i*306;rect(x,100,294,100,C[i]);text(x+18,140,l,24,'800','#0F1012',maxw=260);text(x+18,175,'SQL (Intermediate)' if l=='HackerRank' else 'Not provided',17,'mono','#0F1012',maxw=260)
finish('coding')
projects=[('ADMIN-USER-AUTH-FASTAPI','Backend authentication','Python / FastAPI'),('fastapi','Backend development','Python / FastAPI'),('Hotel_Booking-EDA','Exploratory data analysis','Python / Pandas'),('POWER-BI','Business intelligence','Power BI')]
for i,(n,d,s) in enumerate(projects):
 begin(630,180,n);rect(15,70,600,95,C[i]);text(34,108,d,25,'700','#0F1012');text(34,143,s,18,'mono','#0F1012');finish('project-'+str(i))
begin(1280,205,'Connect / Let’s collaborate')
for i,(label,detail) in enumerate([('GitHub','github.com/'+U),('LinkedIn','sadik-jamadar-881359289'),('Email','sadikjamadar44@gmail.com')]):
 x=34+i*406;rect(x,76,394,72,'#1C1E22');text(x+16,103,label,19,'700',C[i]);text(x+16,130,detail,17,'mono',maxw=362)
text(35,181,'Thanks for stopping by — let’s build something that scales.',19,'mono');finish('footer')
for i,(label,detail) in enumerate([('GitHub',U),('LinkedIn','Connect'),('Email','Get in touch')]):
 begin(400,100,label);text(34,80,detail,18,'mono',C[i]);finish('link-'+str(i))
