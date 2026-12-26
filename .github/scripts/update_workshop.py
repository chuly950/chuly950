import datetime as dt
import json
import os
from random import Random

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
        <animateTransform attributeName="transform" type="translate" values="0 2;0 -4;0 -8" dur="3.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;.75;0" dur="3.2s" repeatCount="indefinite"/>
      </path>
    </g>'''
    bunny_x, bunny_y = isometric(61, 124, 2)
    body += f'<g transform="translate({bunny_x:.1f} {bunny_y:.1f}) scale(.76)">{rabbit()}</g>'
    body += '''<g id="typing-paw">
      <path d="M-45 76q6-8 17-7 5-2 6 1-1 4-8 5l-8 5q-5 2-7-4Z" fill="#f4e7d2" stroke="#685548" stroke-width="1.2"/>
      <animateTransform attributeName="transform" type="translate" values="0 0;1.2 -2.2;0 0;1 -1.5;0 0" dur=".84s" repeatCount="indefinite"/>
    </g>'''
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


def leafy_crop(x, y, scale):
    return f'''<g transform="translate({x:.2f} {y:.2f}) scale({scale})" stroke-linejoin="round">
      <ellipse cy="1.2" rx="7" ry="2.6" fill="#806b53" opacity=".26"/>
      <path d="M0 0q-8 0-9-6 5-4 9 3-3-7 1-10 5 3 2 10 5-6 9-3-2 6-12 6Z" fill="#7d9367" stroke="#657855" stroke-width="1"/>
      <path d="M0-1q1-4 1-8m-1 6-5-3m7 4 5-3" fill="none" stroke="#b7c695" stroke-width=".9"/>
    </g>'''


def raised_bed(x, y, width, depth, seed):
    body = iso_block(x, y, width, depth, 0, 6, ('#ae8d6e', '#927457', '#80654f'))
    for row in range(y+8, y+depth-3, 10):
        body += iso_line([(x+5, row, 6.1), (x+width-5, row, 6.1)], '#967659', .9)
    rng = Random(seed)
    for _ in range(30):
        cx = x + rng.randrange(4, width-3)
        cy = y + rng.randrange(4, depth-3)
        body += iso_line([(cx, cy, 6.2), (cx+1.5, cy+1, 6.2)], rng.choice(('#c3a385', '#8f7258', '#bd9876')), .9)
    return body


def garden_furniture():
    body = '<g transform="translate(163 259) scale(.82)" aria-hidden="true">'
    for x in (0, 45):
        body += iso_block(x, 4, 5, 13, 0, 14, ('#b49b7c', '#9a8167', '#897761'))
    body += iso_block(-3, 2, 56, 16, 13, 16, ('#c9ad8d', '#ad9073', '#9a8066'))
    body += iso_face([(-3, 2, 18), (53, 2, 18), (53, 2, 32), (-3, 2, 32)], '#bc9e7c')
    body += iso_line([(-2, 2.2, 24), (52, 2.2, 24)], '#92765d', 1)
    body += iso_line([(1, 2.2, 16), (1, 2.2, 32)], '#8f775e', 2.2)
    body += iso_line([(49, 2.2, 16), (49, 2.2, 32)], '#8f775e', 2.2)
    body += '</g><g transform="translate(447 263) scale(.8)" aria-hidden="true">'
    body += iso_block(0, 0, 34, 22, 0, 13, ('#b2a58b', '#9d8c72', '#8b7c64'))
    body += iso_face([(4, 4, 13.1), (30, 4, 13.1), (30, 18, 13.1), (4, 18, 13.1)], '#9daea0', '#8a998e')
    body += iso_line([(8, 8, 13.3), (24, 8, 13.3)], '#cbd7c5', .85)
    body += '</g>'
    for x, y, size in ((117, 237, 1.2), (251, 251, 1.35), (419, 269, 1.12), (486, 267, .87), (620, 251, 1.15), (875, 244, 1.08)):
        body += leafy_crop(x, y, size)
    # Weathered stakes and scattered stepping stones frame the garden path.
    body += '<path d="M100 338Q182 365 290 342M101 345Q184 372 291 349" fill="none" stroke="#a59475" stroke-width="1.8"/>'
    for index in range(8):
        x = 100 + 27 * index
        y = 344 + (10 - abs(index - 3.5) * 2.7)
        body += f'<path d="M{x-2} {y}l-1-18 5-3 2 20Z" fill="#b7a081" stroke="#938066" stroke-width="1.1"/>'
    for x, y, size in ((212, 293, 7), (247, 301, 9), (306, 311, 6), (359, 299, 9), (473, 316, 7), (516, 300, 11), (585, 315, 7)):
        body += f'<path d="M{x-size} {y}l{size-1}-4 {size+3} 3-4 4-8 1Z" fill="#b5b99c" stroke="#a0a68b" stroke-width=".7"/>'
    return body


def harvest_scene(plot_x):
    # The plot is aligned with the most active contribution week.
    origin_y = 239
    carrot_offset_x, carrot_offset_y = isometric(39, 78, 6)
    carrot_x, carrot_y = plot_x + carrot_offset_x, origin_y + carrot_offset_y
    stop = carrot_x - 34
    foot_y = carrot_y + 14
    cycle = '36s'
    body = f'<g transform="translate({plot_x:.2f} {origin_y})" aria-hidden="true">'
    body += raised_bed(7, 5, 61, 38, 16)
    body += raised_bed(75, 1, 49, 43, 27)
    body += raised_bed(28, 51, 80, 46, 38)
    for x, y, size in (
        (18, 13, .7), (33, 14, .77), (48, 16, .68), (59, 22, .8),
        (24, 30, .68), (39, 31, .72), (53, 34, .73),
        (87, 11, .7), (103, 12, .81), (113, 21, .68), (91, 30, .65), (111, 36, .76),
        (48, 59, .74), (64, 62, .79), (78, 63, .71), (94, 65, .75),
        (65, 82, .72), (78, 88, .76), (97, 88, .69),
    ):
        px, py = isometric(x, y, 6)
        body += leafy_crop(px, py, size)
    body += '</g>'
    body += f'''    <g transform="translate({carrot_x:.2f} {carrot_y:.2f})">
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
    body += f'''<g id="garden-harvester" transform="translate(110 311)" aria-hidden="true">
      <animateTransform attributeName="transform" type="translate" values="110 311;{stop:.2f} {foot_y:.2f};{stop:.2f} {foot_y:.2f};110 311;110 311" keyTimes="0;.40;.70;.985;1" keySplines=".28 0 .77 1;0 0 1 1;.24 0 .78 1;0 0 1 1" calcMode="spline" dur="{cycle}" repeatCount="indefinite"/>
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
    return f'''<g transform="translate(109 311)" aria-hidden="true">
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
      <rect x="60" y="81" width="861" height="302" rx="9" fill="#f1eee3" stroke="{LINE}"/>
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
    body += '''<rect x="72" y="208" width="836" height="166" rx="7" fill="#dce2c8"/>
      <path d="M73 361q67-37 164-23t199-3q110-19 208-1t263 12v27H73Z" fill="#ccd7b6"/>
      <path d="M72 270Q166 215 278 240t192-11q104-27 197-8t241-3v-10H72Z" fill="#d3ddbf"/>
      <path d="M83 320C229 287 385 324 521 303S746 299 893 323" fill="none" stroke="#c2c5a4" stroke-width="12" stroke-linecap="round" opacity=".72"/>
      <path d="M83 320C229 287 385 324 521 303S746 299 893 323" fill="none" stroke="#d7d4b5" stroke-width="8" stroke-linecap="round"/>'''
    body += flecks(76, 212, 827, 157, 72, 260)
    body += garden_furniture()
    for x, y, color, scale in ((102, 275, '#c8947f', .68), (312, 342, '#c8947f', .67), (537, 252, '#d3ab71', .7), (889, 345, '#c8947f', .65)):
        body += flower(x, y, color, scale)
    if total:
        peak_week = max(range(len(weeks)), key=week_totals.__getitem__)
        peak_x = 80 + (peak_week + .5) * step
        plot_x = max(270, min(774, peak_x))
        body += f'<path d="M{peak_x:.2f} 201Q{peak_x:.2f} 226 {plot_x:.2f} 240" stroke="#889b75" stroke-width="1.15" stroke-dasharray="2 4" opacity=".65" fill="none"/>'
        body += harvest_scene(plot_x)
    else:
        body += empty_garden_walk()
    paper('growth-journal', 399, body, 'Growth journal — actual GitHub contributions and a rabbit harvesting carrots')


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
