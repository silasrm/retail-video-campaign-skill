#!/usr/bin/env python3
"""Gera a prancha de storyboard (HTML -> PNG) do comercial Lila Pitanga.

Dados de contato do cliente ficam fora do repositório: crie um
`dados_cliente.json` ao lado deste arquivo (já no .gitignore) com:

    {"whatsapp_tel": "00 0000-0000",
     "whatsapp_url": "wa.me/550000000000",
     "endereco": "Nome do Local • Bairro"}

Sem esse arquivo, o board sai com marcadores genéricos.
"""
import base64, json, pathlib

BASE = pathlib.Path(__file__).parent

_DADOS = {}
_p = BASE / "dados_cliente.json"
if _p.exists():
    _DADOS = json.loads(_p.read_text(encoding="utf-8"))

WHATSAPP_TEL = _DADOS.get("whatsapp_tel", "00 0000-0000")
WHATSAPP_URL = _DADOS.get("whatsapp_url", "wa.me/550000000000")
ENDERECO = _DADOS.get("endereco", "Endereço • Bairro")
ASSETS = BASE / "assets"
CLEAN = BASE / "assets_clean"  # recortes limpos (ver recortes.py)


def b64(name, mime, folder=None):
    folder = folder or ASSETS
    data = (folder / name).read_bytes()
    return f"data:{mime};base64," + base64.b64encode(data).decode()


LOGO = b64("logo.png", "image/png")
P1 = b64("p1-agua-micelar.webp", "image/webp")
P2 = b64("p2-argila-branca.webp", "image/webp", CLEAN)
P3 = b64("p3-dolomita-alecrim.webp", "image/webp", CLEAN)
P4 = b64("p4-esfoliante-kiwi.webp", "image/webp")

# ícone do WhatsApp (inline, sem dependência externa)
WA_ICON = (
    '<svg class="wa-ico" viewBox="0 0 24 24" aria-hidden="true">'
    '<path fill="#fff" d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.46 1.32 4.96L2 22l5.25-1.38'
    'a9.9 9.9 0 0 0 4.79 1.22h.01c5.46 0 9.91-4.45 9.91-9.91 0-2.65-1.03-5.14-2.9-7.01'
    'A9.84 9.84 0 0 0 12.04 2Zm0 18.13a8.2 8.2 0 0 1-4.19-1.15l-.3-.18-3.11.82.83-3.04-.2-.31'
    'a8.2 8.2 0 0 1-1.26-4.37c0-4.54 3.7-8.24 8.24-8.24 2.2 0 4.27.86 5.82 2.42a8.18 8.18 0 0 1 2.41 5.83'
    'c0 4.54-3.7 8.22-8.24 8.22Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.16.25-.64.81-.79.97'
    '-.14.17-.29.19-.54.06-.25-.12-1.06-.39-2.02-1.25-.74-.67-1.25-1.49-1.4-1.74-.14-.25-.01-.39.11-.51'
    '.11-.11.25-.29.37-.43.13-.15.17-.25.25-.41.08-.17.04-.31-.02-.43-.06-.12-.56-1.35-.77-1.85-.2-.48-.41-.42-.56-.43'
    'h-.48c-.17 0-.43.06-.66.31-.23.25-.87.85-.87 2.06 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.24 3.74'
    '.59.26 1.05.41 1.41.52.6.19 1.14.16 1.57.1.48-.07 1.47-.6 1.68-1.19.21-.58.21-1.08.14-1.19'
    '-.06-.11-.23-.19-.48-.31Z"/>'
    '</svg>'
)

