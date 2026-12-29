#!/usr/bin/env python3
"""Recortes limpos dos assets aprovados na validação visual.

- p2 argila branca : fecha no sachê de Argila Branca (sai a Argila Preta)
- p3 dolomita      : remove a embalagem vizinha da direita e o resto de "200g"
"""
from pathlib import Path
from PIL import Image

BASE = Path(__file__).parent
SRC = BASE / "assets"
OUT = BASE / "assets_clean"
OUT.mkdir(exist_ok=True)

# p2 — 480x480 -> fecha no sachê branco/verde de Argila Branca
im = Image.open(SRC / "p2-argila-branca.webp").convert("RGB")
c = im.crop((230, 185, 396, 462))
c = c.resize((480, round(480 * c.height / c.width)), Image.LANCZOS)
c.save(OUT / "p2-argila-branca.webp", "WEBP", quality=92, method=6)
print("p2-argila-branca.webp", c.size)

# p3 — remove o vizinho (borda direita) e o corte do "200g" (rodapé)
im = Image.open(SRC / "p3-dolomita-alecrim.webp").convert("RGB")
c = im.crop((0, 0, 408, 344))
c.save(OUT / "p3-dolomita-alecrim.webp", "WEBP", quality=92, method=6)
print("p3-dolomita-alecrim.webp", c.size)
