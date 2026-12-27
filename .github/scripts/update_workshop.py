import datetime as dt
import math
from dataclasses import dataclass
import json
import os
from random import Random
from xml.sax.saxutils import escape

from update_profile import api, profile_language_data, repository_summary, save_svg, short, spotify_widget_playback, txt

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


def rabbit(motion=None, duration=1, eased=True):
    # The head, ears, feet and tail move independently around local pivots.
    motion = motion or {}

    def move(part, transform='translate', attribute='transform'):
        frames = motion.get(part)
        return timed_animation(attribute, frames, duration, transform, eased) if frames else ''

    paws = ''
    for part, x in (('back_foot', -18), ('front_foot', 12)):
        paws += f'''<g transform="translate({x} -8)"><g>
          <path d="M-5-4Q-7 3-3 7H5Q10 6 6 2L4-4Z" fill="#e3cbb1" stroke="#685548" stroke-width="1.5"/>
          {move(part)}
        </g></g>'''
    return f'''<g stroke-linecap="round" stroke-linejoin="round">
      <ellipse cx="-4" cy="1" rx="35" ry="4.5" fill="#788a69" opacity=".27"/>
      {paws}
      <g>
        {move('body')}
        <g>
          <circle cx="-32" cy="-15" r="8" fill="#f8ecda" stroke="#685548" stroke-width="1.6"/>
          {move('tail', 'rotate')}
        </g>
        <path d="M-31-15C-32-27-20-35-9-32C7-32 16-24 13-13C11-4-2-4-14-5C-24-5-31-9-31-15Z" fill="#f4e7d2" stroke="#685548" stroke-width="1.7"/>
        <path d="M-19-30Q-11-29-7-20L-11-8Q-24-8-24-16Z" fill="#9ca789" stroke="#685548" stroke-width="1.25"/>
        <path d="M-22-24Q-17-19-8-21" fill="none" stroke="#e1d6b8" stroke-width="1.15"/>
        <circle cx="-16" cy="-19" r="1.6" fill="#bc694e"/>
        <path d="M10-20Q3-14 4-7L15-12 23-10 19-19Z" fill="#bb7661" stroke="#685548" stroke-width="1.25"/>
        <g>
          {move('head', 'rotate')}
          <g>
            <path d="M7-42C5-52 9-63 14-64C21-63 18-48 17-41Z" fill="#a7775b" stroke="#685548" stroke-width="1.6"/>
            <path d="M12-45C11-53 13-59 15-59C17-56 16-49 15-45Z" fill="#dfa594"/>
            {move('upright_ear', 'rotate')}
          </g>
          <path d="M-1-32Q-3-43 8-47C22-51 32-40 32-31C36-25 31-20 22-20C11-18 2-23-1-32Z" fill="#f8ecda" stroke="#685548" stroke-width="1.7"/>
          <path d="M7-44Q15-48 22-44L21-38Q15-36 8-38Z" fill="#ba8a6e"/>
          <g>
            <path d="M6-46C-3-51-12-47-18-41C-22-36-19-31-14-32C-7-34-1-40 6-41Z" fill="#aa795e" stroke="#685548" stroke-width="1.6"/>
            <path d="M-15-36Q-7-42 1-44" fill="none" stroke="#dca291" stroke-width="2.1"/>
            {move('lop_ear', 'rotate')}
          </g>
          <ellipse cx="23" cy="-36" rx="1.85" ry="2.25" fill="#57483c"><animate attributeName="ry" values="2.25;2.25;.3;2.25;2.25" keyTimes="0;.64;.652;.667;1" dur="5.6s" repeatCount="indefinite"/></ellipse>
          <ellipse cx="23" cy="-28" rx="4.2" ry="2.35" fill="#dda591" opacity=".75"/>
          <path d="M31-29q3-1 2 1l-2 1" fill="#8c6055">{move('nose')}</path>
        </g>
        <g opacity="0">
          <path d="M13-13q7-6 14-4l7 3q3 2 0 4l-12 3q-8 2-9-6Z" fill="#f8ecda" stroke="#685548" stroke-width="1.4"/>
          {move('reach')}
          {move('reach_opacity', None, 'opacity')}
        </g>
      </g>
    </g>'''


