"""Render both editions of the profile's compact, three-dimensional tech mosaic."""
from pathlib import Path
from html import escape
from colorsys import rgb_to_hls, hls_to_rgb

ROOT = Path(__file__).resolve().parents[1] / 'assets'
# A continuous surface: five columns, three rows, with a small turn in the upper-right piece.
ROWS = [('Java', 'Python', 'JavaScript', 'Shell', 'PL/SQL'),
        ('Spring Boot', 'MyBatis-Plus', 'MySQL', 'Redis', 'WebSocket'),
        ('AgentScope', 'DeepSeek', 'Maven', 'GitHub Actions', 'SVG')]
COLORS = [[0, 1, 2, 3, 1], [3, 2, 1, 0, 4], [4, 1, 0, 3, 2]]

def tint(color, shift):
    r,g,b = bytes.fromhex(color[1:]); h,l,s = rgb_to_hls(r/255,g/255,b/255)
    return '#' + ''.join(f'{round(c*255):02x}' for c in hls_to_rgb(h, min(1,max(0,l+shift)), s))

def render(light):
    palette = ['#f1b58e','#a8d0d0','#ead294','#bcd2ad','#c5bedf'] if light else ['#aa6246','#3d747d','#826c37','#537555','#70658e']
    ink = '#172e35' if light else '#ffffff'; seam='#46565a' if light else '#1a2935'
    shapes=[]
    for row,names in enumerate(ROWS):
        for col in reversed(range(5)):
            label=names[col]; x=10+104*col; y=26+38*row; lifted=(row,col)==(0,4)
            if lifted: y-=6
            colr=palette[COLORS[row][col]]; dx,dy=16,-11
            shapes.append(f'<g transform="translate({x} {y})" stroke="{seam}" stroke-width="1.6" stroke-linejoin="round">')
            if row==0:
                shapes.append(f'<path d="M0 0l{dx} {dy}h103L103 0Z" fill="{tint(colr,.12)}"/>')
            if col==4:
                shapes.append(f'<path d="M103 0l{dx} {dy}v37l-{dx} 11Z" fill="{tint(colr,-.13)}"/>')
            shapes.append(f'<rect width="103" height="37" rx="3.2" fill="{colr}"/><path d="M6 4h90" fill="none" stroke="#fff" stroke-opacity=".17" stroke-width="1"/>')
            size=13 if len(label)>10 else 15
            shapes.append(f'<text x="51.5" y="23.5" stroke="none" text-anchor="middle" font-size="{size}" font-weight="600" fill="{ink}">{escape(label)}</text></g>')
    return '<svg xmlns="http://www.w3.org/2000/svg" width="555" height="156" viewBox="0 0 555 156" role="img" aria-labelledby="title" font-family="system-ui,sans-serif"><title id="title">'+', '.join(x for row in ROWS for x in row)+'</title><g transform="matrix(1 .018 0 1 0 -4)">'+''.join(shapes)+'</g></svg>\n'

if __name__=='__main__':
    for path,light in [(ROOT,False),(ROOT/'light',True)]:
        (path/'stack-cube.svg').write_text(render(light))
