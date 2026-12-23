import base64, datetime as dt, json, os, sys, urllib.parse, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'
BG, BORDER, ACC, FG, MUTED = '#10151e','#343b3f','#dafa00','#e6edf3','#9ba6b2'
TODAY = dt.datetime.now(dt.timezone.utc).date()

def txt(x,y,value,size=13,color=FG,anchor='start',weight='normal'):
    # Drop control characters invalid in XML, escape arbitrary API strings.
    value=''.join(c for c in str(value) if ord(c)>=32 or c in '\n\t')
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{escape(value)}</text>'

def card(name,h,body,w=500):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, sans-serif"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="5" fill="{BG}" stroke="{BORDER}"/>{body}</svg>\n'
    p=ASSETS/name; p.parent.mkdir(parents=True,exist_ok=True); tmp=p.with_suffix('.tmp'); tmp.write_text(svg,encoding='utf8'); tmp.replace(p)

def pending(name,title,message,w=500):
    if not (ASSETS/name).exists(): card(name,85,txt(18,29,title,16,ACC,weight='bold')+txt(18,56,message,13,MUTED),w)

def api(url,token=None,data=None,headers=None):
    h={'User-Agent':'chuly-profile','Accept':'application/json'}
    if token: h['Authorization']='Bearer '+token
    if headers: h.update(headers)
    req=urllib.request.Request(url,data=data,headers=h)
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)

def short(s,n): return s if len(s)<=n else s[:n-1]+'…'

def render_repos(login,profile,repos):
    # Never publish private repository metadata, even if the API response changes.
    repos=[r for r in repos if r.get('private') is False and r.get('visibility','public')=='public']
    body=txt(18,29,login+' / GitHub statistics',17,ACC,weight='bold')
    metrics=[('Public repositories',profile['public_repos']),('Stars across public repositories',sum(r['stargazers_count'] for r in repos)),('Followers',profile['followers']),('Forks across public repositories',sum(r['forks_count'] for r in repos))]
    for i,(label,v) in enumerate(metrics): body+=txt(18,57+i*23,label,13,MUTED)+txt(482,57+i*23,v,15,FG,'end','bold')
    card('github-stats.svg',158,body)
    featured=sorted((r for r in repos if not r['fork'] and not r['archived'] and r['name'].lower()!=login.lower()),key=lambda r:(r['stargazers_count'],r['pushed_at'] or ''),reverse=True)[:2]
    preferred=[n.strip().casefold() for n in os.environ.get('FEATURED_REPOS','').split(',') if n.strip()]
    if preferred:
        public_by_name={r['name'].casefold():r for r in repos if not r['archived'] and r['name'].casefold()!=login.casefold()}
        chosen=[public_by_name[n] for n in dict.fromkeys(preferred) if n in public_by_name]
        featured=(chosen+[r for r in featured if r not in chosen])[:2]
    body=txt(18,29,'Featured projects',16,ACC,weight='bold')
    for i,r in enumerate(featured):
        y=55+i*63
        body+=txt(18,y,short(r['name'],37),15,FG,weight='bold')+txt(482,y,'★ '+str(r['stargazers_count']),13,ACC,'end')+txt(18,y+19,short(r['description'] or 'Public repository',62),12,MUTED)+txt(18,y+36,r.get('language') or 'Open source',11,ACC)
    if not featured: body+=txt(18,55,'No eligible public projects yet.',13,MUTED)
    card('github-projects.svg',max(85,47+63*len(featured)),body)

def streaks(counts,today):
    best=run=0; prev=None
    for d,n in sorted(counts.items()):
        if prev is not None and d-prev!=dt.timedelta(days=1): run=0
        run=run+1 if n else 0; best=max(best,run); prev=d
    end=today if counts.get(today,0) else today-dt.timedelta(days=1); current=0
    while counts.get(end,0)>0: current+=1; end-=dt.timedelta(days=1)
    return current,best

