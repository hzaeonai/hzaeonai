"""Refresh the profile graphics using only information visible to signed-out visitors."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from html.parser import HTMLParser
from http.client import IncompleteRead
import subprocess
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from profile_design import activity_assets, snapshot_time

USER = 'hzaeonai'
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
INK, MUTED, ICE = '#eff3ff', '#b5c2df', '#86dbed'
PALETTE = ['#2a3653', '#5663ad', '#8089df', '#aaa9fc', '#c9d2ff']


def fetch(url):
    req = Request(url, headers={'User-Agent': 'hzaeonai-profile', 'Accept-Language': 'en-US'})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=30) as res:
                return res.read().decode()
        except HTTPError as exc:
            if exc.code not in (408, 429, 500, 502, 503, 504) or attempt == 2:
                raise
        except (URLError, TimeoutError, ConnectionError, IncompleteRead):
            if attempt == 2:
                raise
        delay = 2 ** (attempt + 1)
        print(f'Calendar request interrupted; retrying in {delay}s', file=sys.stderr)
        time.sleep(delay)


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells, self.counts, self.tooltip = {}, {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and 'data-date' in a:
            self.cells[a['id']] = (date.fromisoformat(a['data-date']), int(a['data-level']))
        elif tag == 'tool-tip':
            self.tooltip = a.get('for')

    def handle_endtag(self, tag):
        if tag == 'tool-tip':
            self.tooltip = None

    def handle_data(self, data):
        if self.tooltip in self.cells:
            match = re.match(r'(No|[\d,]+) contributions? on ', data.strip())
            if match:
                value = match[1].replace(',', '')
                self.counts[self.tooltip] = 0 if value == 'No' else int(value)

    def days(self):
        if len(self.cells) < 365 or self.cells.keys() != self.counts.keys():
            raise ValueError('Incomplete public calendar; keeping previous graphics')
        days = sorted((*cell, self.counts[key]) for key, cell in self.cells.items())
        if any(b[0] - a[0] != timedelta(days=1) for a, b in zip(days, days[1:])):
            raise ValueError('Public calendar dates are not consecutive')
        return days


def languages():
    query = f'users/{USER}/repos?type=owner&per_page=100'
    lines = subprocess.check_output(['gh', 'api', '--paginate', query, '--jq',
        '.[] | select(.private == false and .fork == false) | .language // empty'], text=True)
    return Counter(lines.splitlines())


def text(x, y, value, size=16, color=INK, extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{escape(str(value))}</text>'


def card(height, title, body, width=880):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'role="img" aria-labelledby="title"><title id="title">{escape(title)}</title>'
            f'<rect width="{width}" height="{height}" rx="16" fill="#151e37"/>'
            f'<g font-family="system-ui,sans-serif">{body}</g></svg>\n')


def overview(days):
    s = text(18, 28, 'Public activity', 21, ICE) + text(18, 48, f'{days[0][0]} – {days[-1][0]}', 13, MUTED)
    rows = [('Contributions', sum(n for _, _, n in days)), ('Active days', sum(n > 0 for _, _, n in days)),
            ('Best day', max(n for _, _, n in days))]
    for i, (label, count) in enumerate(rows):
        y = 81 + 34*i
        s += text(18, y, label, 17, MUTED) + text(257, y, count, 21, INK, 'text-anchor="end"')
    return card(168, 'Public contribution calendar', s, 276)


def language_card(langs):
    s = text(18, 32, 'Repos by language', 22, ICE)
    groups = sorted(langs.items(), key=lambda pair: (-pair[1], pair[0]))
    if len(groups) > 5:
        groups = groups[:4] + [('Other', sum(n for _, n in groups[4:]))]
    colors = ['#86dbed', '#a699f3', '#ffc38a', '#76cda9', '#749af0']
    offset = 0
    for i, (lang, n) in enumerate(groups):
        share = 100*n/sum(langs.values()); color = colors[i]
        s += (f'<circle cx="66" cy="100" r="38" fill="none" stroke="{color}" stroke-width="14" '
              f'pathLength="100" stroke-dasharray="{share:.4f} {100-share:.4f}" stroke-dashoffset="{-offset:.4f}" transform="rotate(-90 66 100)"/>')
        offset += share
        y = 56+i*24
        s += f'<circle cx="127" cy="{y-5}" r="4" fill="{color}"/>' + text(139, y, lang, 15) + text(257, y, n, 15, MUTED, 'text-anchor="end"')
    s += text(66, 107, sum(langs.values()), 23, INK, 'text-anchor="middle"')
    return card(168, 'Primary languages of public non-fork repositories', s, 276)


def weekdays(days):
    recent = days[-7:]
    s = text(16, 30, 'Last 7 days', 22, ICE)
    peak = max(n for _, _, n in recent)
    for i, (day, _, n) in enumerate(recent):
        height = 68*n/max(peak, 1); x = 30+36*i
        color = ICE if i == 6 else '#9b91e2'
        s += f'<rect x="{x-9}" y="{127-height:.2f}" width="18" height="{height:.2f}" rx="4" fill="{color}"><title>{day}: {n}</title></rect>'
        s += text(x, 120-height, n, 15, MUTED, 'text-anchor="middle"') + text(x, 150, day.strftime('%m/%d'), 11, INK, 'text-anchor="middle"')
    return card(168, 'Public GitHub contributions per calendar day (last seven days)', s, 276)


def snake(days, width=880):
    start = days[0][0] - timedelta(days=(days[0][0].weekday()+1) % 7)
    cells = []
    for day, level, count in days:
        c, r = divmod((day-start).days, 7)
        cells.append((26+c*15.6, 48+r*15.6, level, count))
    # A continuous orthogonal route visiting each active square in calendar order.
    route = [(8, 48)]; length = 0; arrival = {}
    for x, y, _, n in cells:
        if n:
            px, py = route[-1]
            for point in [(x, py), (x, y)]:
                if point != route[-1]:
                    length += abs(point[0]-route[-1][0]) + abs(point[1]-route[-1][1]); route.append(point)
            arrival[x,y] = length
    px, py = route[-1]; route.append((width+15, py)); length += width+15-px
    path = 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in route)
    heading = 'LAST 26 WEEKS' if width < 880 else 'CONTRIBUTION SNAKE'
    s = text(20, 25, heading, 16, MUTED)
    s += '<style>@media(prefers-reduced-motion:reduce){.moving{display:none}}</style>'
    for x,y,level,n in cells:
        rect = f'<rect x="{x-6:.1f}" y="{y-6:.1f}" width="12" height="12" rx="3"'
        s += rect + f' fill="{PALETTE[level]}"/>'
        if n:
            t = arrival[x,y]/length
            s += rect + f' class="moving" fill="{PALETTE[0]}" opacity="0"><animate attributeName="opacity" values="0;1;0" keyTimes="0;{t:.6f};1" calcMode="discrete" dur="18s" repeatCount="indefinite"/></rect>'
    for i in reversed(range(6)):
        shape = f'<rect x="-6" y="-6" width="12" height="12" rx="4" fill="{[ICE,"#77cfdd","#69b9d5","#58a3c4","#5089ad","#48759e"][i]}"/>'
        if i == 0:
            shape += '<circle cx="2" cy="-2" r="1.5" fill="#19223a"/>'
        s += f'<g class="moving">{shape}<animateMotion path="{path}" dur="18s" begin="{i*.11-18:.2f}s" repeatCount="indefinite"/></g>'
    return card(162, f'Public contribution calendar: {days[0][0]} – {days[-1][0]}', s, width)


def trend(days):
    recent = days[-30:]
    values = [n for _, _, n in recent]
    ceiling = max(4, ((max(values)+3)//4)*4)
    pts = [(55+i*792/29, 156-n/ceiling*84) for i,n in enumerate(values)]
    s = text(26, 33, 'DAILY CONTRIBUTIONS', 18, MUTED) + text(852, 33, f'{recent[-1][0]:%m/%d}: {values[-1]} contributions', 18, ICE, 'text-anchor="end"')
    s += text(26, 56, f'{recent[0][0]} – {recent[-1][0]}  ·  30 days  ·  {sum(values)} total', 15, MUTED)
    for n in [0,ceiling//2,ceiling]:
        y = 156-n/ceiling*84
        s += f'<path d="M55 {y}h792" stroke="#3d4c66" stroke-dasharray="3 5"/>' + text(45,y+5,n,13,MUTED,'text-anchor="end"')
    points = ' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
    s += f'<polygon points="55,156 {points} 847,156" fill="{ICE}" opacity=".09"/><polyline points="{points}" fill="none" stroke="{ICE}" stroke-width="3" stroke-linejoin="round"/>'
    for i,(x,y) in enumerate(pts):
        day = recent[i][0]
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{ICE}"><title>{day}: {values[i]}</title></circle>'
        if i in (0,7,14,21,29):
            s += text(x,185,day.strftime('%m/%d'),14,MUTED,'text-anchor="middle"')
    return card(205,'最近 30 天公开贡献，每个点是当天的贡献数', s)


if __name__ == '__main__':
    calendar = Calendar(); calendar.feed(fetch(f'https://github.com/users/{USER}/contributions'))
    days = calendar.days()
    updated_at = snapshot_time(days, datetime.now(timezone.utc), ASSETS/'activity.svg')
    calendar_svg = snake(days)
    graphics = {f'{name}.svg': svg for name, svg in [
        ('statistics', overview(days)), ('languages', language_card(languages())),
        ('weekdays', weekdays(days)), ('snake', calendar_svg), ('trend', trend(days))]}
    graphics.update(activity_assets(days, updated_at, calendar_svg, snake(days[-182:], width=460)))
    for name, svg in graphics.items():
        target = ASSETS/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(svg, encoding='utf-8')
