#!/usr/bin/env python3
"""Vídeos animados do comercial Lila Pitanga — Reels (9:16) e Feed (4:5).

Em vez de dar zoom numa imagem chapada, cada cena é renderizada a partir do
mesmo HTML/CSS aprovado em gen_board.py e animada com a Web Animations API
(entradas em cascata: foto, título, subtítulo, benefício e o preço em destaque).
Cada frame é capturado pelo Playwright no tempo exato e vai por pipe para o
ffmpeg, que costura tudo com crossfade entre as cenas.

Formatos: `reels` (1080x1920) e `feed` (1080x1350). Escolha em `SELECAO` ou
pela linha de comando:

    python3 build_video_anim.py                 # respeita SELECAO
    python3 build_video_anim.py --formato reels # só Reels
    python3 build_video_anim.py --formato feed  # só Feed
    python3 build_video_anim.py --formato ambos # os dois
"""
import argparse
import re
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

import gen_board

BASE = Path(__file__).parent

FPS = 30
XFADE = 0.5               # crossfade entre cenas, feito no ffmpeg

# Quem é gerado quando ninguém passa --formato: "ambos" | "reels" | "feed"
SELECAO = "ambos"

FORMATO_SPEC = {
    "reels": dict(
        w=564, h=1003, largura=1080, altura=1920,
        out="reels-lila-pitanga-animado.mp4",
        css="",
    ),
    # Feed 4:5 (1080x1350): mesma composição, vertical mais curta.
    # A foto encolhe para 76% e a tipografia desce um degrau para caber.
    "feed": dict(
        w=564, h=705, largura=1080, altura=1350,
        out="feed-lila-pitanga-animado.mp4",
        preco_sobre_foto=True,
        css="""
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
        """,
    ),
}

CSS = re.search(r"<style>(.*?)</style>", gen_board.HTML, re.S).group(1)


def frame_css(spec):
    return f"""
  html, body {{ width: {spec['w']}px; height: {spec['h']}px; overflow: hidden; }}
  .board {{ padding: 0; background: none; }}
  .phone {{
    width: {spec['w']}px; height: {spec['h']}px; aspect-ratio: auto;
    border-radius: 0; box-shadow: none; overflow: hidden;
  }}
  .safe {{ display: none; }}
  .prod-stage {{ padding: 8% 6% 8%; justify-content: center; gap: 0; }}
  .price {{ position: static; align-self: flex-end; margin-top: 28px; }}
""" + spec["css"]


TMPL = (
    "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'>"
    "<style>{css}{frame_css}</style></head>"
    "<body><div class='board'><div class='phone'>{corpo}</div></div>"
    "<script>{js}</script></body></html>"
)