def render_calendar(calendar,today=TODAY):
    counts={dt.date.fromisoformat(d['date']):d['contributionCount'] for w in calendar['weeks'] for d in w['contributionDays'] if dt.date.fromisoformat(d['date'])<=today}
    current,best=streaks(counts,today)
    body=txt(18,25,'Contribution streak / last year',15,ACC,weight='bold')
    for x,label,v in [(85,'Contributions',sum(counts.values())),(250,'Current streak',current),(415,'Longest streak',best)]:
        body+=txt(x,59,v,24,ACC if x==250 else FG,'middle','bold')+txt(x,83,label,12,MUTED,'middle')
    card('github-streak.svg',100,body)
    body=txt(16,23,'CONTRIBUTION LOG / LAST YEAR',12,ACC)+txt(884,23,'AGGREGATE ACTIVITY ONLY',10,MUTED,'end')
    palette=['#202830','#394821','#627b23','#9ab51b','#dafa00']; max_count=max(counts.values(),default=0)
    weeks=calendar['weeks']; step=min(16,868/max(1,len(weeks))); size=step-3
    active=[]
    for i,w in enumerate(weeks):
        for d in w['contributionDays']:
            date=dt.date.fromisoformat(d['date']); n=counts.get(date)
            if n is None: continue
            y=(date.weekday()+1)%7; x=16+i*step; yy=35+y*16
            level=0 if not n else min(4,1+int(3*n/max(1,max_count)))
            body+=f'<rect x="{x:.2f}" y="{yy}" width="{size:.2f}" height="13" rx="1" fill="{palette[level]}"/>'
            if n: active.append((x+size/2,yy+6.5))
    # Decorative animation follows the real calendar, never fabricates contributions.
    if active:
        a=active[0]; b=active[-1]; points=[a]+[(x,y) for x,y in active[1:]][-24:] if len(active)>1 else [a,(a[0]+.01,a[1])]
        path='M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in points)
        body+=f'<path d="{path}" fill="none" stroke="#8a974d" stroke-width="1" stroke-dasharray="2 4" opacity=".65"/><g transform="translate({a[0]:.2f} {a[1]:.2f})"><path d="M0 0L7 -4A8 8 0 1 0 7 4Z" fill="{ACC}"><animateMotion path="M0 0 '+ ' '.join(f'L{x-a[0]:.2f} {y-a[1]:.2f}' for x,y in points[1:])+'" dur="18s" repeatCount="indefinite"/></path></g>'
    body+=txt(16,164,'Updated '+today.isoformat(),11,MUTED)+txt(884,164,'Less  ▪ ▪ ▪  More',11,MUTED,'end')
    card('github-activity.svg',178,body,900)

def render_spotify(items):
    body=txt(18,28,'SPOTIFY / RECENTLY PLAYED',15,ACC,weight='bold')
    tracks=[i['track'] for i in items[:5] if i.get('track')]
    for i,tr in enumerate(tracks):
        y=55+i*40; body+=txt(18,y,short(tr['name'],65),14,FG,weight='bold')+txt(18,y+17,short(', '.join(a['name'] for a in tr['artists']),85),12,MUTED)
    if not tracks: body+=txt(18,55,'No recent tracks returned.',13,MUTED)
    card('spotify.svg',max(85,49+40*len(tracks)),body,760)

def init():
    for name,title in [('github-stats.svg','GitHub statistics'),('github-streak.svg','Contribution streak'),('github-projects.svg','Featured projects')]: pending(name,title,'Waiting for the first successful GitHub update.')
    pending('github-activity.svg','Contribution log','Waiting for real contribution data.',900)
    pending('spotify.svg','Spotify / Recently played','Optional: connect Spotify using repository secrets.',760)

def main():
    init()
    if '--init' in sys.argv: return
    login=os.environ['GITHUB_REPOSITORY_OWNER']; token=os.environ.get('GH_TOKEN'); errors=[]
    base='https://api.github.com'; user=urllib.parse.quote(login,safe='')
    try:
        profile=api(f'{base}/users/{user}',token); repos=[]
        for p in range(1,1001):
            page=api(f'{base}/users/{user}/repos?type=owner&per_page=100&page={p}',token)
            repos.extend(page)
            if len(page)<100: break
        render_repos(login,profile,repos)
    except Exception as e: errors.append('Repository API: '+type(e).__name__)
    try:
        query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
        res=api(base+'/graphql',os.environ.get('PROFILE_TOKEN') or token,json.dumps({'query':query,'variables':{'login':login}}).encode(),{'Content-Type':'application/json'})
        if res.get('errors'): raise RuntimeError('GraphQL returned errors')
        render_calendar(res['data']['user']['contributionsCollection']['contributionCalendar'])
    except Exception as e: errors.append('Contribution API: '+type(e).__name__+' (check token access; see installation guide)')
    cid,secret,refresh=(os.environ.get(k) for k in ['SPOTIFY_CLIENT_ID','SPOTIFY_CLIENT_SECRET','SPOTIFY_REFRESH_TOKEN'])
    if all((cid,secret,refresh)):
        try:
            auth=base64.b64encode(f'{cid}:{secret}'.encode()).decode()
            access=api('https://accounts.spotify.com/api/token',data=urllib.parse.urlencode({'grant_type':'refresh_token','refresh_token':refresh}).encode(),headers={'Authorization':'Basic '+auth,'Content-Type':'application/x-www-form-urlencoded'})['access_token']
            render_spotify(api('https://api.spotify.com/v1/me/player/recently-played?limit=5',access)['items'])
        except Exception as e: errors.append('Spotify API: '+type(e).__name__)
    for e in errors: print('::warning::'+e)
    if errors: return 1
    return 0

if __name__=='__main__': sys.exit(main())