def rabbit_front():
    # A three-quarter turn briefly shows the chest, nose and both paws.
    return '''<g stroke="#685548" stroke-width="1.5" stroke-linejoin="round">
      <ellipse cx="0" cy="1" rx="24" ry="4" fill="#788a69" opacity=".27" stroke="none"/>
      <ellipse cx="-10" cy="-4" rx="7" ry="5" fill="#e3cbb1"/>
      <ellipse cx="10" cy="-4" rx="7" ry="5" fill="#e3cbb1"/>
      <path d="M-18-10Q-25-28 0-32Q25-28 18-10Q14-4 0-4Q-14-4-18-10Z" fill="#f4e7d2"/>
      <path d="M-15-19Q0-12 15-19L10-10 1-14-4-8Z" fill="#bb7661"/>
      <path d="M-6-41Q-14-63-7-64Q0-63 2-42Z" fill="#a7775b"/>
      <path d="M3-44Q16-55 21-47Q24-40 14-41Z" fill="#aa795e"/>
      <path d="M-21-29Q-22-47 0-48Q22-47 22-29Q20-20 0-20Q-20-20-21-29Z" fill="#f8ecda"/>
      <path d="M-9-45Q0-49 9-45L6-39H-6Z" fill="#ba8a6e" stroke="none"/>
      <circle cx="-8" cy="-34" r="1.8" fill="#57483c" stroke="none"/><circle cx="8" cy="-34" r="1.8" fill="#57483c" stroke="none"/>
      <ellipse cx="-11" cy="-27" rx="3.3" ry="1.8" fill="#dda591" stroke="none"/><ellipse cx="11" cy="-27" rx="3.3" ry="1.8" fill="#dda591" stroke="none"/>
      <path d="M-2.5-28Q0-30 2.5-28L0-25Z" fill="#8c6055" stroke="none"/>
    </g>'''


def flower(x, y, color='#cb8d7b', scale=1):
    return f'''<g transform="translate({x} {y}) scale({scale})">
      <path d="M0 0Q2-7 0-15M1-5q5-4 7-2M0-8q-6-4-7-2" fill="none" stroke="#788b68" stroke-width="1.3" stroke-linecap="round"/>
      <path d="M0-15c-5 2-7-4-3-5-1-4 5-5 6-1 4 0 5 5 1 6Z" fill="{color}"/>
      <circle cy="-17.4" r="1.5" fill="#f5ddaa"/>
    </g>'''


def isometric(x, y, z=0):
    return x - y, (x + y) * .47 - z


def projected_points(vertices):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in (isometric(*point) for point in vertices))


def iso_face(vertices, fill, stroke='#6f6455', width=1.15):
    return f'<polygon points="{projected_points(vertices)}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>'


def iso_line(vertices, stroke, width=1):
    return f'<polyline points="{projected_points(vertices)}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>'


def iso_block(x, y, width, depth, base, top, colors):
    right, front = x + width, y + depth
    upper, near, side = colors
    return (
        iso_face([(x, front, base), (right, front, base), (right, front, top), (x, front, top)], near)
        + iso_face([(right, y, base), (right, front, base), (right, front, top), (right, y, top)], side)
        + iso_face([(x, y, top), (right, y, top), (right, front, top), (x, front, top)], upper)
    )


def flecks(x, y, width, height, seed, number=110):
    # Tiny fixed flecks make the paper and grass feel drawn without flickering.
    rng = Random(seed)
    shades = ('#fff4cf', '#9c9c73', '#f4eddc')
    paths = [[] for _ in shades]
    for index in range(number):
        px = int(x + rng.randrange(width))
        py = int(y + rng.randrange(height))
        size = rng.choice((1, 1, 2, 3))
        paths[index % len(shades)].append(f'M{px} {py}h{size}v1h-{size}Z')
    return ''.join(f'<path d="{" ".join(marks)}" fill="{shade}" opacity=".29"/>' for marks, shade in zip(paths, shades))


