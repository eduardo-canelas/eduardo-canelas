"""Closing art: the ball hops across the CETECH letters and lands on the lime bar. One SVG per page theme.
python3 closing.py <out dir>"""
import json, math, pathlib, sys
from mark import L, CLIP, C
R = pathlib.Path(__file__).parent; OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
DUR = 7.0; r = 13.5; TOP = 0          # letters are 100 high, y 0 is their top edge
# where the ball touches: x, time. The last stop is the lime bar
HITS = [(39, .70), (117, 1.18), (186, 1.66), (246, 2.14), (324, 2.62), (382, 3.06), (437, 3.52)]
GRAV = 700.
def bez_up(): return 'cubic-bezier(.33,.67,.67,1)'
def bez_dn(): return 'cubic-bezier(.33,0,.67,.33)'
pc = lambda t: f'{100 * t / DUR:.3f}%'
x_keys, y_keys = [], []
x0, t0 = -70, .10
def arc(xa, ta, xb, tb, ya=0., yb=0.):
    """equal gravity arc between two contacts"""
    T = tb - ta; up = T / 2 - (yb - ya) / (GRAV * T) * -1 * -1; up = min(max(up, .02), T - .02); peak = ya + .5 * GRAV * up * up
    return up, peak
# fall in from off canvas
y_keys += [(0, 150, 'linear'), (t0, 150, bez_dn())]; x_keys += [(0, x0), (t0, x0)]
x_keys += [(HITS[0][1], HITS[0][0])]; y_keys += [(HITS[0][1], 0, bez_up())]
for (xa, ta), (xb, tb) in zip(HITS, HITS[1:]):
    up, peak = arc(xa, ta, xb, tb); y_keys += [(ta + up, peak, bez_dn()), (tb, 0, bez_up())]; x_keys += [(tb, xb)]
tl = HITS[-1][1]
# settle on the bar: two small bounces, rest, then one last hop off to the right
for T, in ((.26,), (.15,)):
    y_keys += [(tl + T / 2, .5 * GRAV * (T / 2) ** 2, bez_dn()), (tl + T, 0, bez_up())]; tl += T
LEAVE = 6.05; END = 6.75
y_keys += [(LEAVE - .16, 0, 'ease-in-out'), (LEAVE, 0, bez_up()), (LEAVE + .26, 34, bez_dn()), (END, -150, 'linear'), (DUR, -150, 'linear')]
x_keys += [(LEAVE, HITS[-1][0]), (END, 545), (DUR, 545)]
css = []
css.append('@keyframes bx{' + ''.join(f'{pc(t)}{{transform:translateX({x:.2f}px)}}' for t, x in x_keys) + '}')
# y keys share their last contact time with the bounce start, so later entries win
seen = {}
for t, y, e in y_keys: seen[round(t, 4)] = (y, e)
css.append('@keyframes by{' + ''.join(f'{pc(t)}{{transform:translateY({TOP - r - y:.2f}px);animation-timing-function:{e}}}' for t, (y, e) in sorted(seen.items())) + '}')
# roll: turns with the distance covered
css.append('@keyframes br{' + ''.join(f'{pc(t)}{{transform:rotate({(x - x0) / r * 57.2958 * .42:.1f}deg)}}' for t, x in x_keys) + '}')
def dip(name, t, amp):
    ks = [(0, 0), (t - .01, 0)] + [(t + a, amp * math.exp(-a * 7) * math.sin(a * 19)) for a in (.04, .08, .13, .17, .21, .25, .31, .37, .44, .52)] + [(t + .62, 0), (DUR, 0)]
    css.append(f'@keyframes {name}{{' + ''.join(f'{pc(k)}{{transform:translateY({v:.2f}px)}}' for k, v in ks) + '}')
for i, (x, t) in enumerate(HITS): dip(f'h{i}', t, 15 if i < 6 else 30)
D = json.loads((R / 'dimples.json').read_text())
dim = []
for (cx, cy, cz), rad in zip(D['centers'], D['radii']):
    if cz > .22: dim.append(f'<ellipse cx="{cx*r:.2f}" cy="{cy*r:.2f}" rx="{rad*r*.80*cz:.2f}" ry="{rad*r*.80:.2f}" transform="rotate({math.degrees(math.atan2(cy, cx)):.0f} {cx*r:.2f} {cy*r:.2f})"/>')
def art(name, ink, ball, line, edge=''):
    cx, cy, Rr = -r * .26, -r * .30, r * 1.02      # the shadow is a flat crescent
    ring = f'<path clip-path="url(#o)" fill-rule="evenodd" d="{C}"/>'
    parts = [ring, f'<path d="{L[0]}"/>', f'<path d="{L[1]}"/>', '', f'<g transform="translate(285)">{ring}</g>', f'<path d="{L[2]}"/>']
    body = []
    for i, p in enumerate(parts):
        if i == 2: p_ = f'<g class="h2"><g class="h3">{p}</g></g>'
        elif i == 3: continue
        else: p_ = f'<g class="h{i}">{p}</g>'
        body.append(p_)
    cls = ''.join(f'.h{i}{{animation:h{i} {DUR}s linear infinite}}' for i in range(7))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-14 -92 480 208" role="img" aria-labelledby="t"><title id="t">CETECH. A golf ball hops across the letters and lands on the lime bar.</title><style>{''.join(css)}.bx{{animation:bx {DUR}s linear infinite}}.by{{animation:by {DUR}s linear infinite}}.br{{animation:br {DUR}s linear infinite}}{cls}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.bx{{transform:translateX(437px)}}.by{{transform:translateY({-r}px)}}}}</style><defs>{CLIP}<clipPath id="b"><circle r="{r}"/></clipPath></defs><g fill="{ink}">{''.join(body)}</g><g class="h6"><rect x="422" width="30" height="100" fill="#C7EF5F"/></g><g class="bx"><g class="by"><circle r="{r}" fill="{ball}"/><g class="br"><g fill="{line}">{''.join(dim)}</g></g><path clip-path="url(#b)" d="M{-r} {-r}h{2*r}v{2*r}h{-2*r}ZM{cx-Rr:.2f} {cy:.2f}a{Rr:.2f} {Rr:.2f} 0 1 0 {2*Rr:.2f} 0a{Rr:.2f} {Rr:.2f} 0 1 0 {-2*Rr:.2f} 0Z" fill-rule="evenodd" fill="#141614" fill-opacity=".2"/>{edge}</g></g></svg>'''
    (OUT / name).write_text(svg); print(name, len(svg))
art('closing-dark.svg', '#F6F6F3', '#FFFFFF', '#C9CCC2')
art('closing-light.svg', '#141614', '#FFFFFF', '#C9CCC2', f'<circle r="{r - .6}" fill="none" stroke="#141614" stroke-width="1.2"/>')
