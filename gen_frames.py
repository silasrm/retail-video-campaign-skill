#!/usr/bin/env python3
"""Exporta as artes finais 1080x1920 (uma por cena) a partir do layout do storyboard.

Reaproveita o CSS e o HTML das cenas de gen_board.py, renderiza cada cena em
564x1003 com device_scale_factor ~1.915 e reamostra para exatamente 1080x1920.
"""
import re
from pathlib import Path

from playwright.sync_api import sync_playwright
from PIL import Image

import gen_board  # noqa: F401  (gera storyboard.html ao importar)

BASE = Path(__file__).parent
OUT = BASE / "frames"
OUT.mkdir(exist_ok=True)

CSS = re.search(r"<style>(.*?)</style>", gen_board.HTML, re.S).group(1)

W, H = 564, 1003

FRAME_CSS = f"""
  html, body {{ width: {W}px; height: {H}px; overflow: hidden; }}
  .board {{ padding: 0; background: none; }}
  .phone {{
    width: {W}px; height: {H}px; aspect-ratio: auto;
    border-radius: 0; box-shadow: none;
  }}
  .safe {{ display: none; }}

  /* artes finais: bloco centralizado, sem vão morto entre copy e preço */
  .prod-stage {{ padding: 8% 6% 8%; justify-content: center; gap: 0; }}
  .price {{ position: static; align-self: flex-end; margin-top: 28px; }}
"""

TMPL = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><style>{css}{frame_css}</style></head>
<body><div class="board"><div class="phone">{corpo}</div></div></body></html>"""


def build(scene):
    return TMPL.format(css=CSS, frame_css=FRAME_CSS, corpo=scene["corpo"])


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(
            viewport={"width": W, "height": H},
            device_scale_factor=1080 / W,
        )
        for scene in gen_board.CENAS:
            n = scene["n"]
            html_path = OUT / f"cena-{n}.html"
            html_path.write_text(build(scene), encoding="utf-8")
            page.goto(html_path.as_uri())
            page.wait_for_timeout(350)
            tmp = OUT / f"_tmp-{n}.png"
            page.screenshot(path=str(tmp))
            im = Image.open(tmp).convert("RGB").resize((1080, 1920), Image.LANCZOS)
            out = OUT / f"cena-{n}.png"
            im.save(out, optimize=True)
            tmp.unlink()
            html_path.unlink()
            print(f"cena-{n}.png", im.size, f"{out.stat().st_size/1024:.0f} KB")
        browser.close()


if __name__ == "__main__":
    main()
