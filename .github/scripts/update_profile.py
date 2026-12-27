import base64, datetime as dt, json, math, os, re, sys, urllib.error, urllib.parse, urllib.request
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'
BG, BORDER, ACC, FG, MUTED = '#10151e','#343b3f','#dafa00','#e6edf3','#9ba6b2'
TODAY = dt.datetime.now(dt.timezone.utc).date()
SOURCE_LANGUAGES = {
    '.py': 'Python', '.java': 'Java', '.go': 'Go', '.rs': 'Rust',
    '.js': 'JavaScript', '.jsx': 'JavaScript', '.ts': 'TypeScript', '.tsx': 'TypeScript',
    '.html': 'HTML', '.htm': 'HTML', '.css': 'CSS', '.scss': 'SCSS', '.vue': 'Vue',
    '.c': 'C', '.h': 'C', '.cpp': 'C++', '.cc': 'C++', '.hpp': 'C++',
    '.cs': 'C#', '.kt': 'Kotlin', '.kts': 'Kotlin', '.swift': 'Swift',
    '.rb': 'Ruby', '.php': 'PHP', '.sql': 'SQL', '.sh': 'Shell', '.bash': 'Shell',
    '.zsh': 'Shell', '.ps1': 'PowerShell',
    '.lua': 'Lua', '.dart': 'Dart', '.r': 'R', '.svelte': 'Svelte',
}

def txt(x,y,value,size=13,color=FG,anchor='start',weight='normal'):
    # Drop control characters invalid in XML, escape arbitrary API strings.
    value=''.join(c for c in str(value) if ord(c)>=32 or c in '\n\t')
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{escape(value)}</text>'

def save_svg(name, svg):
    p=ASSETS/name; p.parent.mkdir(parents=True,exist_ok=True); tmp=p.with_suffix('.tmp'); tmp.write_text(svg,encoding='utf8'); tmp.replace(p)

def card(name,h,body,w=500):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, sans-serif"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="5" fill="{BG}" stroke="{BORDER}"/>{body}</svg>\n'
    save_svg(name, svg)

def pending(name,title,message,w=500):
    if not (ASSETS/name).exists(): card(name,85,txt(18,29,title,16,ACC,weight='bold')+txt(18,56,message,13,MUTED),w)

def api(url,token=None,data=None,headers=None):
    h={'User-Agent':'chuly-profile','Accept':'application/json'}
    if token: h['Authorization']='Bearer '+token
    if headers: h.update(headers)
    req=urllib.request.Request(url,data=data,headers=h)
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)

def short(s,n): return s if len(s)<=n else s[:n-1]+'…'

def repository_summary(login,profile,repos):
    # Never publish private repository metadata, even if the API response changes.
    repos=[r for r in repos if r.get('private') is False and r.get('visibility','public')=='public']
    metrics=[('Public repositories',profile['public_repos']),('Stars across public repositories',sum(r['stargazers_count'] for r in repos)),('Followers',profile['followers']),('Forks across public repositories',sum(r['forks_count'] for r in repos))]
    featured=sorted((r for r in repos if not r['fork'] and not r['archived'] and r['name'].lower()!=login.lower()),key=lambda r:(r['stargazers_count'],r['pushed_at'] or ''),reverse=True)[:2]
    preferred=[n.strip().casefold() for n in os.environ.get('FEATURED_REPOS','').split(',') if n.strip()]
    if preferred:
        public_by_name={r['name'].casefold():r for r in repos if not r['archived'] and r['name'].casefold()!=login.casefold()}
        chosen=[public_by_name[n] for n in dict.fromkeys(preferred) if n in public_by_name]
        featured=(chosen+[r for r in featured if r not in chosen])[:2]
    return metrics, featured, repos

def render_repos(login,profile,repos):
    metrics, featured, repos = repository_summary(login, profile, repos)
    body=txt(18,29,login+' / GitHub statistics',17,ACC,weight='bold')
    for i,(label,v) in enumerate(metrics): body+=txt(18,57+i*23,label,13,MUTED)+txt(482,57+i*23,v,15,FG,'end','bold')
    card('github-stats.svg',158,body)
    body=txt(18,29,'Featured projects',16,ACC,weight='bold')
    for i,r in enumerate(featured):
        y=55+i*63
        body+=txt(18,y,short(r['name'],37),15,FG,weight='bold')+txt(482,y,'★ '+str(r['stargazers_count']),13,ACC,'end')+txt(18,y+19,short(r['description'] or 'Public repository',62),12,MUTED)+txt(18,y+36,r.get('language') or 'Open source',11,ACC)
    if not featured: body+=txt(18,55,'No eligible public projects yet.',13,MUTED)
    card('github-projects.svg',max(85,47+63*len(featured)),body)
    return metrics, featured, repos

def streaks(counts,today):
    best=run=0; prev=None
    for d,n in sorted(counts.items()):
        if prev is not None and d-prev!=dt.timedelta(days=1): run=0
        run=run+1 if n else 0; best=max(best,run); prev=d
    end=today if counts.get(today,0) else today-dt.timedelta(days=1); current=0
    while counts.get(end,0)>0: current+=1; end-=dt.timedelta(days=1)
    return current,best