def coding_station():
    body = '''<g transform="translate(751 154) scale(.98)" aria-hidden="true">
      <ellipse cx="-14" cy="103" rx="154" ry="25" fill="#71846d" opacity=".22"/>
      <path d="M-143 102q24-9 68-8t66 12-31 17-117-7Z" fill="#c9c9a5"/>
    '''
    body += iso_block(-10, 80, 137, 61, -6, 1, ('#ba9977', '#9c7b62', '#896e59'))
    for y in range(87, 141, 8):
        body += iso_line([(-10, y, 1), (127, y, 1)], '#9c7c61', .8)
    for x, y in ((5, 112), (37, 122), (69, 136), (99, 96)):
        body += iso_line([(x, y, 1.3), (x+12, y, 1.3)], '#d4b397', .9)

    body += iso_face([(0, 86, 0), (114, 86, 0), (114, 86, 68), (0, 86, 68)], '#dbc29e')
    body += iso_face([(114, 0, 0), (114, 86, 0), (114, 86, 68), (114, 0, 68)], '#bb9b79')
    for height in range(8, 68, 8):
        body += iso_line([(0, 86, height), (114, 86, height), (114, 0, height)], '#ad8c6d', .72)
    body += iso_line([(0, 86, 1), (0, 86, 68)], '#826a55', 4)
    body += iso_line([(114, 86, 1), (114, 86, 68)], '#826a55', 4)
    body += iso_face([(13, 86.8, 0), (42, 86.8, 0), (42, 86.8, 52), (13, 86.8, 52)], '#89937c', '#756651', 1.7)
    body += iso_face([(17, 87, 32), (38, 87, 32), (38, 87, 47), (17, 87, 47)], '#d6debd', '#6b7967')
    body += iso_line([(34, 87.3, 24), (38, 87.3, 24)], '#ead3a2', 2.2)
    body += iso_face([(114.5, 25, 25), (114.5, 59, 25), (114.5, 59, 52), (114.5, 25, 52)], '#d4dabb', '#716953', 2)
    body += iso_line([(114.8, 42, 25), (114.8, 42, 52)], '#807862', 1.2)
    body += iso_line([(114.8, 25, 38), (114.8, 59, 38)], '#807862', 1.2)
    body += iso_block(111, 22, 11, 40, 21, 24, ('#a7886b', '#8c735e', '#806858'))
    body += iso_face([(114, 0, 68), (114, 42, 105), (114, 86, 68)], '#bc9b78')

    body += iso_face([(-9, -10, 67), (124, -10, 67), (124, 42, 105), (-9, 42, 105)], '#8b9c88')
    roof_colors = ('#718578', '#829383', '#798d80', '#889887', '#6e8074')
    for row in range(5):
        far_y, near_y = 42 + row * 10.8, 42 + (row+1) * 10.8
        far_z, near_z = 105 - row * 7.6, 105 - (row+1) * 7.6
        for column in range(9):
            x = -9 + column * 14.8
            body += iso_face(
                [(x, far_y, far_z), (x+14.8, far_y, far_z), (x+14.8, near_y, near_z), (x, near_y, near_z)],
                roof_colors[(row * 3 + column * 2) % len(roof_colors)], '#617165', .62,
            )
    body += iso_line([(-9, 42, 105.3), (124, 42, 105.3)], '#a7b18f', 2.3)
    body += iso_line([(-9, 96, 67), (124, 96, 67)], '#5f6b5d', 2.2)
    body += iso_line([(124, -10, 67), (124, 42, 105), (124, 96, 67)], '#5f6b5d', 1.5)
    body += iso_block(88, 14, 14, 12, 89, 119, ('#b68a72', '#a27a64', '#8c705c'))
    body += iso_block(86, 12, 18, 16, 117, 122, ('#c5a286', '#a9826c', '#94745e'))

    # Cedar workbench and the little laptop on its porch.
    for x, y in ((76, 102), (107, 102), (76, 128), (107, 128)):
        body += iso_block(x, y, 3, 3, 1, 26, ('#a88769', '#96765d', '#826953'))
    body += iso_block(71, 98, 42, 34, 25, 29, ('#ceaf8e', '#aa8869', '#97785f'))
    body += iso_face([(78, 106, 29.6), (104, 106, 29.6), (104, 122, 29.6), (78, 122, 29.6)], '#d4cbb5', '#817966')
    for y in (111, 114, 117):
        body += iso_line([(82, y, 29.9), (100, y, 29.9)], '#998f7b', .9)
    body += iso_face([(78, 106, 29.6), (104, 106, 29.6), (104, 106, 51), (78, 106, 51)], '#6c7b72', '#565f55')
    body += iso_face([(80, 106.3, 32), (102, 106.3, 32), (102, 106.3, 49), (80, 106.3, 49)], '#3e5248', '#6e8272', .75)
    for begin, end, height, color in ((82, 94, 45, '#ddc796'), (84, 100, 41, '#aec6a3'), (84, 92, 37, '#e4ceae')):
        body += iso_line([(begin, 106.5, height), (end, 106.5, height)], color, 1)
    px, py = isometric(95, 106.7, 37)
    body += f'<rect x="{px:.1f}" y="{py-1.1:.1f}" width="2.2" height="2.4" fill="#f2db9c"><animate attributeName="opacity" values="1;0;1" keyTimes="0;.53;1" calcMode="discrete" dur=".9s" repeatCount="indefinite"/></rect>'
    cup_x, cup_y = isometric(109, 124, 29)
    body += f'''<g transform="translate({cup_x:.1f} {cup_y:.1f})">
      <path d="M-4-7h8v7q-4 3-8 0Z" fill="#a1ac88" stroke="#726e55"/><ellipse cy="-7.2" rx="4" ry="1.7" fill="#e3c79c" stroke="#726e55"/>
      <path d="M4-6q6-2 5 2-1 3-5 2" fill="none" stroke="#726e55"/>
      <path d="M0-11q-4-4 0-8" fill="none" stroke="#ffefda" opacity=".5">
        <animateTransform attributeName="transform" type="translate" values="0 2;1 -4;-.4 -8" keyTimes="0;.54;1" keySplines=".25 .15 .7 1;.25 0 .7 1" calcMode="spline" dur="3.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;.75;0" dur="3.2s" repeatCount="indefinite"/>
      </path>
    </g>'''
    bunny_x, bunny_y = isometric(61, 124, 2)
    typing_cycle = 7.8
    focus = {
        'body': [(0, '0 0'), (1.9, '.5 -.7'), (3.2, '-.4 0'), (4.5, '.5 -.8'), (7.8, '0 0')],
        'head': [(0, '-2 7 -23'), (1.3, '2 7 -23'), (2.45, '-6 7 -23'), (2.94, '-5 7 -23'), (3.6, '2 7 -23'), (5.1, '1 7 -23'), (6.6, '-4 7 -23'), (7.8, '-2 7 -23')],
        'upright_ear': [(0, '0 10 -44'), (2.62, '5 10 -44'), (3.16, '-3 10 -44'), (4.2, '0 10 -44'), (6.71, '4 10 -44'), (7.8, '0 10 -44')],
        'lop_ear': [(0, '0 5 -43'), (2.73, '-4 5 -43'), (3.25, '3 5 -43'), (4.3, '0 5 -43'), (6.77, '-3 5 -43'), (7.8, '0 5 -43')],
    }
    body += f'<g transform="translate({bunny_x:.1f} {bunny_y:.1f}) scale(.76)">{rabbit(focus, typing_cycle)}</g>'
    # Alternating reaches and brief pauses keep the hands near the keys.
    strokes = ((.35, .77, 1.26, 1.82, 3.38, 3.87, 4.54, 5.16, 6.71),
               (.54, 1.03, 1.48, 2.07, 3.62, 4.16, 4.81, 5.39, 6.96))
    for index, keys in enumerate(strokes):
        taps = [(0, '0 0'), (typing_cycle, '0 0')]
        for key in keys:
            taps.extend(((key-.12, '0 0'), (key-.04, '.65 -1.55'), (key+.065, '1 .32'), (key+.15, '0 0')))
        body += f'''<g transform="translate({index*3.4} {index*2.3})"><g id="typing-paw-{index}">
          <path d="M-44 76q6-7 16-7 4-1 5 1-1 4-7 5l-8 4q-4 2-6-3Z" fill="#f4e7d2" stroke="#685548" stroke-width="1.2"/>
          {timed_animation('transform', taps, typing_cycle, 'translate')}
        </g></g>'''
    body += iso_block(-5, 108, 16, 13, 1, 11, ('#bb9b78', '#9d8263', '#8c7059'))
    plant_x, plant_y = isometric(4, 115, 11)
    body += flower(plant_x, plant_y, '#d7a28a', .77)
    body += flower(109, 111, '#e5c38e', .62) + flower(-136, 111, '#d6a08d', .68)
    return body + '</g>'


