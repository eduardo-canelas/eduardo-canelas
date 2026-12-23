"""Prints for the project balls. Every logo is the project's own official file."""
import base64, pathlib
from textures import shot, R
from mark import mark, CLIP
def uri(p):
    p = R/'logos'/p; t = {'svg':'svg+xml','png':'png','webp':'webp','jpg':'jpeg'}[p.suffix[1:]]
    return f'data:image/{t};base64,' + base64.b64encode(p.read_bytes()).decode()
def logo(name, src, w, dy=0, h=None):
    h = h or 2048
    shot(name, 2048, 2048, f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2048" height="2048"><image href="{uri(src)}" x="{(2048-w)/2}" y="{(2048-h)/2+dy}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/></svg>')
def words(name, lines, ink, size=250):
    fnt = base64.b64encode((R/'fonts/Bricolage-600.ttf').read_bytes()).decode(); n = len(lines); lh = size * 1.02
    t = ''.join(f'<text x="1024" y="{1024 + (i - (n-1)/2) * lh}" dominant-baseline="central" text-anchor="middle" font-family="B" font-size="{size}" letter-spacing="{-size*.04}" fill="{ink}">{s}</text>' for i, s in enumerate(lines))
    shot(name, 2048, 2048, f'<style>@font-face{{font-family:B;src:url(data:font/ttf;base64,{fnt})}}</style><svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048">{t}</svg>')
BALLS = {
  'risker':   dict(body='#1C428B', back=['Carrier','matching','for agents'], ink='#FFFFFF'),
  'clozi':    dict(body='#ED3814', back=['Your closet,','picked','for you'], ink='#FFF6B6'),
  'tapfredi': dict(body='#6E9452', back=['One fridge,','the whole','house'], ink='#FFFFFF'),
  'eduwealth':dict(body='#F7F3EC', back=['Safe to','spend','this week'], ink='#0E8F86'),
  'lcs':      dict(body='#665852', back=['Interiors,','hand-built','site'], ink='#F4F1E9'),
  'routepulse':dict(body='#FFFFFF', back=['Deliveries,','ranked','by risk'], ink='#124E86'),
}
if __name__ == '__main__':
    logo('risker', 'risker-white.webp', 1700)
    logo('clozi', 'logo-primary-2.svg', 1560)
    logo('eduwealth', 'edu.png', 1900)
    logo('tapfredi', 'tapfredi.png', 1900)
    logo('lcs', 'lcs-wordmark.svg', 1720)
    logo('lcs-mark', 'lcs-mark.svg', 2000)
    logo('lcs-primary', 'lcs-primary.svg', 2000)
    logo('routepulse', 'routepulse-logo.png', 1800)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as e: list(e.map(lambda kb: words(kb[0] + '-back', kb[1]['back'], kb[1]['ink']), BALLS.items()))
