"""Balls to looping WebP with transparency: uv run --with pillow python encode_balls.py <out dir> [quality width]"""
import sys, pathlib
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); Q, W = [int(x) for x in sys.argv[2:4]] or [45, 380]
def one(d):
    ims = []
    for f in sorted(d.glob('*.png')):
        m = Image.open(f).convert('RGBa'); m = m.resize((W, round(m.height * W / m.width)), Image.LANCZOS).convert('RGBA')      # premultiplied, so edges stay clean
        a = m.getchannel('A').point(lambda v: 0 if v < 6 else 255 if v > 249 else v); m.putalpha(a); ims.append(m)
    p = OUT / f'ball-{d.name}.webp'; ims[0].save(p, save_all=True, append_images=ims[1:], duration=50, loop=0, quality=Q, alpha_quality=50, method=4, kmin=9, kmax=40)
    ims[0].save(OUT / f'ball-{d.name}-still.webp', quality=88, method=6); return f'{p.name} {p.stat().st_size // 1000} KB'
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as e: print(*e.map(one, sorted(p for p in pathlib.Path('balls').iterdir() if p.is_dir())), sep='\n')