def contribution_snake(active, grid_right):
    left, right = 15, min(880, max(112, grid_right + 13))
    targets = [(x, y) for x, y in active if left + 24 < x < right - 10]
    turn_y = max(54, min(122, targets[-1][1])) if targets else 54
    anchors = [(left + 24, 41.5), *targets, (right, turn_y)]
    points = [(left, 68)]
    for start, end in zip(anchors, anchors[1:]):
        points.append(start)
        distance = end[0] - start[0]
        # A gentle weave connects activity points across long, quiet stretches.
        intervals = max(1, math.ceil(distance / 125))
        for index in range(1, intervals):
            fraction = index / intervals
            x = start[0] + distance * fraction
            y = start[1] + (end[1] - start[1]) * fraction + (12 if index % 2 else -12)
            points.append((x, min(129, max(39, y))))
    points.extend((anchors[-1], (right, 148), (left, 148)))
    loop_length = sum(math.dist(point, points[index-1]) for index, point in enumerate(points))

    # Each quadratic turn meets the adjoining straight segments tangentially.
    def inset(point, neighbor):
        fraction = min(0.45, 18 / math.dist(point, neighbor))
        return tuple(origin + (target-origin) * fraction for origin, target in zip(point, neighbor))

    turns = [(inset(point, points[index-1]), point, inset(point, points[(index+1) % len(points)]))
             for index, point in enumerate(points)]
    start_x, start_y = turns[0][2]

    def coordinate(point):
        return f'{point[0]-start_x:.2f} {point[1]-start_y:.2f}'

    commands = ['M0 0']
    for incoming, corner, outgoing in turns[1:] + turns[:1]:
        commands.append(f'L{coordinate(incoming)} Q{coordinate(corner)} {coordinate(outgoing)}')
    path = ' '.join(commands) + ' Z'
    duration = max(6, loop_length / 56)
    tail_length = min(210, 70_000 / loop_length)
    route = 'contribution-snake-route'
    body = f'<g transform="translate({start_x:.2f} {start_y:.2f})" aria-hidden="true"><defs><path id="{route}" d="{path}" pathLength="1000"/></defs>'
    # Overlapping rounded strokes form one continuous body with a tapered tail.
    for fraction, width, color, opacity in (
        (1.00, 12, ACC, 0.09),
        (1.00, 2.5, '#63813a', 1),
        (0.83, 4.2, '#839f3b', 1),
        (0.64, 5.8, '#a9c238', 1),
        (0.45, 7.0, '#c8e43b', 1),
        (0.24, 8.2, ACC, 1),
    ):
        length = tail_length * fraction
        body += f'<use href="#{route}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" opacity="{opacity}" stroke-dasharray="{length:.3f} {1000-length:.3f}" stroke-dashoffset="{length:.3f}"><animate attributeName="stroke-dashoffset" from="{length:.3f}" to="{length-1000:.3f}" calcMode="linear" dur="{duration:.2f}s" repeatCount="indefinite"/></use>'
    body += f'''<g>
      <path d="M8 0h6m0 0 2-2m-2 2 2 2" fill="none" stroke="#efff96" stroke-width="1.1" opacity="0"><animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.68;0.72;0.78;1" dur="3.6s" repeatCount="indefinite"/></path>
      <path d="M-6-4.5C-3-6.4 3-6 6-4.4Q9-2.8 10 0Q9 2.8 6 4.4C3 6-3 6.4-6 4.5Z" fill="{ACC}"/>
      <circle cx="4" cy="-2.35" r="1.3" fill="{BG}"/><circle cx="4" cy="2.35" r="1.3" fill="{BG}"/>
      <animateMotion calcMode="paced" rotate="auto" dur="{duration:.2f}s" repeatCount="indefinite"><mpath href="#{route}"/></animateMotion>
    </g></g>'''
    return body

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
        peak = None
        for d in w['contributionDays']:
            date=dt.date.fromisoformat(d['date']); n=counts.get(date)
            if n is None: continue
            y=(date.weekday()+1)%7; x=16+i*step; yy=35+y*16
            level=0 if not n else min(4,1+int(3*n/max(1,max_count)))
            body+=f'<rect x="{x:.2f}" y="{yy}" width="{size:.2f}" height="13" rx="1" fill="{palette[level]}"/>'
            if n and (peak is None or n > peak[0]):
                peak = (n, x+size/2, yy+6.5)
        if peak:
            active.append(peak[1:])
    if active:
        body += contribution_snake(active, 16 + len(weeks) * step - 3)
    body+=txt(16,164,'Updated '+today.isoformat(),11,MUTED)+txt(884,164,'Less  ▪ ▪ ▪  More',11,MUTED,'end')
    card('github-activity.svg',178,body,900)
    return counts

def repository_language_totals(login, repos, token):
    totals = Counter()
    for repo in repos:
        if repo['fork']:
            continue
        owner = urllib.parse.quote(login, safe='')
        name = urllib.parse.quote(repo['name'], safe='')
        repo_url = f'https://api.github.com/repos/{owner}/{name}'
        languages = api(repo_url + '/languages', token)
        if languages:
            totals.update(languages)
            continue
        # GitHub may not have classified a new repository yet. Count the actual
        # sizes of recognized source files on its default branch instead.
        branch = urllib.parse.quote(repo['default_branch'], safe='')
        try:
            tree = api(f'{repo_url}/git/trees/{branch}?recursive=1', token)
        except urllib.error.HTTPError as error:
            if error.code == 409:  # An empty repository has no Git tree.
                continue
            raise
        if tree.get('truncated'):
            raise ValueError('Incomplete repository tree')
        for entry in tree['tree']:
            path = Path(entry['path'])
            language = SOURCE_LANGUAGES.get(path.suffix.lower())
            if path.name in ('.bashrc', '.bash_profile', '.zshrc'):
                language = 'Shell'
            if entry['type'] == 'blob' and language:
                totals[language] += entry['size']
    return totals

def owned_private_repositories(login, token):
    account = api('https://api.github.com/user', token)
    if account['login'].casefold() != login.casefold():
        raise PermissionError('Language token must belong to the profile owner')
    private_repos = []
    for page in range(1, 1001):
        repos = api(f'https://api.github.com/user/repos?visibility=private&affiliation=owner&per_page=100&page={page}', token)
        private_repos.extend(repo for repo in repos if repo['private'] and repo['owner']['login'].casefold() == login.casefold() and not repo['fork'])
        if len(repos) < 100:
            break
    if not private_repos:
        raise PermissionError('Language token has no access to owned private projects')
    return private_repos