# ---------------------------------------------------------------- cenas
CENAS = [
    dict(
        n="01", tc="00:00 – 00:02", dur="2,0 s", titulo="ABERTURA",
        corpo=f"""
        <div class="open-stack">
          <img class="logo-open" src="{LOGO}" alt="Lila Pitanga">
          <div class="open-tag">BELEZA &bull; AUTOESTIMA &bull; VOCÊ</div>
          <div class="open-line"></div>
        </div>""",
        texto="Logo + tagline do logo",
        mov="Pincelada da folha se desenha; tagline entra letra por letra; sai por máscara circular.",
    ),
    dict(
        n="02", tc="00:02 – 00:08", dur="6,0 s", titulo="ÁGUA MICELAR FACIAL",
        corpo=f"""
        <div class="prod-stage">
          <div class="photo-wrap"><img class="photo" src="{P1}" alt=""></div>
          <div class="copy">
            <div class="pname">Água Micelar<br>Facial</div>
            <div class="psub">Stitch &bull; Fenzza</div>
            <div class="pben">Com niacinamida</div>
          </div>
          <div class="price">R$ 9,90</div>
        </div>""",
        texto="Água Micelar Facial · Stitch • Fenzza — Com niacinamida — R$ 9,90",
        mov="Card entra em slide lateral com moldura arredondada; preço entra em zoom a +3,8 s e fica até o corte.",
    ),
    dict(
        n="03", tc="00:08 – 00:14", dur="6,0 s", titulo="ARGILA BRANCA 100G",
        corpo=f"""
        <div class="prod-stage alt">
          <div class="blob"></div>
          <div class="photo-wrap"><img class="photo" src="{P2}" alt=""></div>
          <div class="copy">
            <div class="pname">Argila Branca<br>em Pó 100g</div>
            <div class="psub">Sache Laborene</div>
            <div class="pben">100% natural<br><span>peles sensíveis e desidratadas</span></div>
          </div>
          <div class="price">R$ 10,90</div>
        </div>""",
        texto="Argila Branca em Pó 100g · Sache Laborene — 100% natural, peles sensíveis — R$ 10,90",
        mov="Card entra por máscara vertical ascendente; blob verde em parallax; foco fecha no sachê de Argila Branca a +2,2 s.",
    ),
    dict(
        n="04", tc="00:14 – 00:20", dur="6,0 s", titulo="DOLOMITA E ALECRIM",
        corpo=f"""
        <div class="prod-stage alt2">
          <div class="photo-wrap zoom"><img class="photo" src="{P3}" alt=""></div>
          <div class="copy">
            <div class="pname">Dolomita<br>e Alecrim</div>
            <div class="psub">Laborene &bull; 200g</div>
            <div class="pben">Cabelo, corpo e rosto</div>
          </div>
          <div class="price">R$ 8,90</div>
        </div>""",
        texto="Dolomita e Alecrim · Laborene 200g — Cabelo, corpo e rosto — R$ 8,90",
        mov="Zoom-out revelador a partir do recorte fechado; benefício em bloco de 3 palavras; preço entra em selo retangular.",
    ),
    dict(
        n="05", tc="00:20 – 00:26", dur="6,0 s", titulo="ESFOLIANTE KIWI 100G",
        corpo=f"""
        <div class="prod-stage kiwi">
          <div class="splash"></div>
          <div class="photo-wrap tilt"><img class="photo" src="{P4}" alt=""></div>
          <div class="copy">
            <div class="pname">Esfoliante<br>Kiwi 100g</div>
            <div class="psub">Soul Cosméticos</div>
            <div class="pben">Remove as células mortas<br><span>e hidrata profundamente</span></div>
          </div>
          <div class="price">R$ 11,90</div>
        </div>""",
        texto="Esfoliante Corpo e Rosto Kiwi 100g · Soul Cosméticos — Remove as células mortas e hidrata — R$ 11,90",
        mov="Card entra com rotação leve (-4°→0°) e respingo em parallax; transição por cor (verde → creme).",
    ),
    dict(
        n="06", tc="00:26 – 00:30", dur="4,0 s", titulo="ENCERRAMENTO",
        corpo=f"""
        <div class="open-stack end">
          <img class="logo-end" src="{LOGO}" alt="Lila Pitanga">
          <div class="open-tag small">BELEZA &bull; AUTOESTIMA &bull; VOCÊ</div>
          <div class="cta">{WA_ICON}<span>Chame no WhatsApp</span></div>
          <div class="cta-num">{WHATSAPP_TEL}</div>
          <div class="cta-link">{WHATSAPP_URL}</div>
          <div class="cta-end">{ENDERECO}</div>
        </div>""",
        texto=f"Logo + tagline + Chame no WhatsApp · {WHATSAPP_TEL} ({WHATSAPP_URL}) · {ENDERECO}",
        mov="Logo cresce no centro; CTA sobe em slide com o número em destaque; 0,6 s de respiro antes de fechar.",
    ),
]

