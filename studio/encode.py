"""PNG frames to one looping animated WebP: python3 encode.py <frames dir> <out.webp> <quality> <fps> [hold frame 0 for n frames] [width]
Every frame is stored whole. img2webp keeps "nearly equal" pixels of the last frame, and that leaves ghost blocks in the dark."""
import sys, pathlib, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
B = '/opt/homebrew/bin/'
d, out, q, fps = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], float(sys.argv[4]); hold = int(sys.argv[5]) if len(sys.argv) > 5 else 1
size = ['-resize', sys.argv[6], '0'] if len(sys.argv) > 6 else []
fs = sorted(d.glob('*.png')); tmp = pathlib.Path(tempfile.mkdtemp())
def one(f): subprocess.run([B+'cwebp', '-quiet', '-q', q, '-m', '6', '-sns', '70', '-f', '35', '-sharp_yuv', '-alpha_q', '60', *size, str(f), '-o', str(tmp/(f.stem+'.webp'))], check=True)
with ThreadPoolExecutor(8) as e: list(e.map(one, fs))
cmd = [B+'webpmux']; t = 0.
for i, f in enumerate(fs):
    n = t + (hold if i == 0 else 1) * 1000 / fps; cmd += ['-frame', str(tmp/(f.stem+'.webp')), f'+{round(n) - round(t)}+0+0+1-b']; t = n      # replace, never blend
subprocess.run(cmd + ['-loop', '0', '-o', out], check=True, capture_output=True); print(out, len(fs), 'frames', round(t), 'ms', round(pathlib.Path(out).stat().st_size / 1e6, 2), 'MB')
