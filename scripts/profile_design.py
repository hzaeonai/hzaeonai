"""Theme-aware profile artwork. Calendar counts are supplied by profile.py."""
from datetime import datetime
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from xml.etree import ElementTree

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
THEMES = {
    'light': dict(bg='#f4f6fb', ink='#222e49', muted='#606d86', line='#dce2ef',
                  accent='#8570c4', accent_soft='#b5a4df', glass='#d9e5f2',
                  glass_line='#91a4c1', zero='#e2e6f0'),
    'dark': dict(bg='#161e33', ink='#edf0fa', muted='#aab5d0', line='#303b57',
                 accent='#b5a2ed', accent_soft='#7868af', glass='#293c58',
                 glass_line='#647da5', zero='#2b3450'),
}
FONT = '-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif'


def label(x, y, value, size, color, extra=''):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'{extra}>{escape(str(value))}</text>')


def snapshot_key(days):
    payload = [(day.isoformat(), level, count) for day, level, count in days]
    return sha256(json.dumps(payload, separators=(',', ':')).encode()).hexdigest()


def snapshot_time(days, now, existing_svg):
    """Keep the data timestamp stable when a scheduled fetch changes nothing."""
    try:
        root = ElementTree.parse(existing_svg).getroot()
        metadata = root.find('{http://www.w3.org/2000/svg}metadata')
        record = json.loads(metadata.text) if metadata is not None else {}
        if record.get('key') == snapshot_key(days):
            previous = datetime.fromisoformat(record['updated_at'])
            if previous.tzinfo is not None:
                return previous
    except (OSError, ElementTree.ParseError, ValueError, KeyError, TypeError):
        # First runs and legacy graphics have no usable snapshot metadata.
        pass
    return now


def document(width, height, title, description, content, colors, metadata=''):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>{metadata}'
        f'<rect width="{width}" height="{height}" rx="20" fill="{colors["bg"]}"/>'
        f'<g font-family="{FONT}" font-variant-numeric="tabular-nums">{content}</g></svg>\n'
    )


def monogram(x, y, size, colors):
    top = ('M250 236 H793 Q821 236 803 259 L643.8 450 H484.2 '
           'L578.5 337 H318 Q313 337 309.2 340.4 L235.3 405.9 '
           'Q222 417.7 222 399.8 V264 Q222 236 250 236Z')
    return (
        f'<g transform="translate({x} {y}) scale({size/624:.6f}) translate(-200 -200)">'
        f'<path d="{top}" fill="{colors["ink"]}"/>'
        f'<path d="{top}" transform="rotate(180 512 512)" fill="{colors["ink"]}"/>'
        f'<path d="M469 468 H628.6 L555 556 H395.4Z" fill="{colors["accent"]}"/></g>'
    )


def bridge(colors, mobile):
    """A glass deck with a separate wireframe reconstruction span."""
    origin, axis, across = ((165, 237), (310, -108), (28, 22)) if mobile else (
        (432, 187), (526, -155), (37, 25))

    def point(t, side=0, elevation=0):
        return (origin[0]+axis[0]*t+across[0]*side,
                origin[1]+axis[1]*t+across[1]*side-elevation)

    def pts(points):
        return ' '.join(f'{x:.2f},{y:.2f}' for x, y in points)

    def polygon(points, fill, stroke, opacity=1):
        return (f'<polygon points="{pts(points)}" fill="{fill}" stroke="{stroke}" '
                f'stroke-width=".9" opacity="{opacity}"/>')

    def line(a, b, color, opacity=1, width=1):
        return (f'<path d="M{a[0]:.2f} {a[1]:.2f}L{b[0]:.2f} {b[1]:.2f}" '
                f'fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>')

    out = []
    for t in (.17, .79):
        out.append(polygon([point(t-.013, .38, -7), point(t+.018, .38, -7),
                            point(t+.018, .38, -108), point(t-.013, .38, -108)],
                           colors['glass'], colors['glass_line'], .55))
        out.append(polygon([point(t+.018, .38, -7), point(t+.018, .69, -7),
                            point(t+.018, .69, -108), point(t+.018, .38, -108)],
                           colors['glass'], colors['glass_line'], .4))
    spans = [(i*.11, (i+1)*.11) for i in range(4)]
    spans += [(.62+i*.11, .62+(i+1)*.11) for i in range(5)]
    for a, b in spans:
        out.append(polygon([point(a), point(b), point(b, 1), point(a, 1)],
                           colors['glass'], colors['glass_line'], .66))
        out.append(polygon([point(a, 1), point(b, 1), point(b, 1, -7), point(a, 1, -7)],
                           colors['glass'], colors['glass_line'], .54))
        for side in (0, 1):
            out.append(polygon([point(a, side), point(b, side),
                                point(b, side, 29), point(a, side, 29)],
                               colors['glass'], colors['glass_line'], .35))
        out.append(line(point(a, 0, -7), point(b, 1, -7), colors['glass_line'], .4))
    for side in (0, 1):
        for z in (0, 29):
            out.append(line(point(.44, side, z), point(.62, side, z),
                            colors['accent'], .9, 1.2))
    for i in range(7):
        t = .44+.18*i/6
        out.append(line(point(t), point(t, 1), colors['accent'], .8))
        for side in (0, 1):
            out.append(line(point(t, side), point(t, side, 29), colors['accent'], .7))
    for i in range(6):
        a, b = .44+.18*i/6, .44+.18*(i+1)/6
        out.append(line(point(a, 0, 29), point(b, 1), colors['accent_soft'], .75))
    opacity = '.64' if mobile else '.95'
    return f'<g opacity="{opacity}">{"".join(out)}</g>'


