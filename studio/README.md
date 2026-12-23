# How the page is made

Everything on the profile is rendered by these scripts. You need Blender, Python with Pillow and NumPy, Google Chrome (it draws the logo prints) and `img2webp` from libwebp. The paths in `run.sh`, `textures.py` and `encode.py` are for macOS.

| File | What it does |
| :-- | :-- |
| `calendar.json` | My public contribution calendar, read from GitHub on 23 December 2026 |
| `hero.py` | The film. One block per day, the ball path, the camera and the lights |
| `ball.py`, `dimples.json` | The golf ball. 348 dimples, with the print done in the shader |
| `balls.py`, `ballprints.py` | The six project balls and what is printed on them |
| `mark.py`, `textures.py` | The CETECH wordmark and the prints for the white ball |
| `hue.py` | Keeps the lime from turning green in the shadows |
| `encode.py` | Turns PNG frames into one looping WebP. Every frame is stored whole, so dark areas stay clean |
| `closing.py` | The wordmark at the end of the page, as an animated SVG |

```bash
python3 textures.py
./run.sh hero.py --all --out wide
./run.sh hero.py --all --tall --w 720 --h 800 --out tall
./run.sh balls.py
python3 hue.py wide wide_h
python3 encode.py wide_h ../art/hero.webp 62 24
python3 encode.py balls/risker ../art/ball-risker.webp 48 20 1 380
python3 closing.py ../art
```

Two folders are left out on purpose. `fonts/` needs Bricolage Grotesque 600 and JetBrains Mono 600, both free on Google Fonts, saved as `Bricolage-600.ttf` and `JBMono-600.ttf`. `logos/` holds the project logos, and those belong to the projects.
