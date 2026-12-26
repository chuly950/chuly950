import datetime as dt
import json
import os

from update_profile import api, repository_summary, save_svg, short, spotify_widget_playback, txt

WIDTH = 980
PAPER = '#faf7ef'
OUTER = '#ece6da'
LINE = '#d8ccba'
INK = '#4e5f49'
MUTED = '#716858'
MOSS = '#8f9f7b'
SERIF = 'Georgia, serif'
SANS = 'system-ui, Segoe UI, sans-serif'
TODAY = dt.datetime.now(dt.timezone.utc).date()


def words(x, y, value, size=16, color=MUTED, anchor='start', weight='normal'):
    return txt(x, y, value, size, color, anchor, weight)


def heading(x, y, label, size=27):
    return f'<g font-family="{SERIF}">{words(x, y, label, size, INK, weight="bold")}</g>'


def paper(name, height, body, title, edge='middle'):
    # Joined panels share the same parchment margins in the README.
    top, bottom = {'top': (10, height+16), 'middle': (-16, height+16), 'bottom': (-16, height-10)}[edge]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" font-family="{SANS}" role="img">
      <title>{title}</title>
      <rect width="{WIDTH}" height="{height}" fill="{OUTER}"/>
      <rect x="17" y="{top}" width="946" height="{bottom-top}" rx="15" fill="{PAPER}" stroke="{LINE}"/>
      {body}
    </svg>
