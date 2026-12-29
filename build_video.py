#!/usr/bin/env python3
"""Monta o Reels 1080x1920 a partir das 6 artes finais em frames/.

Cada cena ganha um zoom lento (tipo Ken Burns) e as cenas se cruzam com
crossfade de 0.5 s. Saída: reels-lila-pitanga.mp4 (H.264, yuv420p, 30 fps).
"""
from pathlib import Path
import subprocess

BASE = Path(__file__).parent
FRAMES = BASE / "frames"
OUT = BASE / "reels-lila-pitanga.mp4"

W, H = 1080, 1920
FPS = 30
SCENE = 3.0        # segundos por cena
XFADE = 0.5        # duração do crossfade
ZOOM_W, ZOOM_H = W * 2, H * 2   # upscale antes do zoom (evita tremida)

cenas = sorted((FRAMES / "reels").glob("cena-*.png"))   # artes 1080x1920
assert len(cenas) == 6, f"esperava 6 cenas, achei {len(cenas)}"

inputs = []
for c in cenas:
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{SCENE}", "-i", str(c)]

filtros = []
for i in range(len(cenas)):
    filtros.append(
        f"[{i}:v]scale={ZOOM_W}:{ZOOM_H}:flags=lanczos,"
        f"zoompan=z='min(1+0.0009*on,1.09)':"
        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d=1:s={W}x{H}:fps={FPS},"
        f"setsar=1,format=yuv420p[v{i}]"
    )

# cadeia de crossfades
offset = SCENE - XFADE
prev = "v0"
for i in range(1, len(cenas)):
    out = f"x{i}"
    filtros.append(
        f"[{prev}][v{i}]xfade=transition=fade:duration={XFADE}:offset={offset:.3f}[{out}]"
    )
    prev = out
    offset += SCENE - XFADE

total = SCENE * len(cenas) - XFADE * (len(cenas) - 1)
filtros.append(f"[{prev}]fade=t=in:st=0:d=0.4,fade=t=out:st={total - 0.4:.3f}:d=0.4[vout]")

cmd = [
    "ffmpeg", "-y", *inputs,
    "-filter_complex", ";".join(filtros),
    "-map", "[vout]",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
    "-pix_fmt", "yuv420p", "-r", str(FPS),
    "-movflags", "+faststart",
    str(OUT),
]

print("duração alvo:", round(total, 2), "s")
res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode != 0:
    print(res.stderr[-3000:])
    raise SystemExit(res.returncode)

print("ok:", OUT, f"{OUT.stat().st_size / 1024 / 1024:.2f} MB")
