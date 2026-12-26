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


def coding_station():
    return f'''<g transform="translate(590 82)" aria-hidden="true" stroke-linecap="round" stroke-linejoin="round">
      <ellipse cx="163" cy="188" rx="147" ry="15" fill="#879578" opacity=".25"/>
      <path d="M35 58L156 18L297 58V171L276 190H35Z" fill="#dfc6a6" stroke="#82705d" stroke-width="1.6"/>
      <path d="M276 58l21 0v113l-21 19Z" fill="#bd9d7c" stroke="#82705d" stroke-width="1.4"/>
      <path d="M50 67H276V174H50Z" fill="#f1dbc0"/>
      <path d="M54 106H273M54 132H273M54 157H273" fill="none" stroke="#d8bea1" stroke-width="1"/>
      <path d="M35 174H276l21-10v11l-21 19H35Z" fill="#c6a384" stroke="#82705d" stroke-width="1.4"/>
      <path d="M62 176l-6 13m45-13-4 13m43-13-3 13m39-13 2 13m39-13 6 13m38-13 8 11" fill="none" stroke="#9b7f66" opacity=".6"/>
      <path d="M23 62L147 10l22-2 140 54-12 12L161 28 35 75Z" fill="#788a78" stroke="#596b5c" stroke-width="1.8"/>
      <path d="M46 58L159 17l132 46m-219-7 89-32 101 34m-159-4 58-21 67 22" fill="none" stroke="#a5ad8d" stroke-width="1.3" opacity=".7"/>
      <path d="M37 74l10-4v106H37Zm231-7 10 5v105h-10Z" fill="#ae8f72" stroke="#82705d" stroke-width="1.25"/>
      <path d="M68 116h60v5H68Z" fill="#b89a7b" stroke="#987c64"/>
      <path d="M76 115V94h8v21m3 0V90h7v25m4 0V98h7v17" fill="#9caa89" stroke="#73876c" stroke-width="1.2"/>
      <path d="M112 105h12l-2 11h-8Z" fill="#bd816b"/>
      <path d="M118 105q-9-8-9-13 8 0 10 10 3-11 9-9-1 9-10 12Z" fill="#839775"/>
      <rect x="228" y="77" width="34" height="28" rx="4" fill="#dbe1c8" stroke="#a2886e" stroke-width="1.5"/>
      <path d="M245 78v26m-16-13h32" fill="none" stroke="#a2886e" stroke-width="1.3"/>
      <path d="M113 181q22-12 46 0l-7 7h-32Z" fill="#c6947d" stroke="#8c6d5b" stroke-width="1.2"/>
      <path d="M179 148h108v8H179Zm5 8h5v28h-5Zm91 0h5v28h-5Z" fill="#ad8d70" stroke="#806957" stroke-width="1.4"/>
      <path d="M193 111h58q2 0 2 2v33h-62v-33q0-2 2-2Z" fill="#76857c" stroke="#5e695b" stroke-width="1.3"/>
      <rect x="195" y="114" width="54" height="28" rx="1.5" fill="#455749"/>
      <g id="workshop-code" fill="#e1e9cd" font-family="monospace" font-size="5.7">
        <text x="199" y="122">fn grow() {{</text>
        <text x="199" y="130" fill="#e3bb94">  build();<animate attributeName="opacity" values=".2;1;1;.2" keyTimes="0;.27;.86;1" dur="4.8s" repeatCount="indefinite"/></text>
        <text x="199" y="137">}}</text>
        <rect x="230" y="126" width="2.4" height="5.2"><animate attributeName="opacity" values="1;0;1" keyTimes="0;.5;1" calcMode="discrete" dur=".85s" repeatCount="indefinite"/></rect>
      </g>
      <path d="M191 146h62l8 4q0 3-5 3h-70q-4-1-3-3Z" fill="#cec6af" stroke="#827863" stroke-width="1.1"/>
      <path d="M197 148h48" stroke="#9a927e" stroke-width="1"/>
      <path d="M266 134h10v12q-5 4-10 0Z" fill="#adbd9a" stroke="#829076" stroke-width="1.1"/>
      <path d="M276 135q7-1 6 5-1 4-6 3" fill="none" stroke="#829076" stroke-width="1.1"/>
      <path d="M269 131q-4-5 1-8t1-8m4 15q4-5 0-8" fill="none" stroke="#f8f2e5" stroke-width="1.7" opacity=".5">
        <animateTransform attributeName="transform" type="translate" values="0 2;0 -4;0 -9" dur="3.6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;.75;0" dur="3.6s" repeatCount="indefinite"/>
      </path>
      <g transform="translate(151 182) scale(.96)">{rabbit()}</g>
      <g id="typing-paw">
        <path d="M164 161q4-6 13-8l9-4q6-1 6 3-1 3-6 4l-14 7q-5 2-8-2Z" fill="#f4e7d2" stroke="#685548" stroke-width="1.3"/>
        <animateTransform attributeName="transform" type="translate" values="0 0;1.2 -2.6;0 0;1 -1.6;0 0" dur=".84s" repeatCount="indefinite"/>
      </g>
      {flower(49, 196, '#cb8d7b', .62)}{flower(309, 184, '#dfbe88', .7)}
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
        {coding_station()}
      </g>
      <rect x="53" y="81" width="874" height="198" rx="13" fill="none" stroke="#d8c9b6" stroke-dasharray="2 5"/>
      <g font-family="monospace" letter-spacing="2.1">{words(77, 119, 'A LITTLE CORNER OF THE INTERNET', 12, INK)}</g>
      {heading(74, 191, 'CHULY', 72)}
      <g font-family="{SERIF}" font-style="italic">{words(79, 223, 'Build slowly. Grow steadily.', 23, '#7b6250')}</g>
      <path d="M79 240H445" stroke="#caba9f"/>
      <g font-family="monospace" letter-spacing="1.1">{words(79, 261, 'SOFTWARE · ENGINEERING · CURIOSITY', 11)}</g>
    '''
    paper('header', 311, body, 'Chuly — A rabbit coding in the garden workshop', 'top')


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