def render_header():
    body = f'''<path d="M17 52H963" stroke="{LINE}"/>
      <g font-family="monospace">{words(42, 36, 'CHULY / README.md', 12)}</g>
      <rect x="39" y="67" width="902" height="226" rx="19" fill="#f1e8d8"/>
      <defs><clipPath id="hero-window"><rect x="39" y="67" width="902" height="226" rx="19"/></clipPath></defs>
      <g clip-path="url(#hero-window)">
        <circle cx="884" cy="116" r="29" fill="#e8c594"/>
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
        {flecks(553, 93, 384, 203, 21, 180)}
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


def render_languages(entries, private, updated):
    metadata = escape(json.dumps({'entries': entries, 'private': private, 'updated': updated.isoformat()}, ensure_ascii=False))
    body = f'''<metadata id="language-data">{metadata}</metadata>
      {heading(61, 38, 'Languages', 25)}
      {words(62, 64, 'Share of source code by bytes.', 15)}
      <rect x="60" y="83" width="861" height="196" rx="9" fill="#f4efe4" stroke="{LINE}"/>
      <circle cx="205" cy="181" r="66" fill="none" stroke="#e4dccb" stroke-width="24"/>
      <circle cx="205" cy="181" r="51" fill="#faf6ed" stroke="#e1d8c6"/>
      {flower(205, 201, '#d3a285', 1.75)}
      <path d="M320 101V261" fill="none" stroke="#e3d9c7"/>
    '''
    colors = ('#71865e', '#bc806b', '#b79455', '#8b9c89', '#a5988b')
    offset = 0
    first_row = 187 - (len(entries) - 1) * 16
    for index, (name, percent) in enumerate(entries):
        color = colors[index]
        gap = min(.9, percent * .22) if len(entries) > 1 else 0
        segment = percent - gap
        start = offset + gap / 2
        duration = 1.35 + index * .08
        body += f'''<circle cx="205" cy="181" r="66" fill="none" stroke="{color}" stroke-width="24" pathLength="100"
          stroke-dasharray="{segment:.5f} 100" stroke-dashoffset="{-start:.5f}" transform="rotate(-90 205 181)">
          <animate attributeName="stroke-dasharray" from="0 100" to="{segment:.5f} 100" dur="{duration:.2f}s"
            calcMode="spline" keyTimes="0;1" keySplines=".24 0 .63 1" fill="freeze"/>
        </circle>'''
        y = first_row + index * 32
        label = 'Shell (Bash)' if name == 'Shell' else name
        percentage = '<0.1%' if percent < .05 else f'{percent:.1f}%'
        body += f'<circle cx="351" cy="{y-5}" r="5.5" fill="{color}"/>'
        body += words(367, y, short(label, 32), 16, INK)
        body += words(890, y, percentage, 16, INK, 'end', 'bold')
        if index + 1 < len(entries):
            body += f'<path d="M346 {y+11}H891" stroke="#e7dece"/>'
        offset += percent
    if not entries:
        body += words(347, 187, 'No source code found.', 16)
    scope = 'Public and private repositories' if private else 'Public repositories'
    body += words(902, 303, f'{scope} · Updated {updated.isoformat()}', 12, MUTED, 'end')
    paper('languages', 323, body, 'Source code language percentages')


@dataclass(frozen=True)
class Carrot:
    day: dt.date
    count: int
    x: float
    y: float


@dataclass
class GardenVisit:
    carrot: Carrot
    action: str
    facing: int
    point: tuple[float, float]
    start: float = 0
    hold: float = 0
    travel: float = 0
    distance: float = 0


def frame_times(frames, duration):
    return ';'.join(f'{time / duration:.6f}' for time, _ in frames)


def timed_animation(attribute, frames, duration, transform=None, eased=True):
    frames = sorted(dict(frames).items())
    # A constant stretch only needs its first and last keys.
    frames = [frame for index, frame in enumerate(frames)
              if index in (0, len(frames)-1) or frames[index-1][1] != frame[1] or frames[index+1][1] != frame[1]]
    values = ';'.join(str(value) for _, value in frames)
    element = 'animateTransform' if transform else 'animate'
    axis = f' type="{transform}"' if transform else ''
    interpolation = ' calcMode="linear"'
    if eased:
        splines = ';'.join(['.28 0 .72 1'] * (len(frames) - 1))
        interpolation = f' calcMode="spline" keySplines="{splines}"'
    return (f'<{element} attributeName="{attribute}"{axis} values="{values}"'
            f' keyTimes="{frame_times(frames, duration)}"{interpolation}'
            f' dur="{duration:.3f}s" repeatCount="indefinite"/>')


def route_leg(start, end, direction):
    # Measure the curved route so the character pauses beside the actual carrot.
    dx, dy = end[0] - start[0], end[1] - start[1]
    rise = direction * min(13, 3 + math.hypot(dx, dy) * .12)
    if start == end:
        controls = ((start[0] + 6, start[1] + rise), (start[0] - 6, start[1] + rise))
    else:
        controls = (
            (start[0] + dx*.29, min(265, max(131, start[1] + dy*.28 + rise))),
            (start[0] + dx*.72, min(265, max(131, start[1] + dy*.73 + rise))),
        )
    a, b = controls
    previous = start
    length = 0
    for index in range(1, 41):
        t = index / 40
        u = 1 - t
        point = tuple(u**3*p + 3*u*u*t*q + 3*u*t*t*r + t**3*s for p, q, r, s in zip(start, a, b, end))
        length += math.dist(previous, point)
        previous = point
    command = f'C{a[0]:.2f} {a[1]:.2f} {b[0]:.2f} {b[1]:.2f} {end[0]:.2f} {end[1]:.2f}'
    return command, length


def make_tour(carrots):
    rng = Random(TODAY.toordinal() + sum(carrot.count for carrot in carrots))
    selected = rng.sample(carrots, k=min(6, len(carrots)))
    if len(selected) == 1:
        selected *= 2
    actions = ['sniff', 'dig'] + [rng.choice(('sniff', 'dig')) for _ in selected[2:]]
    rng.shuffle(actions)
    visits = []
    for index, (carrot, action) in enumerate(zip(selected, actions)):
        facing = 1 if carrot.x >= selected[index-1].x else -1
        if carrot.x < 114:
            facing = -1
        elif carrot.x > 862:
            facing = 1
        point = (carrot.x - facing * 20.5, carrot.y + 17)
        visits.append(GardenVisit(carrot, action, facing, point, hold=rng.uniform(2.05, 2.55)))

    legs = [route_leg(visit.point, visits[(index+1) % len(visits)].point, rng.choice((-1, 1)))
            for index, visit in enumerate(visits)]
    total_path = sum(length for _, length in legs)
    traveled = 0
    elapsed = 0
    waypoints = [(0, 0)]
    for visit, (_, length) in zip(visits, legs):
        visit.start = elapsed
        visit.distance = length
        visit.travel = max(.87, length / 59 + .4)
        elapsed += visit.hold
        waypoints.append((elapsed, traveled / total_path))
        traveled += length
        elapsed += visit.travel
        waypoints.append((elapsed, traveled / total_path))
    x, y = visits[0].point
    path = f'M{x:.2f} {y:.2f} ' + ' '.join(command for command, _ in legs)
    return visits, path, waypoints, elapsed


def smoothstep(value):
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def gesture(keys, time):
    for (start, low), (end, high) in zip(keys, keys[1:]):
        if time <= end:
            return low + (high - low) * smoothstep((time - start) / (end - start))
    return keys[-1][1]


def footfall(phase, strength):
    phase %= 1
    if phase < .62:
        x = 6.8 * math.cos(math.pi * phase / .62)
        y = 0
    else:
        swing = (phase - .62) / .38
        x = -6.8 * math.cos(math.pi * swing)
        y = -4.8 * math.sin(math.pi * swing)**1.35
    return f'{x*strength:.2f} {y*strength:.2f}'


def garden_motion(visits, duration):
    parts = ('back_foot', 'front_foot', 'body', 'head', 'upright_ear', 'lop_ear',
             'tail', 'nose', 'reach', 'reach_opacity')
    motion = {part: [] for part in parts}
    side, profile_opacity, front_opacity = [], [], []
    samples = max(2, math.ceil(duration * 24))
    index = 0
    for frame in range(samples + 1):
        time = duration * frame / samples
        while index + 1 < len(visits) and time >= visits[index+1].start:
            index += 1
        visit = visits[index]
        next_visit = visits[(index+1) % len(visits)]
        local = time - visit.start
        departure = visit.hold
        travel = min(1, max(0, (local-departure) / visit.travel))
        phase = visit.distance * smoothstep(travel) / 23
        strength = math.sin(math.pi * travel)**.72
        bounce = abs(math.sin(math.tau * phase))
        sway = math.sin(math.tau * phase)
        breath = .48 * (1 - math.cos(math.tau * time * round(duration/3.1) / duration)) / 2
        head = -1.9 * strength * sway
        yaw = float(visit.facing if local < departure else next_visit.facing)
        if visit.facing != next_visit.facing and departure-.23 < local < departure+.23:
            turn = smoothstep((local-departure+.23) / .46)
            yaw = visit.facing * math.cos(math.pi * turn)
        profile = smoothstep(abs(yaw) / .75)
        reach = 0
        reach_opacity = 0
        nose = 0
        if local < departure:
            if visit.action == 'sniff':
                head = gesture(((0,0),(.26,3),(.5,11),(.69,8),(.91,13),(1.14,8),(1.32,11),(1.67,5),(departure,0)), local)
                nose = gesture(((0,0),(.41,0),(.53,1.3),(.66,0),(.81,1.25),(.95,0),(1.18,1.1),(1.38,0)), local)
            else:
                head = gesture(((0,0),(.29,6),(.56,17),(.77,10),(1.02,19),(1.21,12),(1.44,9),(departure,0)), local)
                reach = gesture(((0,0),(.32,0),(.62,5.7),(.78,1.2),(1.07,6.3),(1.26,1.4),(1.53,0)), local)
                reach_opacity = gesture(((0,0),(.32,0),(.48,1),(1.31,1),(1.6,0)), local)
        body_x = max(0, head) * .075
        body_y = -breath - strength * (.35 + 1.15 * bounce) + max(0, head) * .037
        sample = {
            'back_foot': footfall(phase, strength),
            'front_foot': footfall(phase+.5, strength),
            'body': f'{body_x:.2f} {body_y:.2f}',
            'head': f'{head:.2f} 7 -23',
            'upright_ear': f'{2.8*strength*sway-head*.22:.2f} 10 -44',
            'lop_ear': f'{-3.4*strength*sway-head*.31:.2f} 5 -43',
            'tail': f'{3.7*strength*sway:.2f} -28 -16',
            'nose': f'{nose:.2f} {-nose*.24:.2f}',
            'reach': f'{reach:.2f} {reach*.73:.2f}',
            'reach_opacity': f'{reach_opacity:.3f}',
        }
        for part, value in sample.items():
            motion[part].append((time, value))
        side.append((time, f'{yaw:.4f} 1'))
        profile_opacity.append((time, f'{profile:.3f}'))
        front_opacity.append((time, f'{1-profile:.3f}'))
    return motion, side, profile_opacity, front_opacity


def calendar_rabbit(visits, path, waypoints, duration):
    motion, side, profile, front = garden_motion(visits, duration)
    points = ';'.join(f'{point:.6f}' for _, point in waypoints)
    # These control points match smoothstep, which also drives the paws.
    ease = ';'.join(['0 0 1 1;.333333 0 .666667 1'] * len(visits))
    return f'''<g id="calendar-rabbit" aria-hidden="true">
      <animateMotion path="{path}" keyPoints="{points}" keyTimes="{frame_times(waypoints, duration)}" keySplines="{ease}" calcMode="spline" dur="{duration:.3f}s" repeatCount="indefinite"/>
      <g transform="scale(.64)">
        <g>
          {timed_animation('transform', side, duration, 'scale', eased=False)}
          {timed_animation('opacity', profile, duration, eased=False)}
          {rabbit(motion, duration, eased=False)}
        </g>
        <g opacity="0">
          {timed_animation('opacity', front, duration, eased=False)}
          {rabbit_front()}
        </g>
      </g>
    </g>'''


def carrot_icon(carrot, visits, duration, highest):
    palette = ('#dbaa83', '#d69a6a', '#c98256', '#b96d46')
    level = min(3, 3 * carrot.count // highest)
    dig_reactions = [(0, '0 0'), (duration, '0 0')]
    scent = [(0, 0), (duration, 0)]
    soil = [(0, 0), (duration, 0)]
    dust_motion = [(0, '0 0'), (duration, '0 0')]
    for visit in visits:
        time = visit.start
        if visit.action == 'dig':
            dig_reactions.extend(((time+.44, '0 0'), (time+.65, '-1.1 -1.3'), (time+.87, '1 -2.6'),
                                  (time+1.07, '-.5 -1'), (time+1.39, '0 0')))
            soil.extend(((time+.42, 0), (time+.65, .85), (time+.91, .42), (time+1.28, 0)))
            dust_motion.extend(((time+.42, '0 0'), (time+.68, '1 -3'), (time+.97, '2 -5'), (time+1.28, '3 -4')))
        else:
            scent.extend(((time+.32, 0), (time+.55, .87), (time+.83, .25),
                          (time+1.07, .7), (time+1.38, 0)))
    label = 'contribution' if carrot.count == 1 else 'contributions'
    body = f'''<g transform="translate({carrot.x:.2f} {carrot.y:.2f})" data-contributions="{carrot.count}">
      <title>{carrot.day.isoformat()} · {carrot.count} {label}</title>
      <g>
        <path d="M-4-1Q.5-5 4-2Q4.5.5-3.4 7.3Q-5.3 4-4-1Z" fill="{palette[level]}" stroke="#a56b4b" stroke-width=".7"/>
        <path d="M-2.8 2.2l2.1.8" fill="none" stroke="#f0c49c" stroke-width=".65" stroke-linecap="round"/>
        <path d="M.4-3c-4.7-.6-5.4-4.2-2.1-4.1 1.4.3 2.1 1.8 2.5 3.2C.2-8.8 3.6-9.7 4.1-6.6 4.3-5.1 2.8-4.1 2-3.6 4-5 6.3-5.5 6.5-3.8 6-2.3 3.5-2.3.4-3Z" fill="#82986f"/>
        {timed_animation('transform', dig_reactions, duration, 'translate') if len(dig_reactions) > 2 else ''}
      </g>'''
    if len(scent) > 2:
        body += f'''<g opacity="0">
          <path d="M0-12q-3-3 0-5m4 4q-2-2 1-4" fill="none" stroke="#8b9b78" stroke-width="1.1" stroke-linecap="round"/>
          {timed_animation('opacity', scent, duration)}
        </g>'''
    if len(soil) > 2:
        body += f'''<g fill="#af8d6e" opacity="0">
          <circle cx="-7" cy="1" r="1.4"/><circle cx="7" cy="-1" r="1.3"/><circle cx="-3" cy="-6" r="1"/>
          {timed_animation('opacity', soil, duration)}
          {timed_animation('transform', dust_motion, duration, 'translate')}
        </g>'''
    return body + '</g>'


def render_journal(calendar):
    weeks = calendar['weeks']
    carrots = []
    body = f'''{heading(61, 39, 'Growth journal', 25)}
      {words(62, 66, 'A little progress is still progress.', 16)}
      <rect x="60" y="81" width="861" height="204" rx="9" fill="#f3efe5" stroke="{LINE}"/>
      <g font-family="monospace">{words(79, 108, 'CONTRIBUTION GARDEN', 12, INK)}</g>
    '''
    step = min(15.55, 817 / max(1, len(weeks)))
    for column, week in enumerate(weeks):
        for day in week['contributionDays']:
            date = dt.date.fromisoformat(day['date'])
            if date > TODAY:
                continue
            count = day['contributionCount']
            x = 80 + (column + .5) * step
            y = 128 + ((date.weekday() + 1) % 7) * 20
            if count:
                carrots.append(Carrot(date, count, x, y))
            else:
                body += f'<rect x="{x-5.1:.2f}" y="{y-6.5:.2f}" width="10.2" height="13" rx="2.5" fill="#e8e6db"/>'
    total = sum(carrot.count for carrot in carrots)
    body += words(900, 107, f'{total:,} contributions · last year', 12, INK, 'end')
    if carrots:
        visits, path, waypoints, duration = make_tour(carrots)
        highest = max(carrot.count for carrot in carrots)
        for carrot in carrots:
            body += carrot_icon(carrot, [visit for visit in visits if visit.carrot == carrot], duration, highest)
        body += calendar_rabbit(visits, path, waypoints, duration)
    else:
        body += f'<g transform="translate(99 269) scale(.64)" aria-hidden="true">{rabbit()}</g>'
    paper('growth-journal', 307, body, 'Growth journal — carrots mark contribution days and a rabbit sniffs or digs among them')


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


def update_repository_cards(login, token):
    base = f'https://api.github.com/users/{login}'
    profile = api(base, token)
    repos = []
    for page in range(1, 1001):
        results = api(f'{base}/repos?type=owner&per_page=100&page={page}', token)
        repos.extend(results)
        if len(results) < 100:
            break
    _, featured, public_repos = repository_summary(login, profile, repos)
    render_workshop(featured)
    language_data = profile_language_data(
        login, public_repos, token,
        cache_assets=('workshop/languages.svg', 'github-dashboard.svg'),
    )
    render_languages(*language_data)


def main():
    login = os.environ['GITHUB_REPOSITORY_OWNER']
    token = os.environ.get('GH_TOKEN')
    render_header()
    render_toolbox()
    jobs = (
        ('Projects and languages', lambda: update_repository_cards(login, token)),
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
