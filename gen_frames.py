#!/usr/bin/env python3
"""Exporta as artes finais do comercial (uma por cena, por formato).

Reaproveita o CSS e o HTML das cenas de gen_board.py, renderiza cada cena com
device_scale_factor e grava a arte final no tamanho exato do formato.

    python3 gen_frames.py                  # respeita SELECAO
    python3 gen_frames.py --formato reels  # 1080x1920  -> frames/reels/
    python3 gen_frames.py --formato feed   # 1080x1350  -> frames/feed/
    python3 gen_frames.py --formato ambos
"""
import argparse
import re
from pathlib import Path

from playwright.sync_api import sync_playwright
from PIL import Image

import gen_board  # noqa: F401  (gera storyboard.html ao importar)

BASE = Path(__file__).parent
FRAMES = BASE / "frames"
FRAMES.mkdir(exist_ok=True)

CSS = re.search(r"<style>(.*?)</style>", gen_board.HTML, re.S).group(1)

# Quem é gerado quando ninguém passa --formato: "ambos" | "reels" | "feed"
SELECAO = "ambos"

FORMATO_SPEC = {
    "reels": dict(w=564, h=1003, largura=1080, altura=1920, css=""),
    "feed": dict(w=564, h=705, largura=1080, altura=1350, preco_sobre_foto=True, css="""
        .photo-wrap { position: relative; }
        .price { position: absolute; right: 6%; bottom: 6%; margin: 0;
                 font-size: 25px; padding: 9px 16px; z-index: 2; }
        .prod-stage { padding: 5.5% 8% 5%; gap: 8px; }
        .photo-wrap { width: 76%; align-self: center; }
        .copy { padding: 12px 2px 0; }
        .pname { font-size: 25px; line-height: 1.04; }
        .psub { font-size: 12.5px; margin-top: 6px; letter-spacing: 1.4px; }
        .pben { margin-top: 9px; font-size: 15px; }
        .pben span { font-size: 13px; }
        .open-stack { gap: 13px; }
        .logo-open { width: 80%; }
        .logo-end { width: 58%; }
        .cta { font-size: 26px; padding: 14px 28px; }
        .wa-ico { width: 27px; height: 27px; }
        .cta-num { font-size: 25px; }
        .cta-link, .cta-end { font-size: 14px; }
    """),
}


def frame_css(spec):
    return f"""
  html, body {{ width: {spec['w']}px; height: {spec['h']}px; overflow: hidden; }}
  .board {{ padding: 0; background: none; }}
  .phone {{
    width: {spec['w']}px; height: {spec['h']}px; aspect-ratio: auto;
    border-radius: 0; box-shadow: none;
  }}
  .safe {{ display: none; }}
  .prod-stage {{ padding: 8% 6% 8%; justify-content: center; gap: 0; }}
  .price {{ position: static; align-self: flex-end; margin-top: 28px; }}
""" + spec["css"]


TMPL = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><style>{css}{frame_css}</style></head>
<body><div class="board"><div class="phone">{corpo}</div></div>{js}</body></html>"""

# no feed o selo de preço fica sobreposto no canto da foto
JS_PRECO = ("<script>(function(){const p=document.querySelector('.price'),"
            "w=document.querySelector('.photo-wrap');"
            "if(p&&w)w.appendChild(p);})();</script>")


def build(scene, spec):
    return TMPL.format(css=CSS, frame_css=frame_css(spec), corpo=scene["corpo"],
                       js=JS_PRECO if spec.get("preco_sobre_foto") else "")


def gerar(nome_formato):
    spec = FORMATO_SPEC[nome_formato]
    out = FRAMES / nome_formato
    out.mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(
            viewport={"width": spec["w"], "height": spec["h"]},
            device_scale_factor=spec["largura"] / spec["w"],
        )
        for scene in gen_board.CENAS:
            n = scene["n"]
            html_path = out / f"cena-{n}.html"
            html_path.write_text(build(scene, spec), encoding="utf-8")
            page.goto(html_path.as_uri())
            page.wait_for_timeout(350)
            tmp = out / f"_tmp-{n}.png"
            page.screenshot(path=str(tmp))
            im = (Image.open(tmp).convert("RGB")
                  .resize((spec["largura"], spec["altura"]), Image.LANCZOS))
            dest = out / f"cena-{n}.png"
            im.save(dest, optimize=True)
            tmp.unlink()
            html_path.unlink()
            print(f"[{nome_formato}] cena-{n}.png", im.size,
                  f"{dest.stat().st_size/1024:.0f} KB")
        browser.close()


def main():
    ap = argparse.ArgumentParser(description="Exporta as artes finais")
    ap.add_argument("--formato", choices=["ambos", "reels", "feed"],
                    default=SELECAO, help="quais formatos gerar (padrão: SELECAO)")
    args = ap.parse_args()

    ordem = ["reels", "feed"] if args.formato == "ambos" else [args.formato]
    print("formatos:", ", ".join(ordem))
    for nome in ordem:
        gerar(nome)


if __name__ == "__main__":
    main()