def harvest_scene(plot_x):
    # The plot is aligned with the most active contribution week.
    carrot_x = plot_x - 31
    stop = carrot_x - 34
    cycle = '36s'
    body = f'''<g transform="translate({plot_x:.2f} 270)" aria-hidden="true" stroke-linejoin="round">
      <path d="M-74 2 0-39 78 2 4 43Z" fill="#9b795d" stroke="#98785e" stroke-width="1.2"/>
      <path d="M-74-3 0-44 78-3 4 38Z" fill="#ba9977" stroke="#98785e" stroke-width="1.3"/>
      <path d="M-50-16l78 41m-53-54 78 41M-49 10l74-41m-49 54 74-41" fill="none" stroke="#9d7c60" stroke-width="1.2" opacity=".68"/>
      <path d="M-52-9q9-7 17-3m11-19q9-6 16-1m30 3q10-3 16 4m6 14q9-1 16 5m-32 22q8-4 16 0m-62 8q11-3 18 2" fill="none" stroke="#d4b28f" stroke-width="1.4"/>
      {flower(-11, -18, '#e3c083', .71)}{flower(42, -6, '#c98877', .8)}{flower(13, 17, '#e3c083', .65)}
      <path d="M-44 6q10-7 23-1" fill="none" stroke="#8b6c53" stroke-width="1.6" stroke-linecap="round"/>
    </g>
    <g transform="translate({carrot_x:.2f} 274)">
      <path d="M23 2q0-21 12-21T47 2" fill="none" stroke="#92735b" stroke-width="1.7"/>
      <defs><clipPath id="carrot-emergence"><rect x="-7" y="-65" width="57" height="68"/></clipPath></defs>
      <g clip-path="url(#carrot-emergence)">
        <g id="harvest-carrot">
          <path d="M-5-4Q1-9 6-3Q7 4-2 15Q-6 9-5-4Z" fill="#d88b60" stroke="#a6684e" stroke-width="1.15"/>
          <path d="M-2 2l5 1m-5 4 2 1" stroke="#b87956" stroke-width="1.15" stroke-linecap="round"/>
          <path d="M1-6Q-8-9-6-15Q0-15 2-8Q2-19 7-19Q10-14 4-7Q11-14 13-10Q11-5 1-6Z" fill="#738a61" stroke="#607755" stroke-width="1"/>
          <animateTransform attributeName="transform" type="translate" values="0 0;0 0;3 -36;19 -45;33 0;33 0" keyTimes="0;.47;.51;.55;.61;1" dur="{cycle}" repeatCount="indefinite"/>
        </g>
      </g>
      <path d="M21-1h28l-4 14H25Z" fill="#cba170" stroke="#967255" stroke-width="1.3"/>
      <path d="M24 3h23m-22 5h20m-15-8 2 13m7-13-1 13" fill="none" stroke="#ad855f" stroke-width="1.1"/>
    </g>'''
    body += f'''<g id="garden-harvester" transform="translate(110 282)" aria-hidden="true">
      <animateTransform attributeName="transform" type="translate" values="110 282;{stop:.2f} 279;{stop:.2f} 279;110 282;110 282" keyTimes="0;.40;.70;.985;1" keySplines=".28 0 .77 1;0 0 1 1;.24 0 .78 1;0 0 1 1" calcMode="spline" dur="{cycle}" repeatCount="indefinite"/>
      <g transform="scale(.86)">
        <g>
          <animateTransform attributeName="transform" type="scale" values="1 1;1 1;.06 1;-1 1;-1 1;-.06 1;1 1" keyTimes="0;.665;.683;.70;.985;.995;1" dur="{cycle}" repeatCount="indefinite"/>
          <g>
            {rabbit(walking=True)}
            <animate attributeName="opacity" values="1;0;1;1" keyTimes="0;.40;.70;1" calcMode="discrete" dur="{cycle}" repeatCount="indefinite"/>
          </g>
          <g opacity="0">
            <animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.40;.70;1" calcMode="discrete" dur="{cycle}" repeatCount="indefinite"/>
            <g>
              {rabbit()}
              <path d="M15-16q7-7 21-3l7 2q3 2 0 4l-17 3q-10 2-11-6Z" fill="#f8ecda" stroke="#685548" stroke-width="1.5"/>
              <animateTransform attributeName="transform" type="rotate" values="0 9 0;0 9 0;24 9 0;24 9 0;-5 9 0;0 9 0;0 9 0" keyTimes="0;.42;.47;.50;.56;.65;1" dur="{cycle}" repeatCount="indefinite"/>
            </g>
          </g>
        </g>
      </g>
    </g>'''
    return body