def language_breakdown(totals):
    totals = Counter(totals)
    totals['Shell'] += totals.pop('Bash', 0)
    ranked = sorted(((name, count) for name, count in totals.items() if count > 0), key=lambda item: (-item[1], item[0]))
    total = sum(count for _, count in ranked)
    if not total:
        return []
    if len(ranked) > 5:
        preferred = {'Python', 'Rust', 'Shell'}
        selected = [item for item in ranked if item[0] in preferred]
        selected += [item for item in ranked if item[0] not in preferred][:4-len(selected)]
        selected.sort(key=lambda item: (-item[1], item[0]))
        selected.append(('Other', total - sum(count for _, count in selected)))
        ranked = selected
    return [(name, 100 * count / total) for name, count in ranked]

def cached_private_languages(asset='github-dashboard.svg'):
    try:
        root = ElementTree.parse(ASSETS / asset).getroot()
        metadata = root.find('{http://www.w3.org/2000/svg}metadata[@id="language-data"]')
        if metadata is None:
            return None
        data = json.loads(metadata.text)
        if not isinstance(data, dict) or data.get('private') is not True:
            return None
        entries = [(name, float(percent)) for name, percent in data['entries']]
        if not all(isinstance(name, str) and math.isfinite(percent) and 0 < percent <= 100 for name, percent in entries):
            return None
        if entries and not math.isclose(sum(percent for _, percent in entries), 100, abs_tol=0.01):
            return None
        return entries, True, dt.date.fromisoformat(data['updated'])
    except (OSError, ElementTree.ParseError, ValueError, TypeError, KeyError):
        return None

def profile_language_data(login, public_repos, token, cache_assets=('github-dashboard.svg',)):
    if os.environ.get('INCLUDE_PRIVATE_LANGUAGES') == 'true':
        try:
            private_token = os.environ.get('LANGUAGE_TOKEN')
            if not private_token:
                raise PermissionError('LANGUAGE_TOKEN is not configured')
            private_repos = owned_private_repositories(login, private_token)
            totals = repository_language_totals(login, public_repos, token)
            totals.update(repository_language_totals(login, private_repos, private_token))
            return language_breakdown(totals), True, TODAY
        except Exception as error:
            for asset in cache_assets:
                cached = cached_private_languages(asset)
                if cached is not None:
                    print('::warning::Private language stats: ' + type(error).__name__ + ' (keeping last aggregate percentages)')
                    return cached
            raise
    totals = repository_language_totals(login, public_repos, token)
    return language_breakdown(totals), False, TODAY

def angular_panel(x, y, width, height, fill='#151c25', stroke='#414c36', cut=12):
    right, bottom = x + width, y + height
    path = f'M{x} {y}H{right-cut}L{right} {y+cut}V{bottom-cut}L{right-cut} {bottom}H{x}Z'
    return f'<path d="{path}" fill="{fill}" stroke="{stroke}"/>'

def dashboard_heading(x, y, label, size=15):
    return '<g font-family="monospace">' + txt(x, y, label, size, ACC, weight='bold') + '</g>'

def streak_gauge(current, best):
    cx, cy, radius = 792, 169, 63
    percent = 100 * current / best if best else 0
    body = f'<path d="M{cx-105} {cy}h27m156 0h27M{cx-84} {cy-5}v10m168-10v10" stroke="#687b39" stroke-width="1" fill="none"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="#10171d" stroke="#303f29" stroke-width="11"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="{radius-13}" fill="none" stroke="#657942" stroke-width="1.1" stroke-dasharray="2 5"><animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="28s" repeatCount="indefinite"/></circle>'
    body += f'<circle cx="{cx}" cy="{cy}" r="{radius-23}" fill="none" stroke="#34452c" stroke-width="0.7" stroke-dasharray="1 7"/>'
    tick_count = 48
    for index in range(tick_count):
        angle = math.tau * index / tick_count - math.pi / 2
        inner = radius + 11
        outer = radius + (24 if index % 6 == 0 else 17)
        color = ACC if index < tick_count * percent / 100 else '#39482b'
        x1, y1 = cx + inner * math.cos(angle), cy + inner * math.sin(angle)
        x2, y2 = cx + outer * math.cos(angle), cy + outer * math.sin(angle)
        body += f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{color}" stroke-width="{2 if index % 6 == 0 else 1.2}"/>'
    if best:
        body += f'<circle cx="{cx}" cy="{cy}" r="{radius}" pathLength="100" fill="none" stroke="{ACC}" stroke-width="11" stroke-dasharray="{percent:.3f} 100" transform="rotate(-90 {cx} {cy})"><animate attributeName="stroke-dasharray" from="0 100" to="{percent:.3f} 100" dur="1.4s" fill="freeze"/></circle>'
    body += f'''<g>
      <circle cx="{cx}" cy="{cy}" r="{radius+25}" pathLength="100" fill="none" stroke="{ACC}" stroke-width="5" stroke-dasharray="6 94" stroke-dashoffset="3" opacity="0.12"/>
      <circle cx="{cx}" cy="{cy}" r="{radius+25}" pathLength="100" fill="none" stroke="{ACC}" stroke-width="1.3" stroke-dasharray="6 94" stroke-dashoffset="3"/>
      <path d="M{cx+radius+8} {cy}h20" stroke="{ACC}" stroke-width="1.8"/>
      <circle cx="{cx+radius+28}" cy="{cy}" r="2.1" fill="{ACC}"/>
      <animateTransform attributeName="transform" type="rotate" from="-90 {cx} {cy}" to="270 {cx} {cy}" dur="9s" repeatCount="indefinite"/>
    </g>'''
    body += '<g font-family="monospace">' + txt(cx, cy-19, 'STREAK', 10, MUTED, 'middle')
    body += txt(cx, cy+17, f'{current:02d}', 39, ACC, 'middle', 'bold')
    body += txt(cx, cy+36, 'DAYS', 10, MUTED, 'middle') + '</g>'
    body += '<g font-family="monospace">' + txt(625, 255, f'PERSONAL BEST: {best}', 11, MUTED)
    body += txt(959, 255, f'{percent:.1f}%', 13, ACC, 'end', 'bold') + '</g>'
    return body