def hero(theme, mobile=False):
    c = THEMES[theme]
    width, height = (400, 216) if mobile else (880, 208)
    x = 24 if mobile else 32
    body = bridge(c, mobile)
    body += monogram(x, 24, 24, c)
    body += label(x+36, 42, 'ZHEN', 13, c['ink'], 'letter-spacing="2.8"')
    size = 30 if mobile else 34
    body += label(x, 93, 'Reading between', size, c['ink'], 'font-weight="500"')
    body += label(x, 133, 'the frames.', size, c['ink'], 'font-weight="500"')
    body += label(x, 174, 'AI tools · Agent workflows', 15 if mobile else 16, c['muted'])
    if not mobile:
        body += label(825, 181, 'OBSERVE / RECONSTRUCT', 11, c['muted'],
                      'text-anchor="end" letter-spacing="1.3"')
    return document(width, height, 'Zhen — Reading between the frames.',
                    'AI tools and agent workflows. A glass bridge is joined by a lavender '
                    'wireframe: the solid sections are observed; the missing span is reconstructed.',
                    body, c)


def bars(days, x, y, width, height, colors, mobile):
    values = [n for _, _, n in days]
    peak = max(1, max(values))
    step = width/len(days)
    bar_width = step*.58
    body = (f'<path d="M{x} {y+height}H{x+width}" stroke="{colors["line"]}" '
            'stroke-width="1"/>')
    for i, (day, _, n) in enumerate(days):
        bx = x+i*step+(step-bar_width)/2
        bh = height*n/peak
        today = i == len(days)-1
        fill = colors['ink'] if today else colors['accent']
        if n:
            body += (f'<rect x="{bx:.2f}" y="{y+height-bh:.2f}" width="{bar_width:.2f}" '
                     f'height="{bh:.2f}" rx="2" fill="{fill}" opacity="{1 if today else .72}">'
                     f'<title>{day}: {n}</title></rect>')
        else:
            body += (f'<circle cx="{bx+bar_width/2:.2f}" cy="{y+height}" r="1.5" '
                     f'fill="{colors["muted"]}"><title>{day}: 0</title></circle>')
    for i in (0, 14, len(days)-1):
        px = x+i*step+step/2
        align = 'start' if i == 0 else ('end' if i == len(days)-1 else 'middle')
        body += label(round(px, 2), y+height+23, days[i][0].strftime('%m/%d'),
                      14 if mobile else 12, colors['muted'], f'text-anchor="{align}"')
    body += label(x, y-10, f'{max(values)} peak', 14 if mobile else 12, colors['muted'])
    return body