'''
    save_svg(f'workshop/{name}.svg', '\n'.join(line.rstrip() for line in svg.splitlines()) + '\n')


def rabbit(walking=False):
    # A cream and chestnut lop with a terracotta neckerchief and a garden satchel.
    paws = ''
    for x, y, angles in ((-18, -8, (16, -18, 16)), (12, -8, (-18, 16, -18))):
        step = ''
        if walking:
            values = ';'.join(f'{angle} 0 -4' for angle in angles)
            step = f'<animateTransform attributeName="transform" type="rotate" values="{values}" dur=".68s" repeatCount="indefinite"/>'
        paws += f'<g transform="translate({x} {y})"><g><path d="M-5-4 Q-7 3-3 7H5Q10 6 6 2L4-4Z" fill="#e3cbb1" stroke="#685548" stroke-width="1.5"/>{step}</g></g>'
    bounce = '<animateTransform attributeName="transform" type="translate" values="0 0;0 -1.6;0 0" dur=".34s" repeatCount="indefinite"/>' if walking else ''
    ear_sway = '<animateTransform attributeName="transform" type="rotate" values="-3 5 -39;4 5 -39;-3 5 -39" dur=".68s" repeatCount="indefinite"/>' if walking else ''
    return f'''<g stroke-linecap="round" stroke-linejoin="round">
      <ellipse cx="-4" cy="1" rx="35" ry="4.5" fill="#788a69" opacity=".27"/>
      {paws}
      <g>
        <circle cx="-32" cy="-15" r="8" fill="#f8ecda" stroke="#685548" stroke-width="1.6"/>
        <path d="M-31-15C-32-27-20-35-9-32C7-32 16-24 13-13C11-4-2-4-14-5C-24-5-31-9-31-15Z" fill="#f4e7d2" stroke="#685548" stroke-width="1.7"/>
        <path d="M-19-30Q-11-29-7-20L-11-8Q-24-8-24-16Z" fill="#9ca789" stroke="#685548" stroke-width="1.25"/>
        <path d="M-22-24Q-17-19-8-21" fill="none" stroke="#e1d6b8" stroke-width="1.15"/>
        <circle cx="-16" cy="-19" r="1.6" fill="#bc694e"/>
        <path d="M10-20Q3-14 4-7L15-12 23-10 19-19Z" fill="#bb7661" stroke="#685548" stroke-width="1.25"/>
        <path d="M7-42C5-52 9-63 14-64C21-63 18-48 17-41Z" fill="#a7775b" stroke="#685548" stroke-width="1.6"/>
        <path d="M12-45C11-53 13-59 15-59C17-56 16-49 15-45Z" fill="#dfa594"/>
        <path d="M-1-32Q-3-43 8-47C22-51 32-40 32-31C36-25 31-20 22-20C11-18 2-23-1-32Z" fill="#f8ecda" stroke="#685548" stroke-width="1.7"/>
        <path d="M7-44Q15-48 22-44L21-38Q15-36 8-38Z" fill="#ba8a6e"/>
        <g>
          <path d="M6-46C-3-51-12-47-18-41C-22-36-19-31-14-32C-7-34-1-40 6-41Z" fill="#aa795e" stroke="#685548" stroke-width="1.6"/>
          <path d="M-15-36Q-7-42 1-44" fill="none" stroke="#dca291" stroke-width="2.1"/>
          {ear_sway}
        </g>
        <ellipse cx="23" cy="-36" rx="1.85" ry="2.25" fill="#57483c"><animate attributeName="ry" values="2.25;2.25;.25;2.25;2.25" keyTimes="0;.48;.5;.52;1" dur="5s" repeatCount="indefinite"/></ellipse>
        <ellipse cx="23" cy="-28" rx="4.2" ry="2.35" fill="#dda591" opacity=".75"/>
        <path d="M31-29q3-1 2 1l-2 1" fill="#8c6055"/>
        {bounce}
      </g>
    </g>'''


def flower(x, y, color='#cb8d7b', scale=1):
    return f'''<g transform="translate({x} {y}) scale({scale})">
      <path d="M0 0Q2-7 0-15M1-5q5-4 7-2M0-8q-6-4-7-2" fill="none" stroke="#788b68" stroke-width="1.3" stroke-linecap="round"/>
      <path d="M0-15c-5 2-7-4-3-5-1-4 5-5 6-1 4 0 5 5 1 6Z" fill="{color}"/>
      <circle cy="-17.4" r="1.5" fill="#f5ddaa"/>
    </g>'''


def render_header():
    body = f'''<path d="M17 52H963" stroke="{LINE}"/>
      <g font-family="monospace">{words(42, 36, 'CHULY / README.md', 12)}</g>
      <rect x="39" y="67" width="902" height="226" rx="19" fill="#f1e8d8"/>
      <defs><clipPath id="hero-window"><rect x="39" y="67" width="902" height="226" rx="19"/></clipPath></defs>
      <g clip-path="url(#hero-window)">
        <circle cx="801" cy="135" r="36" fill="#e8c594"/>
        <path d="M566 230Q634 159 700 185T823 207Q885 213 944 179V294H566Z" fill="#d7dec5"/>
        <path d="M569 260Q652 197 735 220Q833 248 949 198V294H569Z" fill="#a9b69a"/>
        <path d="M652 293Q713 255 797 263Q889 271 947 234V294Z" fill="#c7cfb2"/>
        <path d="M566 284Q672 260 733 283T945 272V296H566Z" fill="#b8c4a6"/>
        <g fill="#839777" stroke="#687e61" stroke-width="2.5" stroke-linecap="round">
          <path d="M888 254v-67m0 35 12-12m-12 1-11-10" fill="none"/>
          <path d="M869 199c-14-5-13-25 1-28 2-20 34-17 36 3 15 4 17 22 4 29-7 4-16 1-22-5-5 3-13 4-19 1Z" stroke="none"/>
          <path d="M600 254v-35m0 17 8-8" fill="none"/>
          <path d="M590 225c-10-3-9-17 1-18 4-10 20-9 22 2 9 4 8 16-2 19-6 2-10-3-13-4-3 2-6 2-8 1Z" stroke="none"/>
        </g>
        {flower(655, 275, '#d4a6a0', .67)}{flower(674, 267, '#edcc94', .55)}{flower(910, 277, '#d7a69a', .68)}
        <path d="M798 269l32-8 23 6-33 9Z" fill="#d59d83" stroke="#8d6d58" stroke-width="1.1"/>
        <path d="M800 266l30-8 21 6-32 8Z" fill="#f4e4cb" stroke="#8d6d58" stroke-width="1.1"/>
        <g transform="translate(755 270) scale(1.13)">{rabbit()}</g>
      </g>
      <rect x="53" y="81" width="874" height="198" rx="13" fill="none" stroke="#d8c9b6" stroke-dasharray="2 5"/>
      <g font-family="monospace" letter-spacing="2.1">{words(77, 119, 'A LITTLE CORNER OF THE INTERNET', 12, INK)}</g>
      {heading(74, 191, 'CHULY', 72)}
      <g font-family="{SERIF}" font-style="italic">{words(79, 223, 'Build slowly. Grow steadily.', 23, '#7b6250')}</g>
      <path d="M79 240H445" stroke="#caba9f"/>
      <g font-family="monospace" letter-spacing="1.1">{words(79, 261, 'SOFTWARE · ENGINEERING · CURIOSITY', 11)}</g>
    '''
    paper('header', 311, body, 'Chuly — Build slowly. Grow steadily.', 'top')


def render_workshop(featured):
    body = f'''<path d="M40 5H940" stroke="{LINE}"/>
      {heading(61, 40, 'The workshop')}
      {words(62, 74, 'Hi, I’m Chuly, a student and developer from Bolivia.')}
      {words(62, 98, 'I build useful software and learn something new with every project.')}
      <rect x="60" y="118" width="861" height="43" rx="7" fill="#f0ece0"/>
      <path d="M62 124v31" stroke="#9daa88" stroke-width="3"/>
      <g font-family="{SERIF}">{words(78, 145, 'Small steps, meaningful work, and a little curiosity every day.', 17)}</g>
      {heading(61, 207, 'Selected projects', 25)}
      {words(919, 204, 'Repositories ↗', 13, INK, 'end')}
    '''
    for index, repo in enumerate(featured):
        x = 60 + index * 435
        description = short(repo.get('description') or 'Public repository', 55)
        body += f'''<rect x="{x}" y="222" width="426" height="67" rx="8" fill="#f5f1e7" stroke="{LINE}"/>
          <circle cx="{x+17}" cy="242" r="5" fill="{MOSS}"/>
          {words(x+30, 248, short(repo['name'], 36), 17, INK, weight='bold')}
          {words(x+16, 273, description, 14)}
        '''
    if not featured:
        body += words(61, 250, 'Public projects will appear here.', 16)
    paper('workshop', 306, body, 'The workshop and selected public projects')


def render_toolbox():
    tools = ('Python', 'Rust', 'Go', 'Java', 'JavaScript', 'PostgreSQL', 'Linux', 'Git', 'n8n')
    colors = ('#e0e6d5', '#ead8ce', '#e9e6cf', '#eee0c6')
    body = heading(61, 38, 'Toolbox', 25)
    x = 60
    for index, tool in enumerate(tools):
        width = 27 + 9 * len(tool)
        body += f'<rect x="{x}" y="53" width="{width}" height="32" rx="7" fill="{colors[index % len(colors)]}"/>'
        body += words(x+width/2, 74, tool, 14, INK, 'middle')
        x += width + 8
    paper('toolbox', 104, body, 'Toolbox — Python, Rust, Go, Java, JavaScript, PostgreSQL, Linux, Git and n8n')


def render_journal(calendar):
    weeks = calendar['weeks']
    counts = {}
    body = f'''{heading(61, 39, 'Growth journal', 25)}
      {words(62, 66, 'A little progress is still progress.', 16)}
      <rect x="60" y="81" width="861" height="180" rx="9" fill="#f1eee3" stroke="{LINE}"/>
      <g font-family="monospace">{words(79, 108, 'CONTRIBUTION GARDEN', 12, INK)}</g>
    '''
    palette = ('#e3e4d6', '#ccd6bc', '#a8ba92', '#82986f', '#5f7b55')
    highest = max((day['contributionCount'] for week in weeks for day in week['contributionDays']), default=0)
    step = min(15.5, 817 / max(1, len(weeks)))
    for column, week in enumerate(weeks):
        for day in week['contributionDays']:
            date = dt.date.fromisoformat(day['date'])
            if date > TODAY:
                continue
            count = day['contributionCount']
            counts[date] = count
            level = min(4, 1 + 3 * count // highest) if count else 0
            x = 80 + column * step
            y = 118 + ((date.weekday() + 1) % 7) * 12
            body += f'<rect x="{x:.2f}" y="{y}" width="{step-2.4:.2f}" height="9.8" rx="2" fill="{palette[level]}"/>'
    body += words(899, 107, f'{sum(counts.values()):,} contributions · last year', 12, INK, 'end')
    body += '''<path d="M79 243C251 229 367 241 474 244S722 231 900 241" fill="none" stroke="#c6c6aa" stroke-width="2" stroke-linecap="round"/>
      <path d="M80 249C233 243 359 254 466 252S713 244 899 249" fill="none" stroke="#ded8c5" stroke-width="1.1" stroke-dasharray="3 7"/>'''
    for x, y, color, scale in ((115, 243, '#c8947f', .61), (375, 249, '#c8947f', .67), (601, 244, '#d3ab71', .63), (854, 244, '#c8947f', .7)):
        body += flower(x, y, color, scale)
    body += f'''<g aria-hidden="true">
      <g transform="scale(.71)">
        <g>
          {rabbit(walking=True)}
          <animateTransform attributeName="transform" type="scale" values="1 1;1 1;.05 1;-1 1;-1 1;-.05 1;1 1" keyTimes="0;.47;.5;.53;.97;.991;1" dur="34s" repeatCount="indefinite"/>
        </g>
      </g>
      <animateMotion path="M109 239 C306 230 634 249 869 239 C634 249 306 230 109 239" keyPoints="0;.5;1" keyTimes="0;.5;1" keySplines=".24 0 .76 1;.24 0 .76 1" calcMode="spline" dur="34s" repeatCount="indefinite"/>
    </g>'''
    paper('growth-journal', 283, body, 'Growth journal — actual GitHub contributions and an animated garden rabbit')


def radio_cover(track, x, y, size, identifier):
    if not track.cover:
        return f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6" fill="#e4e7d7"/>' + words(x+size/2, y+size*.7, '♪', size//2, INK, 'middle')
    return f'''<defs><clipPath id="{identifier}"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6"/></clipPath></defs>
      <image x="{x}" y="{y}" width="{size}" height="{size}" href="{track.cover}" clip-path="url(#{identifier})" preserveAspectRatio="xMidYMid slice"/>'''


def render_radio(playback):
    body = heading(61, 36, 'Village radio', 25)
    body += words(62, 63, 'Quiet music, open notebooks, and a little time to create.')
    tracks = ([playback.current] if playback.current else []) + playback.recent
    tracks = tracks[:3]
    body += f'<rect x="60" y="81" width="861" height="80" rx="8" fill="#f4eee3" stroke="{LINE}"/>'
    for index, track in enumerate(tracks):
        x = 74 + index * 282
        track_title = words(x+52, 117, short(track.name, 25), 14, INK, weight='bold')
        track_artist = words(x+52, 137, short(track.artists, 27), 12)
        body += radio_cover(track, x, 100, 41, f'album-{index}') + track_title + track_artist
    if not tracks:
        body += words(76, 127, 'No recent tracks available.')
    body += f'<path d="M40 192H940" stroke="{LINE}"/>'
    body += f'<g font-family="{SERIF}">{words(490, 222, "Made with care · Always growing.", 16, INK, "middle")}</g>'
    paper('village-radio', 251, body, 'Village radio — recently played Spotify tracks', 'bottom')


def fetch_calendar(login, token):
    query = '''query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
    response = api('https://api.github.com/graphql', token, json.dumps({'query': query, 'variables': {'login': login}}).encode(), {'Content-Type': 'application/json'})
    if response.get('errors'):
        raise RuntimeError('GitHub contribution query failed')
    return response['data']['user']['contributionsCollection']['contributionCalendar']


def fetch_projects(login, token):
    base = f'https://api.github.com/users/{login}'
    profile = api(base, token)
    repos = []
    for page in range(1, 1001):
        results = api(f'{base}/repos?type=owner&per_page=100&page={page}', token)
        repos.extend(results)
        if len(results) < 100:
            break
    _, featured, _ = repository_summary(login, profile, repos)
    return featured


def main():
    login = os.environ['GITHUB_REPOSITORY_OWNER']
    token = os.environ.get('GH_TOKEN')
    render_header()
    render_toolbox()
    jobs = (
        ('Public projects', lambda: render_workshop(fetch_projects(login, token))),
        ('Contribution garden', lambda: render_journal(fetch_calendar(login, os.environ.get('PROFILE_TOKEN') or token))),
        ('Village radio', lambda: render_radio(spotify_widget_playback(os.environ['SPOTIFY_WIDGET_USER']))),
    )
    failed = False
    for label, run in jobs:
        try:
            run()
        except Exception as error:
            print(f'::warning::{label}: {type(error).__name__}')
            failed = True
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