def contribution_history(counts, today):
    months = [divmod(today.year * 12 + today.month - 1 - offset, 12) for offset in range(11, -1, -1)]
    monthly = Counter()
    for day, count in counts.items():
        monthly[(day.year, day.month - 1)] += count
    values = [monthly[month] for month in months]
    x, top, width, height = 628, 315, 329, 76
    baseline = top + height
    peak = max(values, default=0)
    scale = max(1, peak)
    points = [(x + i * width / 11, baseline - value / scale * height) for i, value in enumerate(values)]
    path = 'M' + ' L'.join(f'{px:.1f} {py:.1f}' for px, py in points)
    area = f'{path} L{x+width} {baseline}H{x}Z'
    body = ''.join(f'<path d="M{x} {top+height*i/4:.1f}H{x+width}" stroke="#29372c"/>' for i in range(5))
    body += f'<path d="{area}" fill="url(#history-fill)"><animate attributeName="opacity" from="0" to="1" dur="1.8s" fill="freeze"/></path>'
    body += f'<path d="{path}" fill="none" stroke="{ACC}" stroke-width="2.2" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" from="100" to="0" dur="1.8s" fill="freeze"/></path>'
    last_x, last_y = points[-1]
    body += f'<circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3.2" fill="{ACC}"><animate attributeName="r" values="3.2;4.8;3.2" dur="2.4s" repeatCount="indefinite"/></circle>'
    body += f'''<g opacity="0">
      <circle r="7" fill="{ACC}" opacity="0.18"/><circle r="2.7" fill="{ACC}"/>
      <animateMotion path="{path}" begin="1.8s" dur="7s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.06;0.91;1" begin="1.8s" dur="7s" repeatCount="indefinite"/>
    </g>'''
    body += '<g font-family="monospace">' + txt(x, 408, dt.date(months[0][0], months[0][1]+1, 1).strftime('%b').upper(), 10, MUTED)
    body += txt(x+width/2, 408, f'12 MONTHS / PEAK {peak}', 10, MUTED, 'middle')
    body += txt(x+width, 408, dt.date(months[-1][0], months[-1][1]+1, 1).strftime('%b').upper(), 10, MUTED, 'end') + '</g>'
    return body

def language_distribution(entries):
    cx, cy, radius = 684, 502, 38
    body = f'<circle cx="{cx}" cy="{cy}" r="{radius}" stroke="#29372c" stroke-width="13" fill="none"/>'
    body += '<g font-family="monospace">' + txt(cx, cy+4, 'CODE', 11, ACC, 'middle', 'bold') + '</g>'
    if not entries:
        return body + txt(748, 506, 'No source code yet.', 12, MUTED)
    palette = [ACC, '#a9bc46', '#607a40', '#8fa75a', '#a1b08d']
    offset = 0
    for index, (name, percent) in enumerate(entries):
        color = palette[index]
        gap = min(1.2, percent * 0.18) if len(entries) > 1 else 0
        segment = percent - gap
        start = offset + gap / 2
        duration = 1.25 + index * 0.12
        body += f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{color}" stroke-width="13" pathLength="100" stroke-dasharray="{segment:.5f} 100" stroke-dashoffset="{-start:.5f}" transform="rotate(-90 {cx} {cy})"><animate attributeName="stroke-dasharray" from="0 100" to="{segment:.5f} 100" dur="{duration:.2f}s" fill="freeze"/></circle>'
        y = 472 + index * (18 if len(entries) > 4 else 21)
        label = 'Shell (Bash)' if name == 'Shell' else name
        body += f'<g><rect x="749" y="{y-9}" width="9" height="9" fill="{color}"/>'
        body += txt(767, y, short(label, 18), 12, MUTED)
        body += txt(959, y, '<0.1%' if 0 < percent < 0.05 else f'{percent:.1f}%', 12, FG, 'end')
        body += f'<animate attributeName="opacity" from="0.2" to="1" dur="{0.6+index*0.12:.2f}s" fill="freeze"/></g>'
        offset += percent
    return body