def activity(days, updated_at, theme, mobile=False):
    c = THEMES[theme]
    width, height = (400, 416) if mobile else (880, 256)
    recent = days[-30:]
    total, active, best = sum(n for _, _, n in days), sum(n > 0 for _, _, n in days), max(n for _, _, n in days)
    x = 24 if mobile else 30
    body = label(x, 34, 'Public activity', 18, c['ink'])
    date_range = f'{days[0][0]} — {days[-1][0]}'
    body += label(x, 60, date_range, 14 if mobile else 13, c['muted'])
    metrics = [('Contributions', total), ('Active days', active), ('Best day', best)]
    if mobile:
        positions = (24, 157, 279)
        for (title, value), px in zip(metrics, positions):
            size = min(42, 170/max(4, len(str(value))))
            body += label(px, 120, value, round(size, 1), c['ink'])
            body += label(px, 145, title, 14, c['muted'])
        body += f'<path d="M24 171H376" stroke="{c["line"]}"/>'
        body += label(24, 204, 'Last 30 days', 18, c['ink'])
        body += label(376, 204, f'{sum(n for _, _, n in recent)} contributions', 14,
                      c['muted'], 'text-anchor="end"')
        body += label(24, 232, f'Today {days[-1][2]} · in progress', 14, c['muted'])
        body += bars(recent, 28, 270, 344, 74, c, True)
        body += label(24, 382, 'Public only · Private activity excluded', 13, c['muted'])
        stamp = updated_at.strftime('Updated %m/%d %H:%M UTC')
        body += label(24, 400, stamp, 14, c['muted'])
    else:
        body += label(30, 126, total, round(min(58, 230/max(4, len(str(total)))), 1), c['ink'])
        body += label(32, 152, 'Contributions', 14, c['muted'])
        for px, title, value in ((182, 'Active days', active), (281, 'Best day', best)):
            body += label(px, 115, value, 32, c['ink'])
            body += label(px, 140, title, 13, c['muted'])
        body += label(32, 206, 'Public only · Private activity excluded', 12, c['muted'])
        body += f'<path d="M370 30V220" stroke="{c["line"]}"/>'
        body += label(403, 35, 'Last 30 days', 18, c['ink'])
        body += label(403, 59, f'{sum(n for _, _, n in recent)} contributions', 12, c['muted'])
        body += label(848, 59, f'Today {days[-1][2]} · in progress', 12, c['muted'],
                      'text-anchor="end"')
        body += bars(recent, 406, 94, 437, 92, c, False)
        stamp = updated_at.strftime('Updated %Y-%m-%d %H:%M UTC')
        body += label(848, 238, stamp, 12, c['muted'], 'text-anchor="end"')
    description = (f'Public GitHub calendar from {days[0][0]} through {days[-1][0]}: '
                   f'{total} contributions, {active} active days, {best} on the busiest day. '
                   f'Last 30 days: {sum(n for _, _, n in recent)}. '
                   f'Updated {updated_at.isoformat()}. The current day is incomplete; '
                   'private activity is excluded.')
    metadata = escape(json.dumps({'key': snapshot_key(days), 'updated_at': updated_at.isoformat()}))
    return document(width, height, 'Public activity — hzaeonai', description, body, c,
                    f'<metadata id="data-snapshot">{metadata}</metadata>')


def activity_assets(days, updated_at, snake_svg, mobile_snake_svg):
    result = {}
    for theme, c in THEMES.items():
        prefix = 'light/' if theme == 'light' else ''
        result[prefix+'activity.svg'] = activity(days, updated_at, theme)
        result[prefix+'activity-mobile.svg'] = activity(days, updated_at, theme, True)
        replacements = {
            '#151e37': c['bg'], '#b5c2df': c['muted'], '#86dbed': c['accent'],
            '#2a3653': c['zero'], '#5663ad': c['line'], '#8089df': c['accent_soft'],
            '#aaa9fc': c['accent'], '#c9d2ff': c['ink'], '#77cfdd': c['accent_soft'],
            '#69b9d5': c['accent_soft'], '#58a3c4': c['accent'],
            '#5089ad': c['accent'], '#48759e': c['muted'], '#19223a': c['bg'],
        }
        for name, source in [('calendar.svg', snake_svg), ('calendar-mobile.svg', mobile_snake_svg)]:
            result[prefix+name] = re.sub(
                r'#[a-fA-F0-9]{6}\b', lambda m: replacements.get(m[0].lower(), m[0]), source)
    return result


def tech_stack(theme):
    """Keep all nine logos on one responsive line without external image requests."""
    ElementTree.register_namespace('', 'http://www.w3.org/2000/svg')
    icons = ('java', 'spring', 'mysql', 'redis', 'python', 'typescript',
             'javascript', 'vuejs', 'mcp')
    names = 'Java · Spring Boot · MySQL · Redis · Python · TypeScript · JavaScript · Vue 3 · MCP'
    body = []
    for index, name in enumerate(icons):
        root = ElementTree.parse(ASSETS/'icons'/f'{name}.svg').getroot()
        if theme == 'dark' and name in ('java', 'mysql'):
            for element in root.iter():
                if element.get('fill') in ('#0074BD', '#00618A'):
                    element.set('fill', '#65bfe3')
        if name == 'mcp':
            for child in list(root):
                if child.tag == '{http://www.w3.org/2000/svg}rect':
                    root.remove(child)
            for element in root.iter():
                if element.get('stroke') == 'white':
                    element.set('stroke', THEMES[theme]['ink'])
        root.attrib.update(x=str(8+index*48), y='8', width='32', height='32')
        body.append(ElementTree.tostring(root, encoding='unicode'))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="432" height="48" '
            'viewBox="0 0 432 48" role="img" aria-labelledby="stack-title">'
            f'<title id="stack-title">{escape(names)}</title>{"".join(body)}</svg>\n')


def write_static_assets():
    for theme in THEMES:
        folder = ASSETS/'light' if theme == 'light' else ASSETS
        folder.mkdir(parents=True, exist_ok=True)
        (folder/'tech-stack.svg').write_text(tech_stack(theme), encoding='utf-8')
        for mobile in (False, True):
            name = 'profile-hero-mobile.svg' if mobile else 'profile-hero.svg'
            (folder/name).write_text(hero(theme, mobile), encoding='utf-8')


if __name__ == '__main__':
    write_static_assets()
