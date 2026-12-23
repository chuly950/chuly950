import os, json, urllib.request, datetime as dt
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)
BG='#10151e'; BORDER='#343b3f'; ACC='#dafa00'; FG='#e6edf3'; MUTED='#8b949e'

def t(x,y,value,size=13,color=FG,anchor='start',weight='normal'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(value))}</text>'

def card(name,height,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="500" height="{height}" viewBox="0 0 500 {height}" font-family="DejaVu Sans,Arial,sans-serif"><rect x="1" y="1" width="498" height="{height-2}" rx="5" fill="{BG}" stroke="{BORDER}"/>{body}</svg>\n'
    (ASSETS/name).write_text(svg,encoding='utf-8')

def waiting():
    for name,title,height in [('github-stats.svg','GitHub statistics',140),('github-streak.svg','Contribution streak',100),('github-projects.svg','Featured projects',110)]:
        card(name,height,t(18,28,title,16,ACC,weight='bold')+t(18,56,'Awaiting first GitHub Actions run',13,MUTED))

if __name__ == '__main__':
    import sys
    if '--placeholder' in sys.argv:
        waiting(); sys.exit(0)
    owner=os.environ['GITHUB_REPOSITORY_OWNER']
    token=os.environ['GH_TOKEN']
    query='''query($login:String!, $after:String) { user(login:$login) { login followers { totalCount } repositories(first:100, after:$after, privacy:PUBLIC, ownerAffiliations:[OWNER], orderBy:{field:STARGAZERS,direction:DESC}) { totalCount pageInfo { hasNextPage endCursor } nodes { name stargazerCount forkCount isFork isArchived description primaryLanguage { name } updatedAt } } contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }'''
    def fetch(after=None):
        req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':owner,'after':after}}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'chuly-profile-workflow'})
        with urllib.request.urlopen(req,timeout=60) as r: data=json.load(r)
        if data.get('errors'): raise RuntimeError(str(data['errors']))
        if not data.get('data',{}).get('user'): raise RuntimeError('GitHub user not found')
        return data['data']['user']
    user=fetch(); page=user['repositories']; repos=list(page['nodes'])
    while page['pageInfo']['hasNextPage']:
        page=fetch(page['pageInfo']['endCursor'])['repositories']; repos+=page['nodes']
    cal=user['contributionsCollection']['contributionCalendar']; days=sorted((d for w in cal['weeks'] for d in w['contributionDays']),key=lambda d:d['date'])
    today=dt.datetime.now(dt.timezone.utc).date().isoformat(); days=[d for d in days if d['date']<=today]
    best=run=0; previous=None
    for d in days:
        date=dt.date.fromisoformat(d['date'])
        if previous and (date-previous).days!=1: run=0
        run=run+1 if d['contributionCount'] else 0; best=max(best,run); previous=date
    streak=0; expected=dt.date.fromisoformat(today)
    for d in reversed(days):
        date=dt.date.fromisoformat(d['date'])
        if date==dt.date.fromisoformat(today) and not d['contributionCount']:
            expected-=dt.timedelta(days=1); continue
        if date==expected-dt.timedelta(days=1) and streak==0 and expected==dt.date.fromisoformat(today): expected=date
        if date!=expected or not d['contributionCount']: break
        streak+=1; expected-=dt.timedelta(days=1)
    body=t(18,29,f"{user['login']} / GitHub statistics",17,ACC,weight='bold')
    for i,(label,val) in enumerate([('Public repositories',user['repositories']['totalCount']),('Stars across public repos',sum(r['stargazerCount'] for r in repos)),('Followers',user['followers']['totalCount']),('Forks across public repos',sum(r['forkCount'] for r in repos))]):
        body+=t(18,57+23*i,label,13,MUTED)+t(482,57+23*i,val,15,FG,'end','bold')
    card('github-stats.svg',146,body)
    body=t(18,25,'Contribution streak / last year',15,ACC,weight='bold')
    for x,label,val in [(85,'Contributions',cal['totalContributions']),(250,'Current streak',streak),(415,'Longest streak',best)]:
        body+=t(x,58,val,23,ACC if x==250 else FG,'middle','bold')+t(x,80,label,12,MUTED,'middle')
    card('github-streak.svg',100,body)
    featured=[r for r in repos if not r['isFork'] and not r['isArchived'] and r['name'].lower()!=owner.lower()]
    featured=sorted(featured,key=lambda r:(r['stargazerCount'],r['updatedAt']),reverse=True)[:2]
    def short(value,n): return value if len(value)<=n else value[:n-1]+'…'
    body=t(18,25,'Featured projects',16,ACC,weight='bold')
    for i,r in enumerate(featured):
        y=52+i*57; body+=t(18,y,short(r['name'],45),15,FG,weight='bold')+t(482,y,f"★ {r['stargazerCount']}",13,ACC,'end')+t(18,y+18,short(r['description'] or 'Public repository',65),12,MUTED)
    if not featured: body+=t(18,54,'Explore public repositories on GitHub.',13,MUTED)
    card('github-projects.svg',max(90,45+57*len(featured)),body)