def render_dashboard(login, metrics, featured, counts, language_entries, today=TODAY, private_languages=False, language_date=None):
    current, best = streaks(counts, today)
    language_date = language_date or today
    # Persist only the aggregate percentages shown in the public chart. This
    # allows the daily dashboard to use the last valid distribution if access
    # to the private repositories is temporarily unavailable.
    language_metadata = json.dumps({'private': private_languages, 'updated': language_date.isoformat(), 'entries': language_entries}, ensure_ascii=False)
    network_panel = 'M622 31H960L978 49V548L960 566H606V47Z'
    body = f'''<metadata id="language-data">{escape(language_metadata)}</metadata><defs>
      <pattern id="network-grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#293a2d" stroke-width="0.8" opacity="0.52"/></pattern>
      <linearGradient id="history-fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACC}" stop-opacity="0.25"/><stop offset="1" stop-color="{ACC}" stop-opacity="0.015"/></linearGradient>
      <linearGradient id="network-scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACC}" stop-opacity="0"/><stop offset="0.88" stop-color="{ACC}" stop-opacity="0.045"/><stop offset="0.92" stop-color="{ACC}" stop-opacity="0.09"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></linearGradient>
      <clipPath id="network-clip"><path d="{network_panel}"/></clipPath>
      <clipPath id="project-copy"><rect x="40" y="397" width="445" height="115"/></clipPath>
    </defs>
    <path d="M25 4H978L996 22V553L970 579H24L4 559V25Z" fill="{BG}" stroke="#414c36" stroke-width="1.5"/>
    <path d="M4 83V25L25 4H166L157 9H27L9 27V83Z" fill="{ACC}"><animate attributeName="opacity" values="1;0.55;1" dur="4s" repeatCount="indefinite"/></path>
    <path d="M996 505V553L970 579H857L866 574H968L991 551V505Z" fill="{ACC}"/>
    '''

    body += angular_panel(22, 31, 566, 178)
    body += dashboard_heading(40, 58, login.upper() + ' / STATISTICS', 18)
    for index, (label, value) in enumerate(metrics):
        y = 90 + index * 28
        body += txt(40, y, label, 15, MUTED) + txt(566, y, value, 19, FG, 'end', 'bold')
        if index < len(metrics) - 1:
            body += f'<path d="M40 {y+8}H566" stroke="#27332e"/>'

    body += angular_panel(22, 223, 566, 124)
    body += dashboard_heading(40, 250, 'CONTRIBUTION STREAK')
    for x, label, value in [(115, 'Contributions', sum(counts.values())), (305, 'Current streak', current), (494, 'Longest streak', best)]:
        body += txt(x, 299, value, 32, ACC if x == 305 else FG, 'middle', 'bold')
        body += txt(x, 325, label, 13, MUTED, 'middle')
    body += '<path d="M210 273V326M400 273V326" stroke="#35432d"/>'

    body += angular_panel(22, 361, 566, 155)
    body += dashboard_heading(40, 388, 'FEATURED PROJECTS')
    for index, repo in enumerate(featured):
        y = 416 + index * 55
        description = repo['description'] or 'Public repository'
        body += '<g clip-path="url(#project-copy)">' + txt(40, y, short(repo['name'], 44), 17, FG, weight='bold')
        body += txt(40, y+20, short(description, 62), 13, MUTED) + '</g>'
        body += txt(566, y, '★ ' + str(repo['stargazers_count']), 16, ACC, 'end')
        if index == 0 and len(featured) > 1:
            body += f'<path d="M40 {y+29}H566" stroke="#27332e"/>'
    if not featured:
        body += txt(40, 424, 'No eligible public projects yet.', 14, MUTED)

    body += angular_panel(22, 530, 168, 35, cut=10)
    body += dashboard_heading(35, 552, 'REPOSITORIES ↗', 13)

    body += f'<path d="{network_panel}" fill="#131c23" stroke="#63733a"/>'
    body += f'<path d="{network_panel}" fill="url(#network-grid)"/>'
    body += '<g clip-path="url(#network-clip)"><rect x="606" y="-25" width="372" height="64" fill="url(#network-scan)"><animate attributeName="y" from="-25" to="566" dur="9s" repeatCount="indefinite"/></rect></g>'
    body += f'<path d="M606 91V47L622 31H720" stroke="{ACC}" stroke-width="2.3" fill="none"/>'
    body += dashboard_heading(625, 57, 'NETWORK ANALYTICS', 15)
    body += '<g font-family="monospace">' + txt(625, 79, 'STREAK PERFORMANCE', 10, MUTED) + '</g>'
    body += streak_gauge(current, best)
    body += '<path d="M625 270H959M625 422H959" stroke="#435332"/>'
    body += dashboard_heading(625, 292, 'CONTRIBUTION HISTORY', 13)
    body += contribution_history(counts, today)
    body += dashboard_heading(625, 445, 'LANGUAGE DISTRIBUTION', 13)
    body += language_distribution(language_entries)
    scope = 'PUBLIC + PRIVATE' if private_languages else 'PUBLIC REPOS'
    body += '<g font-family="monospace">' + txt(625, 558, f'{scope} / CODE BYTES · {language_date.strftime("%b %d").upper()}', 9, MUTED) + '</g>'
    for x in (938, 951, 964):
        body += f'<path d="M{x-11} 559l8-12h7l-8 12Z" fill="{ACC}"/>'

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="583" viewBox="0 0 1000 583" font-family="Arial, sans-serif" role="img"><title>{escape(login)} GitHub statistics and network analytics</title>{body}</svg>\n'
    save_svg('github-dashboard.svg', svg)

@dataclass
class SpotifyTrack:
    name: str
    artists: str
    cover: str | None = None
    duration_ms: int | None = None
    url: str | None = None

@dataclass
class SpotifyPlayback:
    recent: list[SpotifyTrack]
    current: SpotifyTrack | None = None
    progress_ms: int | None = None
    captured_at: dt.datetime = field(default_factory=lambda: dt.datetime.now(dt.timezone.utc))

def spotify_cover_uri(value):
    if value and len(value) <= 1_400_000 and re.fullmatch(r'data:image/(?:jpeg|png|webp);base64,[A-Za-z0-9+/=]+', value):
        return value
    return None

def spotify_track_url(value):
    if value and re.fullmatch(r'https://open\.spotify\.com/track/[A-Za-z0-9]+', value):
        return value
    return None