def empty_garden_walk():
    return f'''<g transform="translate(109 282)" aria-hidden="true">
      <g>
        <g transform="scale(.86)">
          <g>
            {rabbit(walking=True)}
            <animateTransform attributeName="transform" type="scale" values="1 1;1 1;.05 1;-1 1;-1 1;-.05 1;1 1" keyTimes="0;.47;.5;.53;.97;.991;1" dur="34s" repeatCount="indefinite"/>
          </g>
        </g>
        <animateMotion path="M0 0 Q400-8 760 0 Q400-8 0 0" keyPoints="0;.5;1" keyTimes="0;.5;1" keySplines=".24 0 .76 1;.24 0 .76 1" calcMode="spline" dur="34s" repeatCount="indefinite"/>
      </g>
    </g>'''


def render_journal(calendar):
    weeks = calendar['weeks']
    week_totals = [0] * len(weeks)
    body = f'''{heading(61, 39, 'Growth journal', 25)}
      {words(62, 66, 'A little progress is still progress.', 16)}
      <rect x="60" y="81" width="861" height="244" rx="9" fill="#f1eee3" stroke="{LINE}"/>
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
            week_totals[column] += count
            level = min(4, 1 + 3 * count // highest) if count else 0
            x = 80 + column * step
            y = 118 + ((date.weekday() + 1) % 7) * 12
            body += f'<rect x="{x:.2f}" y="{y}" width="{step-2.4:.2f}" height="9.8" rx="2" fill="{palette[level]}"/>'
    total = sum(week_totals)
    body += words(899, 107, f'{total:,} contributions · last year', 12, INK, 'end')
    body += '''<rect x="72" y="208" width="836" height="107" rx="7" fill="#e1e5cf"/>
      <path d="M76 303Q182 257 276 289T459 294Q529 274 600 297T797 298Q859 275 903 291v19H76Z" fill="#d4ddbf" opacity=".76"/>
      <path d="M88 288C259 267 410 292 596 282S799 278 892 288" fill="none" stroke="#b9c4a1" stroke-width="2" stroke-linecap="round"/>
      <path d="M88 295C254 279 409 298 598 290S810 290 891 294" fill="none" stroke="#c5ceb0" stroke-width="1.3" stroke-dasharray="3 7"/>
      <path d="M110 309v-16m20 14v-17m20 15v-17m20 15v-18m-60 8 60-7m-60 13 60-7" fill="none" stroke="#b09b7e" stroke-width="2.1" stroke-linecap="round"/>'''
    for x, y, color, scale in ((107, 272, '#c8947f', .68), (313, 304, '#c8947f', .67), (535, 257, '#d3ab71', .7), (891, 302, '#c8947f', .65)):
        body += flower(x, y, color, scale)
    if total:
        peak_week = max(range(len(weeks)), key=week_totals.__getitem__)
        peak_x = 80 + (peak_week + .5) * step
        plot_x = max(248, min(824, peak_x))
        body += f'<path d="M{peak_x:.2f} 201Q{peak_x:.2f} 218 {plot_x:.2f} 229" stroke="#889b75" stroke-width="1.15" stroke-dasharray="2 4" opacity=".65" fill="none"/>'
        body += harvest_scene(plot_x)
    else:
        body += empty_garden_walk()
    paper('growth-journal', 346, body, 'Growth journal — actual GitHub contributions and a rabbit harvesting carrots')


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