# ----------------------------------------------------------------- animação
ANIM_JS = r"""
window.__anims = [];
const A = (sel, kf, opt) => document.querySelectorAll(sel).forEach(el => {
  const a = el.animate(kf, Object.assign(
    {fill: 'both', easing: 'cubic-bezier(.22,.85,.24,1)'}, opt));
  a.pause();
  window.__anims.push(a);
});
window.__seek = t => window.__anims.forEach(a => { a.currentTime = t * 1000; });

const up = (d = 40) => [{opacity: 0, transform: `translateY(${d}px)`},
                        {opacity: 1, transform: 'translateY(0px)'}];
const pop = (s = .55) => [{opacity: 0, transform: `scale(${s})`},
                          {opacity: 1, transform: 'scale(1)'}];

function produto() {
  const D = window.__D;          // duração da cena em ms
  // foto: entra subindo e crescendo suave, com respiro
  A('.photo-wrap', [{opacity: 0, transform: 'scale(.86) translateY(58px)'},
                    {opacity: 1, transform: 'scale(1) translateY(0px)'}],
    {duration: 900, delay: 60});
  // zoom lento contínuo dentro da foto durante toda a cena
  A('.photo', [{transform: 'scale(1)'}, {transform: 'scale(1.10)'}],
    {duration: D, easing: 'linear'});
  A('.photo-wrap', [{transform: 'scale(1)'}, {transform: 'scale(1.015)'}],
    {duration: D, delay: 950, easing: 'linear', fill: 'forwards'});

  // copy em cascata
  A('.pname', up(46), {duration: 700, delay: 400});
  A('.psub',  up(30), {duration: 600, delay: 660});
  A('.pben',  up(30), {duration: 600, delay: 880});

  // preço: entra em "pipoca" e depois pulsa de leve
  // 0.58 * 0.8 = 20% mais rápido que a primeira versão
  const p = Math.round(D * 0.58 * 0.8);
  A('.price', [
    {opacity: 0, transform: 'scale(.45) rotate(-7deg)'},
    {opacity: 1, transform: 'scale(1.10) rotate(2deg)', offset: .7},
    {opacity: 1, transform: 'scale(1) rotate(0deg)'}
  ], {duration: 640, delay: p});
  A('.price', [
    {transform: 'scale(1)'},
    {transform: 'scale(1.05)'},
    {transform: 'scale(1)'}
  ], {duration: 1500, delay: p + 700, easing: 'ease-in-out',
      iterations: Infinity, fill: 'forwards'});

  // formas de fundo em parallax
  ['.blob', '.splash'].forEach(s => A(s, [
    {transform: 'translate3d(0,-26px,0) scale(1)'},
    {transform: 'translate3d(12px,26px,0) scale(1.08)'}],
    {duration: D, easing: 'linear'}));
}

function abertura() {
  const D = window.__D;
  A('.logo-open', [{opacity: 0, transform: 'scale(.78)'},
                   {opacity: 1, transform: 'scale(1)'}],
    {duration: 800, delay: 60});
  A('.logo-open', [{transform: 'scale(1)'}, {transform: 'scale(1.035)'}],
    {duration: D, delay: 860, easing: 'linear', fill: 'forwards'});
  const line = document.querySelector('.open-line');
  if (line) line.style.transformOrigin = 'center';
  A('.open-line', [{opacity: 0, transform: 'scaleX(0)'},
                   {opacity: 1, transform: 'scaleX(1)'}],
    {duration: 700, delay: 240});
  A('.open-tag', up(18), {duration: 620, delay: 380});
}

function encerramento() {
  const D = window.__D;
  A('.logo-end', [{opacity: 0, transform: 'scale(.8)'},
                  {opacity: 1, transform: 'scale(1)'}],
    {duration: 800, delay: 40});
  A('.open-tag', up(16), {duration: 560, delay: 340});
  A('.cta', [{opacity: 0, transform: 'translateY(36px)'},
             {opacity: 1, transform: 'translateY(0px)'}],
    {duration: 560, delay: 620});
  A('.cta-num', [{opacity: 0, transform: 'scale(.72)'},
                 {opacity: 1, transform: 'scale(1.08)', offset: .65},
                 {opacity: 1, transform: 'scale(1)'}],
    {duration: 620, delay: 860});
  A('.cta-link', up(20), {duration: 520, delay: 1140});
  A('.cta-end',  up(20), {duration: 520, delay: 1320});
  A('.open-stack', [{transform: 'scale(1)'}, {transform: 'scale(1.025)'}],
    {duration: D, delay: 1700, easing: 'linear', fill: 'forwards'});
}

({abertura, encerramento, produto})[window.__tipo]();
"""

TIPO = {"01": "abertura", "06": "encerramento"}


def segundos(dur_str):
    return float(dur_str.replace(" s", "").replace(",", "."))