frames = []
for c in CENAS:
    frames.append(f"""
    <section class="frame">
      <div class="caption">
        <span class="badge">CENA {c['n']}</span>
        <span class="tc">{c['tc']}</span>
        <span class="dur">{c['dur']}</span>
      </div>
      <div class="phone">
        <div class="safe"></div>
        {c['corpo']}
      </div>
      <h3>{c['titulo']}</h3>
      <p class="ontext"><b>Texto:</b> {c['texto']}</p>
      <p class="mov"><b>Movimento:</b> {c['mov']}</p>
    </section>""")

HTML = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Storyboard — Lila Pitanga</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1900px; background: #F0E7DC;
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    color: #4A2018;
  }}
  .board {{
    padding: 56px 64px 72px;
    background: #F5EDE3;
    --terracota: #641F10;
    --creme: #FAF5EF;
    --verde: #3F6B3A;
    --ouro: #C09247;
  }}

  /* ---------- cabeçalho ---------- */
  .head {{
    display: flex; align-items: flex-end; gap: 40px;
    border-bottom: 3px solid var(--terracota);
    padding-bottom: 22px; margin-bottom: 40px;
  }}
  .head img {{ height: 74px; }}
  .head-title {{ font-size: 30px; font-weight: 700; letter-spacing: -.4px; }}
  .head-title span {{ color: var(--terracota); }}
  .specs {{
    margin-left: auto; display: flex; gap: 26px; text-align: right;
  }}
  .specs div {{ font-size: 15px; line-height: 1.35; }}
  .specs b {{ display: block; font-size: 20px; font-weight: 700; color: var(--terracota); }}

  /* ---------- grade ---------- */
  .grid {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 44px 40px;
  }}
  .frame {{ }}
  .caption {{
    display: flex; align-items: center; gap: 10px; margin-bottom: 12px;
  }}
  .badge {{
    background: var(--terracota); color: #fff; font-size: 13px; font-weight: 700;
    letter-spacing: .6px; padding: 5px 10px; border-radius: 5px;
  }}
  .tc {{ font-size: 15px; font-weight: 700; color: #4A2018; font-variant-numeric: tabular-nums; }}
  .dur {{ margin-left: auto; font-size: 13px; color: #8A6A5C; }}

  /* ---------- moldura 9:16 ---------- */
  .phone {{
    position: relative; aspect-ratio: 9 / 16; border-radius: 20px;
    background: var(--creme); overflow: hidden;
    box-shadow: 0 8px 22px rgba(74,32,24,.14), 0 0 0 1px rgba(100,31,16,.16);
  }}
  .safe {{
    position: absolute; inset: 7% 6%; border: 1px dashed rgba(100,31,16,.16);
    border-radius: 10px; pointer-events: none;
  }}
  h3 {{
    font-size: 19px; letter-spacing: 1.2px; margin: 16px 0 8px; color: var(--terracota);
  }}
  .ontext, .mov {{
    font-size: 13.5px; line-height: 1.5; color: #6E4536; margin-bottom: 4px;
  }}
  .ontext b, .mov b {{ color: #4A2018; }}

  /* ---------- cenas de abertura / encerramento ---------- */
  .open-stack {{
    height: 100%; display: flex; flex-direction: column;
    align-items: center; justify-content: center; gap: 26px; padding: 0 12%;
    text-align: center;
  }}
  .logo-open {{ width: 96%; }}
  .logo-end {{ width: 78%; }}
  .open-tag {{
    font-size: 21px; letter-spacing: 4px; color: var(--terracota); font-weight: 600;
  }}
  .open-tag.small {{ font-size: 17px; letter-spacing: 3px; }}
  .open-line {{
    width: 54%; height: 3px; background: var(--terracota); border-radius: 2px; opacity: .85;
  }}
  .cta {{
    margin-top: 10px; background: var(--terracota); color: #fff;
    display: inline-flex; align-items: center; gap: 12px;
    font-size: 31px; font-weight: 700; padding: 18px 34px; border-radius: 999px;
    box-shadow: 0 10px 22px rgba(100,31,16,.26);
  }}
  .wa-ico {{ width: 32px; height: 32px; flex: none; }}
  .cta-num {{
    font-size: 30px; font-weight: 700; color: var(--terracota);
    letter-spacing: 1px; font-variant-numeric: tabular-nums; margin-top: 4px;
  }}
  .cta-link {{ font-size: 16px; color: #5C3423; letter-spacing: .4px; font-weight: 500; }}
  .cta-end {{ font-size: 16px; color: #5C3423; letter-spacing: .6px; font-weight: 600; }}

  /* ---------- cenas de produto ---------- */
  .prod-stage {{
    position: relative; height: 100%; display: flex; flex-direction: column;
    padding: 9% 8% 15%; justify-content: center; gap: 4px;
  }}
  .photo-wrap {{
    flex: 0 0 auto; width: 100%; aspect-ratio: 1 / 1; display: block;
    border-radius: 18px; overflow: hidden; padding: 0;
    background: #EFE3D7; box-shadow: 0 6px 16px rgba(74,32,24,.12);
  }}
  .photo {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .photo-wrap.zoom {{ aspect-ratio: 408 / 344; }}
  .photo-wrap.zoom .photo {{ transform: none; }}
  .photo-wrap.tilt .photo {{ transform: none; }}

  .copy {{ padding: 18px 2px 0; }}
  .pname {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 30px; line-height: 1.05; color: var(--terracota); font-weight: 700;
  }}
  .psub {{
    font-size: 14px; letter-spacing: 1.6px; text-transform: uppercase;
    color: var(--terracota); font-weight: 600; margin-top: 8px;
  }}
  .pben {{
    margin-top: 12px; font-size: 17px; line-height: 1.25; font-weight: 700; color: #3A2A22;
  }}
  .pben span {{ font-weight: 500; font-size: 15px; color: #6E4536; }}

  .price {{
    position: absolute; right: 8%; bottom: 7%;
    background: var(--terracota); color: #fff;
    font-size: 30px; font-weight: 700; letter-spacing: -.4px;
    padding: 12px 22px; border-radius: 14px;
    box-shadow: 0 6px 14px rgba(100,31,16,.28);
  }}

  /* variações de fundo por cena */
  .prod-stage.alt {{ background: linear-gradient(180deg, #FAF5EF 55%, #EAF0E4 100%); }}
  .prod-stage.alt .blob {{
    position: absolute; left: -18%; top: -12%; width: 78%; aspect-ratio: 1;
    background: radial-gradient(circle at 40% 40%, rgba(63,107,58,.22), transparent 70%);
    border-radius: 50%;
  }}
  .prod-stage.alt2 {{ background: linear-gradient(180deg, #FAF5EF 60%, #EEF2E6 100%); }}
  .prod-stage.kiwi {{ background: linear-gradient(180deg, #FAF5EF 52%, #E4EFD6 100%); }}
  .prod-stage.kiwi .splash {{
    position: absolute; right: -10%; bottom: 28%; width: 62%; aspect-ratio: 1;
    background: radial-gradient(circle at 50% 50%, rgba(120,170,70,.22), transparent 68%);
    border-radius: 50%;
  }}

  /* ---------- rodapé ---------- */
  .foot {{
    margin-top: 44px; padding-top: 20px; border-top: 1px solid rgba(100,31,16,.22);
    display: flex; gap: 48px; font-size: 14px; color: #6E4536; line-height: 1.55;
  }}
  .foot b {{ color: var(--terracota); }}
</style>
</head>
<body>
<div class="board">

  <header class="head">
    <img src="{LOGO}" alt="Lila Pitanga">
    <div class="head-title">STORYBOARD &nbsp;·&nbsp; <span>VITRINE DE VARIEDADE — 4 PRODUTOS</span></div>
    <div class="specs">
      <div><b>30 s</b>duração</div>
      <div><b>9:16</b>1080 × 1920</div>
      <div><b>30 fps</b>Stories / Reels</div>
      <div><b>pt-BR</b>textos na tela</div>
    </div>
  </header>

  <div class="grid">
    {''.join(frames)}
  </div>

  <footer class="foot">
    <div><b>Paleta:</b> terracota #641F10 (cor do logo) · creme #FAF5EF · verde-folha #3F6B3A · ouro #C09247 (só no selo de preço)</div>
    <div><b>Tipografia:</b> títulos em serifada display (diálogo com o logo); apoio em sans caixa alta espaçada.</div>
    <div><b>Transições:</b> máscara circular (1→2), máscara vertical (2→3), zoom revelador (3→4), corte por cor (4→5), fade creme (5→6).</div>
  </footer>

</div>
</body>
</html>
"""

(BASE / "storyboard.html").write_text(HTML, encoding="utf-8")
print("storyboard.html escrito:", len(HTML), "bytes")
