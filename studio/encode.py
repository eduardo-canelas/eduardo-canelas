"""PNG frames to one looping animated WebP: python3 encode.py <frames dir> <out.webp> <quality> <fps> [hold frame 0 for n frames]"""
import sys, pathlib, subprocess
d, out, q, fps = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], float(sys.argv[4]); hold = int(sys.argv[5]) if len(sys.argv) > 5 else 1
fs = sorted(d.glob('*.png')); cmd = ['/opt/homebrew/bin/img2webp', '-loop', '0', '-kmin', '9', '-kmax', '48', '-lossy', '-q', q, '-m', '4']
t = 0.
for i, f in enumerate(fs):
    n = t + (hold if i == 0 else 1) * 1000 / fps; cmd += ['-d', str(round(n) - round(t)), str(f)]; t = n
subprocess.run(cmd + ['-o', out], check=True, capture_output=True); print(out, len(fs), 'frames', round(t), 'ms', round(pathlib.Path(out).stat().st_size / 1e6, 2), 'MB')