def spotify_widget_progress(root):
    ns = '{http://www.w3.org/2000/svg}'
    progress_class = next((rect.get('class') for rect in root.iter(ns+'rect') if rect.get('class', '').endswith('-pf')), None)
    if not progress_class:
        return None, None
    css = ' '.join(style.text or '' for style in root.iter(ns+'style'))
    rule = re.search(r'\.' + re.escape(progress_class) + r'\{([^{}]+)\}', css)
    if not rule:
        return None, None
    fraction = re.search(r'transform:scaleX\(([\d.]+)\)', rule.group(1))
    remaining = re.search(r'animation:[^;]+?\s(\d+(?:\.\d+)?)ms\s', rule.group(1))
    if not fraction:
        return None, None
    fraction = float(fraction.group(1))
    if not 0 <= fraction <= 1:
        return None, None
    # The connected widget uses the remaining playback time and the fraction
    # already played to animate its own progress bar.
    duration = None
    if remaining and fraction < 1 and float(remaining.group(1)) > 0:
        duration = round(float(remaining.group(1)) / (1 - fraction))
    return fraction, duration

def spotify_embed_duration(track_url):
    # The public Spotify player includes the exact track duration even when
    # the connected widget only exposes a playback fraction.
    if not track_url:
        return None
    track_id = track_url.rsplit('/', 1)[-1]
    try:
        request = urllib.request.Request('https://open.spotify.com/embed/track/' + track_id, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'text/html'})
        with urllib.request.urlopen(request, timeout=15) as response:
            html = response.read(500_000).decode('utf-8', errors='replace')
        embedded = re.search(r'<script[^>]*\bid="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
        if embedded:
            entity = json.loads(embedded.group(1))['props']['pageProps']['state']['data']['entity']
            duration = entity.get('duration')
            if entity.get('id') == track_id and isinstance(duration, int) and duration > 0:
                return duration
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None

def spotify_widget_playback(user):
    # The connected widget supplies cover thumbnails, track links and playback.
    query = urllib.parse.urlencode({
        'user': user, 'count': 6, 'unique': 1, 'width': 1000,
        'art': 1, 'profile': 'off', 'time': 0, 'now_playing': 1,
        'progress': 1, 'explicit': 0, 'duration': 1, 'album': 0,
    })
    url = 'https://spotify-recently-played.jeffreyca.workers.dev/svg?' + query
    request = urllib.request.Request(url, headers={'User-Agent': 'chuly-profile', 'Accept': 'image/svg+xml'})
    with urllib.request.urlopen(request, timeout=30) as response:
        root = ElementTree.fromstring(response.read())

    svg_ns = '{http://www.w3.org/2000/svg}'
    label = root.get('aria-label', '')
    is_playing = label.startswith('Listening now on Spotify:')
    if root.tag != svg_ns + 'svg' or not (is_playing or label.startswith('Last played on Spotify:')):
        raise ValueError('Spotify widget did not return recent tracks')

    children = list(root)
    tracks = []
    for index, node in enumerate(children):
        title = next((text for text in node.iter(svg_ns+'text') if text.get('class', '').endswith('-t')), None)
        if title is None:
            continue
        if index + 1 == len(children) or children[index+1].tag != svg_ns+'text':
            raise ValueError('Missing artist in Spotify widget')
        artist = children[index+1]
        name = ''.join(title.itertext()).strip()
        artists = ''.join(artist.itertext()).strip()
        if not name or not artists or artist.get('class', '').endswith('-t'):
            raise ValueError('Unexpected Spotify widget track layout')
        image = next(children[index-1].iter(svg_ns+'image'), None) if index else None
        cover = spotify_cover_uri(image.get('href')) if image is not None else None
        url = next((spotify_track_url(link.get('href')) for link in node.iter(svg_ns+'a') if spotify_track_url(link.get('href'))), None)
        duration = None
        if index + 2 < len(children):
            for text in children[index+2].iter(svg_ns+'text'):
                match = re.fullmatch(r'(\d+):(\d{2})', ''.join(text.itertext()).strip())
                if match:
                    duration = (int(match.group(1)) * 60 + int(match.group(2))) * 1000
                    break
        tracks.append(SpotifyTrack(name, artists, cover, duration, url))
    if not 1 <= len(tracks) <= 6:
        raise ValueError('Unexpected Spotify widget track count')
    if is_playing:
        current = tracks[0]
        fraction, duration = spotify_widget_progress(root)
        current.duration_ms = spotify_embed_duration(current.url) or duration or current.duration_ms
        progress = round(fraction * current.duration_ms) if fraction is not None and current.duration_ms else None
        return SpotifyPlayback(tracks[1:6], current, progress)
    return SpotifyPlayback(tracks[:5])

def spotify_api_track(track):
    cover = None
    images = (track.get('album') or {}).get('images') or []
    if images:
        image = min(images, key=lambda item: ((item.get('width') or 0) < 100, abs((item.get('width') or 0) - 150)))
        try:
            url = image['url']
            if urllib.parse.urlsplit(url).scheme == 'https':
                request = urllib.request.Request(url, headers={'User-Agent': 'chuly-profile'})
                with urllib.request.urlopen(request, timeout=15) as response:
                    mime = response.headers.get_content_type()
                    data = response.read(1_000_001)
                    if len(data) <= 1_000_000:
                        cover = spotify_cover_uri(f'data:{mime};base64,' + base64.b64encode(data).decode('ascii'))
        except (OSError, ValueError, KeyError):
            pass
    return SpotifyTrack(track['name'], ', '.join(artist['name'] for artist in track['artists']), cover, track.get('duration_ms'), spotify_track_url((track.get('external_urls') or {}).get('spotify')))

def spotify_api_playback(access):
    items = api('https://api.spotify.com/v1/me/player/recently-played?limit=5', access)['items']
    recent = [spotify_api_track(item['track']) for item in items[:5] if item.get('track')]
    try:
        current = api('https://api.spotify.com/v1/me/player/currently-playing', access)
    except json.JSONDecodeError:
        current = None  # Spotify returns an empty response when nothing is playing.
    except urllib.error.HTTPError as error:
        if error.code not in (403, 404):
            raise
        current = None  # Recently played can be authorized independently.
    if current and current.get('is_playing') and current.get('currently_playing_type') == 'track' and current.get('item'):
        return SpotifyPlayback(recent, spotify_api_track(current['item']), current.get('progress_ms'))
    return SpotifyPlayback(recent)

def spotify_spectrum(x, y, width):
    # Preserve the supplied spectrum's bar positions and resting heights.
    source = ElementTree.parse(ASSETS / 'spotify-spectrum.svg').getroot()
    _, _, source_width, source_height = map(float, source.get('viewBox').split())
    scale = width / source_width
    body = f'''<defs><linearGradient id="spotify-spectrum-fill" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stop-color="{ACC}"/><stop offset="100%" stop-color="#475522"/></linearGradient></defs>
    <g transform="translate({x} {y}) scale({scale:.5f})">'''
    for index, bar in enumerate(source.findall('{http://www.w3.org/2000/svg}rect')):
        bar_x = float(bar.get('x'))
        bar_width = float(bar.get('width'))
        height = float(bar.get('height'))
        baseline = float(bar.get('y')) + height
        low = 0.42 + (index % 7) * 0.055
        peak = min(baseline / height, 1.16 + (index % 5) * 0.075)
        middle = min(baseline / height, 0.76 + (index % 4) * 0.14)
        duration = 0.95 + (index % 9) * 0.085
        delay = (index % 17) * 0.045
        body += f'''<g transform="translate({bar_x:.3f} {baseline:.3f})">
          <rect x="0" y="{-height:.3f}" width="{bar_width:.3f}" height="{height:.3f}" fill="url(#spotify-spectrum-fill)">
            <animateTransform attributeName="transform" type="scale" values="1 1;1 {low:.3f};1 {peak:.3f};1 {middle:.3f};1 1" keyTimes="0;0.23;0.47;0.77;1" begin="{delay:.3f}s" dur="{duration:.3f}s" repeatCount="indefinite"/>
          </rect></g>'''
    body += f'<path d="M0 {source_height-1}H{source_width}" stroke="#475522" stroke-width="0.5"/></g>'
    return body

def spotify_clock(milliseconds):
    seconds = max(0, milliseconds) // 1000
    return f'{seconds // 60:02d}:{seconds % 60:02d}'

def spotify_artwork(track, x, y, size, identifier, radius=4):
    body = f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}" fill="#202830" stroke="{BORDER}"/>'
    if track.cover:
        body += f'<defs><clipPath id="{identifier}"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}"/></clipPath></defs>'
        body += f'<image x="{x}" y="{y}" width="{size}" height="{size}" href="{track.cover}" clip-path="url(#{identifier})" preserveAspectRatio="xMidYMid slice"/>'
    else:
        body += txt(x+size/2, y+size*0.67, '♪', int(size*0.5), MUTED, 'middle')
    return body

