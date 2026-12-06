"""Draw a three-layer twisty cube in orthographic projection for the profile README."""
from math import cos, sin, radians
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
# Each face is described from its upper left, in the reading direction of its stickers.
FACES = {
    'front': ((0, 1, 1), (1, 0, 0), (0, -1, 0)),
    'right': ((1, 1, 1), (0, 0, -1), (0, -1, 0)),
    'top': ((0, 1, 0), (1, 0, 0), (0, 0, 1)),
    'back': ((1, 1, 0), (-1, 0, 0), (0, -1, 0)),
    'left': ((0, 1, 0), (0, 0, 1), (0, -1, 0)),
}
MARKS = {
    'java': '<path d="M29 48h37v9c0 12-8 19-18 19S29 69 29 57z M67 50h4c12 0 10 13-2 14 M25 81h49 M44 41c-10-9 10-12 2-21 M53 42c-4-5 8-8 5-14"/>',
    'spring': '<path d="M25 65c3-24 19-36 47-39 0 29-10 47-32 47-7 0-11-3-15-8z M24 79l36-39"/>',
    'mysql': '<ellipse cx="50" cy="34" rx="23" ry="9"/><path d="M27 34v29c0 12 46 12 46 0V34 M27 48c0 12 46 12 46 0"/>',
    'redis': '<path d="M23 43l27-13 27 13-27 13z M23 54l27 13 27-13 M23 65l27 13 27-13"/>',
    'python': '<text x="50" y="66">Py</text>', 'js': '<text x="50" y="66">JS</text>',
}
SYMBOLS = {('front',1,1,2):'java', ('front',0,0,2):'spring',
           ('right',2,1,1):'mysql', ('right',2,0,0):'redis',
           ('top',1,2,1):'python', ('top',2,2,0):'js'}

def render(dark):
    az, el = radians(38), radians(28)
    def project(x,y,z):
        return (160+55*(cos(az)*x-sin(az)*z), 130+55*(sin(el)*(sin(az)*x+cos(az)*z)-cos(el)*y))
    pieces=[]
    for ix in range(3):
        for iy in range(3):
            for iz in range(3):
                turn = radians(-17 if iy==2 else 0)
                def world(a,b,c):
                    x,y,z=ix-1.5+a, iy-1.5+b, iz-1.5+c
                    return cos(turn)*x+sin(turn)*z,y,-sin(turn)*x+cos(turn)*z
                x,y,z=world(.5,.5,.5)
                depth=cos(el)*(sin(az)*x+cos(az)*z)+sin(el)*y
                faces=[]
                for name,(o,u,v) in FACES.items():
                    def point(a,b):
                        return project(*world(*(o[k]+a*u[k]+b*v[k] for k in range(3))))
                    (ox,oy),(ux,uy),(vx,vy)=point(0,0),point(1,0),point(0,1)
                    a,b,c,d=(ux-ox)/100,(uy-oy)/100,(vx-ox)/100,(vy-oy)/100
                    if a*d-b*c<=0:continue
                    outside={'front':iz==2,'right':ix==2,'top':iy==2,'back':iz==0,'left':ix==0}[name]
                    color={'front':'coral','right':'teal','top':'gold','back':'blue','left':'ivory'}[name]
                    if iy==2 and name in ('front','right'):color={'front':'teal','right':'blue'}[name]
                    symbol=SYMBOLS.get((name,ix,iy,iz)); mark=''
                    if symbol:
                        mark=(f'<use href="#{symbol}" xlink:href="#{symbol}" fill="#262e38"/>' if symbol in ('python','js') else f'<use href="#{symbol}" xlink:href="#{symbol}" fill="none" stroke="#26343d"/>')
                    face=f'<g transform="matrix({a:.5f} {b:.5f} {c:.5f} {d:.5f} {ox:.3f} {oy:.3f})"><rect x="0" y="0" width="100" height="100" rx="6" fill="#263039" stroke="#263039" stroke-width="2"/>'
                    if outside:
                        face+=f'<rect x="5" y="5" width="90" height="90" rx="12" fill="url(#{color})"/><path d="M11 22q0-11 11-11h54" stroke="#fff" stroke-opacity=".42" stroke-width="2.2" fill="none"/>'+mark
                    faces.append(face+'</g>')
                pieces.append((depth,''.join(faces)))
    tones={'gold':('#ffe792','#eebc4c'),'coral':('#ffa372','#e77a50'),'teal':('#8ad9cb','#54b5ae'),'blue':('#8bbef0','#719bd5'),'ivory':('#faf6e3','#dedfcb')}
    defs=''.join(f'<linearGradient id="{k}" x2=".65" y2="1"><stop stop-color="{hi}"/><stop offset="1" stop-color="{lo}"/></linearGradient>' for k,(hi,lo) in tones.items())
    defs+=''.join(f'<g id="{k}" font-family="system-ui,sans-serif" font-size="44" font-weight="750" text-anchor="middle" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">{v}</g>' for k,v in MARKS.items())
    shadow='#000000' if dark else '#698591'; alpha='.30' if dark else '.18'
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="300" height="264" viewBox="10 0 300 264" role="img"><title>Tech Stack · Java, Python, JavaScript, Spring Boot, MySQL, Redis</title><defs>{defs}<radialGradient id="shadow"><stop stop-color="{shadow}" stop-opacity="{alpha}"/><stop offset="1" stop-color="{shadow}" stop-opacity="0"/></radialGradient></defs><ellipse cx="160" cy="242" rx="105" ry="13" fill="url(#shadow)"/>'+''.join(s for _,s in sorted(pieces))+'</svg>\n'

if __name__=='__main__':
    for folder,dark in [(ASSETS,True),(ASSETS/'light',False)]:
        (folder/'stack-cube.svg').write_text(render(dark))