def build(scene, dur, spec):
    js = ANIM_JS.replace("({abertura, encerramento, produto})[window.__tipo]();", "")
    if spec.get("preco_sobre_foto"):
        # no feed o selo de preço fica sobreposto no canto da foto
        js = ("(function(){const p=document.querySelector('.price'),"
              "w=document.querySelector('.photo-wrap');"
              "if(p&&w)w.appendChild(p);})();\n") + js
    js += f"\nwindow.__D = {dur * 1000:.0f};\nwindow.__tipo = '{TIPO.get(scene['n'], 'produto')}';\n"
    js += "({abertura, encerramento, produto})[window.__tipo]();\n"
    return TMPL.format(css=CSS, frame_css=frame_css(spec), corpo=scene["corpo"], js=js)


def render_cena(page, scene, dur, spec):
    """Captura a cena animada frame a frame e devolve um mp4 temporário."""
    html = BASE / "frames" / f"_anim-{scene['n']}.html"
    html.write_text(build(scene, dur, spec), encoding="utf-8")
    tmp = BASE / "frames" / f"_anim-{scene['n']}.mp4"

    ff = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-",
        "-vf", f"scale={spec['largura']}:{spec['altura']}:flags=lanczos",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16",
        "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp),
    ]
    enc = subprocess.Popen(ff, stdin=subprocess.PIPE)

    page.goto(html.as_uri())
    page.wait_for_timeout(250)
    n = round(dur * FPS)
    for i in range(n):
        page.evaluate("window.__seek(%f)" % (i / FPS))
        enc.stdin.write(page.screenshot(type="jpeg", quality=94))
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit(f"ffmpeg falhou na cena {scene['n']}")
    html.unlink()
    print(f"  cena {scene['n']}: {n} frames ({dur:.1f} s)")
    return tmp


def montar(partes, durs, out):
    """Costura os clipes com crossfade usando xfade."""
    entradas = []
    for f in partes:
        entradas += ["-i", str(f)]

    filtros, prev, offset = [], "0:v", durs[0] - XFADE
    for i in range(1, len(partes)):
        saida = f"x{i}"
        filtros.append(
            f"[{prev}][{i}:v]xfade=transition=fade:duration={XFADE}:"
            f"offset={offset:.3f}[{saida}]"
        )
        prev = saida
        offset += durs[i] - XFADE

    total = sum(durs) - XFADE * (len(durs) - 1)
    filtros.append(
        f"[{prev}]fade=t=in:st=0:d=0.35,fade=t=out:st={total - 0.4:.3f}:d=0.4[v]"
    )

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *entradas,
        "-filter_complex", ";".join(filtros), "-map", "[v]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart",
        str(out),
    ]
    if subprocess.run(cmd).returncode != 0:
        raise SystemExit("ffmpeg falhou na montagem")
    return total


def gerar(nome_formato):
    spec = FORMATO_SPEC[nome_formato]
    out = BASE / spec["out"]
    cenas = gen_board.CENAS
    durs = [segundos(c["dur"]) for c in cenas]
    total = sum(durs) - XFADE * (len(cenas) - 1)
    print(f"[{nome_formato}] {spec['largura']}x{spec['altura']} ·",
          "durações:", durs, "→ total", round(total, 2), "s")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": spec["w"], "height": spec["h"]},
                                device_scale_factor=spec["largura"] / spec["w"])
        partes = [render_cena(page, c, d, spec) for c, d in zip(cenas, durs)]
        browser.close()

    montar(partes, durs, out)
    for f in partes:
        f.unlink(missing_ok=True)
    print(f"[{nome_formato}] ok:", out, f"{out.stat().st_size / 1024 / 1024:.2f} MB")


def main():
    ap = argparse.ArgumentParser(description="Gera os vídeos animados do comercial")
    ap.add_argument("--formato", choices=["ambos", "reels", "feed"],
                    default=SELECAO, help="quais formatos gerar (padrão: SELECAO)")
    args = ap.parse_args()

    escolha = args.formato
    ordem = ["reels", "feed"] if escolha == "ambos" else [escolha]
    print("formatos:", ", ".join(ordem))
    for nome in ordem:
        gerar(nome)


if __name__ == "__main__":
    main()