def spotify_track_link(track, body):
    if track.url:
        return f'<a href="{track.url}" target="_blank" rel="noopener noreferrer">{body}</a>'
    return body

def render_spotify(playback):
    recent = playback.recent[:5]
    hero = playback.current or (recent[0] if recent else None)
    if hero is None:
        body = dashboard_heading(20, 34, 'SPOTIFY / RECENTLY PLAYED', 17)
        body += spotify_spectrum(20, 55, 960)
        body += txt(20, 160, 'No recent tracks returned.', 16, MUTED)
        card('spotify.svg', 185, body, 1000)
        return

    header = 'SPOTIFY / NOW PLAYING' if playback.current else 'SPOTIFY / LAST PLAYED'
    body = dashboard_heading(20, 35, header, 17)
    captured = playback.captured_at.strftime('%H:%M UTC')
    status = 'LIVE AT ' + captured if playback.current else 'UPDATED ' + captured
    body += '<g font-family="monospace">' + txt(980, 35, status, 12, ACC if playback.current else MUTED, 'end') + '</g>'
    if playback.current:
        for index, height in enumerate((10, 18, 12, 23, 15, 20, 9)):
            body += f'<g transform="translate({765+index*6} 38)"><rect y="{-height}" width="3" height="{height}" fill="{ACC}"><animateTransform attributeName="transform" type="scale" values="1 1;1 0.4;1 1" dur="{0.65+index*0.08:.2f}s" repeatCount="indefinite"/></rect></g>'
    body += f'<defs><clipPath id="spotify-hero-copy"><rect x="132" y="55" width="845" height="65"/></clipPath></defs>'
    hero_content = spotify_artwork(hero, 20, 72, 94, 'spotify-cover-main')
    hero_content += '<g clip-path="url(#spotify-hero-copy)">' + txt(132, 80, short(hero.name, 74), 22, FG, weight='bold')
    hero_content += txt(132, 108, short(hero.artists, 90), 17, MUTED) + '</g>'
    body += spotify_track_link(hero, hero_content)
    body += spotify_spectrum(132, 119, 848)

    # Display the progress that Spotify reported at the captured time.
    if playback.current and playback.progress_ms is not None and hero.duration_ms:
        elapsed = min(max(playback.progress_ms, 0), hero.duration_ms)
        fraction = elapsed / hero.duration_ms
        body += txt(20, 210, spotify_clock(elapsed), 14, MUTED)
        body += f'<rect x="82" y="202" width="833" height="3" rx="1.5" fill="#39482b"/>'
        body += f'<rect x="82" y="202" width="{833*fraction:.2f}" height="3" rx="1.5" fill="{ACC}"><animate attributeName="width" from="0" to="{833*fraction:.2f}" dur="1s" fill="freeze"/></rect>'
        body += txt(980, 210, spotify_clock(hero.duration_ms), 14, MUTED, 'end')
    elif hero.duration_ms:
        body += txt(20, 210, 'TRACK LENGTH', 12, MUTED)
        body += txt(980, 210, spotify_clock(hero.duration_ms), 14, MUTED, 'end')
    body += '<path d="M20 229H942L980 263" stroke="#435332" stroke-width="1.4" fill="none"/>'
    body += dashboard_heading(20, 263, 'RECENTLY PLAYED', 18)
    body += txt(947, 263, f'{len(recent):02d} TRACKS', 13, MUTED, 'end')
    body += f'<defs><clipPath id="spotify-song-copy"><rect x="108" y="277" width="740" height="{max(65,90*len(recent))}"/></clipPath></defs>'
    for index, track in enumerate(recent):
        y = 306 + index * 90
        body += '<g font-family="monospace">' + txt(20, y+6, f'{index+1:02d}', 14, '#84954d') + '</g>'
        row = spotify_artwork(track, 48, y-25, 42, f'spotify-cover-{index}', radius=8)
        row += '<g clip-path="url(#spotify-song-copy)">' + txt(108, y-4, short(track.name, 74), 18, FG)
        row += txt(108, y+21, short(track.artists, 90), 15, MUTED) + '</g>'
        if track.duration_ms is not None:
            row += txt(946, y+6, spotify_clock(track.duration_ms), 13, MUTED, 'end')
        if track.url:
            row += txt(980, y+6, '↗', 14, '#84954d', 'end')
        body += spotify_track_link(track, row)
        if index < len(recent) - 1:
            body += f'<path d="M20 {y+42}H980" stroke="{BORDER}"/>'
    if not recent:
        body += txt(20, 310, 'No recent tracks returned.', 16, MUTED)
    footer = max(345, 279 + 90 * len(recent))
    body += f'<path d="M20 {footer}H300l14 13H980" fill="none" stroke="#435332" stroke-width="1.3"/>'
    for x in (20, 39, 58, 77):
        body += f'<path d="M{x} {footer+13}l10-13h9l-10 13Z" fill="{ACC}"/>'
    body += '<g font-family="monospace">' + txt(980, footer+8, 'CHULY_OS / AUDIO LINK · ' + playback.captured_at.strftime('%b %d').upper(), 10, MUTED, 'end') + '</g>'
    card('spotify.svg', footer+35, body, 1000)

def update_spotify():
    cid, secret, refresh = (os.environ.get(k) for k in ['SPOTIFY_CLIENT_ID', 'SPOTIFY_CLIENT_SECRET', 'SPOTIFY_REFRESH_TOKEN'])
    widget_user = os.environ.get('SPOTIFY_WIDGET_USER')
    if all((cid, secret, refresh)):
        try:
            auth = base64.b64encode(f'{cid}:{secret}'.encode()).decode()
            access = api('https://accounts.spotify.com/api/token', data=urllib.parse.urlencode({'grant_type': 'refresh_token', 'refresh_token': refresh}).encode(), headers={'Authorization': 'Basic ' + auth, 'Content-Type': 'application/x-www-form-urlencoded'})['access_token']
            render_spotify(spotify_api_playback(access))
            return
        except Exception as e:
            if not widget_user:
                raise
            print('::warning::Spotify API: ' + type(e).__name__ + ' (using connected widget)')
    if widget_user:
        render_spotify(spotify_widget_playback(widget_user))

def init():
    for name,title in [('github-stats.svg','GitHub statistics'),('github-streak.svg','Contribution streak'),('github-projects.svg','Featured projects')]: pending(name,title,'Waiting for the first successful GitHub update.')
    pending('github-dashboard.svg','GitHub statistics / Network analytics','Waiting for the first successful GitHub update.',1000)
    pending('github-activity.svg','Contribution log','Waiting for real contribution data.',900)
    pending('spotify.svg','Spotify / Recently played','Optional: connect Spotify using repository secrets.',760)

def main():
    init()
    if '--init' in sys.argv: return
    login=os.environ['GITHUB_REPOSITORY_OWNER']; token=os.environ.get('GH_TOKEN'); errors=[]
    base='https://api.github.com'; user=urllib.parse.quote(login,safe='')
    repository_data = counts = None
    try:
        profile=api(f'{base}/users/{user}',token); repos=[]
        for p in range(1,1001):
            page=api(f'{base}/users/{user}/repos?type=owner&per_page=100&page={p}',token)
            repos.extend(page)
            if len(page)<100: break
        repository_data = render_repos(login,profile,repos)
    except Exception as e: errors.append('Repository API: '+type(e).__name__)
    try:
        query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
        res=api(base+'/graphql',os.environ.get('PROFILE_TOKEN') or token,json.dumps({'query':query,'variables':{'login':login}}).encode(),{'Content-Type':'application/json'})
        if res.get('errors'): raise RuntimeError('GraphQL returned errors')
        counts = render_calendar(res['data']['user']['contributionsCollection']['contributionCalendar'])
    except Exception as e: errors.append('Contribution API: '+type(e).__name__+' (check token access; see installation guide)')
    if repository_data is not None and counts is not None:
        try:
            metrics, featured, public_repos = repository_data
            entries, private_languages, language_date = profile_language_data(login, public_repos, token)
            render_dashboard(login, metrics, featured, counts, entries, private_languages=private_languages, language_date=language_date)
        except Exception as e:
            errors.append('Network analytics: ' + type(e).__name__)
    try:
        update_spotify()
    except Exception as e:
        errors.append('Spotify: ' + type(e).__name__)
    for e in errors: print('::warning::'+e)
    if errors: return 1
    return 0

if __name__=='__main__': sys.exit(main())
