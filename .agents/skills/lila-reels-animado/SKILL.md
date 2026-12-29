---
name: lila-reels-animado
description: Pipeline dos vídeos da Lila Pitanga — Reels 1080x1920 e Feed 1080x1350 (artes HTML/CSS → vídeo animado → trilha sintetizada com whoosh nas transições e acento no preço). Use ao refazer, regerar ou alterar o comercial, as animações das cenas, o timing do preço, a trilha, os efeitos de transição, a montagem final, ou para escolher entre gerar Reels, Feed ou os dois.
---

# Vídeos animados Lila Pitanga — pipeline completo

Tudo é gerado por código, sem dependência externa de licença: as artes nascem de
HTML/CSS, a animação é dirigida por JavaScript e a trilha é sintetizada em Python.

## Formatos

| formato | arquivo de vídeo | tamanho | uso |
|---|---|---|---|
| `reels` | `reels-lila-pitanga-*.mp4` | 1080×1920 (9:16) | Reels / Stories |
| `feed`  | `feed-lila-pitanga-*.mp4`  | 1080×1350 (4:5)  | vídeo no feed |

**Escolha entre gerar um ou os dois** — cada script tem a constante `SELECAO`
(`"ambos"`, `"reels"` ou `"feed"`) e aceita a flag:

```bash
python3 build_video_anim.py --formato reels   # só 9:16
python3 build_video_anim.py --formato feed    # só 4:5
python3 build_video_anim.py --formato ambos   # os dois (padrão de SELECAO)
```

`gen_frames.py` e `finalizar.py` aceitam a mesma flag. Para "desligar" de vez um
formato, mude `SELECAO` no topo do script — sem editar CSS nem apagar arquivo.

Ordem de execução:

```bash
python3 gen_board.py        # storyboard.html (prancha de 6 cenas)
python3 gen_frames.py --formato ambos      # frames/reels/ e frames/feed/
python3 build_video_anim.py --formato ambos # *_animado.mp4 (mudos, animados)
python3 build_trilha.py     # audio/trilha-lila-pitanga.wav (música + efeitos)
python3 finalizar.py --formato ambos       # *_com-trilha.mp4 (cópia de stream)
```

`build_video.py` (Ken Burns simples sobre `frames/reels/`, 15,5 s) é a versão
antiga e mais leve — só use se pedirem algo sem animação de elementos.

## 1. Artes (`gen_board.py` → `gen_frames.py`)

- `gen_board.py` guarda `CENAS` (n, tc, dur, titulo, corpo, texto, mov) e o CSS.
  `dur` é a fonte da verdade dos tempos: **2 s + 6 s + 6 s + 6 s + 6 s + 4 s**.
- `gen_frames.py` reaproveita o CSS e renderiza cada cena no viewport do formato
  (`reels` 564×1003, `feed` 564×705) com `device_scale_factor = 1080/564`,
  depois reamostra para 1080×1920 / 1080×1350.
- Recortes de produto (tirar embalagem vizinha) ficam em `recortes.py` → `assets_clean/`.

## 2. Animação (`build_video_anim.py`)

- Cada cena é uma página HTML própria com o CSS aprovado + um bloco JS.
- Animação via **Web Animations API**, não CSS `@keyframes`: `el.animate(...)`,
  depois `a.pause()`, e a captura avança com `a.currentTime = t*1000`.
  Isso dá frame exato e determinístico.
- Frame a frame: `page.screenshot(type='jpeg', quality=94)` → pipe no ffmpeg
  (`-f image2pipe -c:v mjpeg`), um mp4 por cena.
- Montagem: `xfade` de **0,5 s** entre cenas + `fade` de 0,35 s na entrada e 0,4 s na saída.

Movimento por tipo de cena:
- **abertura (01)**: logo cresce (0,78→1) e depois respira; linha em `scaleX`; tagline sobe.
- **produto (02–05)**: foto entra subindo (0,86→1) + zoom contínuo 1,00→1,10;
  `pname` / `psub` / `pben` em cascata (46 / 30 / 30 px, defasagem 260 ms);
  selo de preço em "pipoca" e depois pulsando (1 → 1,05, infinito);
  blob/splash em parallax.
- **encerramento (06)**: logo, tagline, CTA subindo, número em pop, link e endereço.

Tempos do preço: fração **0,464** da cena (`D * 0.58 * 0.8`, ou seja, 20% mais
rápido que a primeira versão). Em cena de 6 s → 2,784 s.

### Feed 4:5 (1080×1350)

Não é recorte nem letterbox: o formato tem seu próprio bloco `css` em
`FORMATO_SPEC["feed"]` (duplicado em `gen_frames.py`). A composição é a mesma,
com a vertical mais curta:

- `.photo-wrap` vai a **76%** de largura e centraliza;
- tipografia desce um degrau: `.pname` 25 px, `.psub` 12,5 px, `.pben` 15 px;
- **selo de preço sobreposto na foto** (padrão de feed que converte mais):
  `preco_sobre_foto=True` no spec, um script move `.price` para dentro de
  `.photo-wrap` antes das animações (em `gen_frames.py` é o `JS_PRECO`), e o CSS
  do feed posiciona `absolute; right: 6%; bottom: 6%; font-size: 25px; z-index: 2`.
  No Reels nada muda: o selo segue no fluxo, abaixo do texto.
- cenas 01/06: `.open-stack` com `gap: 13px`, `.logo-open` 80%, `.logo-end` 58%,
  `.cta` 26 px, `.cta-link`/`.cta-end` 14 px.

Se mexer nesses valores, confira com o Playwright: no estado final da cena
(`window.__seek(5.9)`) o `.phone` deve ter `scrollHeight == altura` e `.photo-wrap`
(não pode encostar em `.copy`) e `.price` dentro da tela. O `.open-stack` da cena
06 passa ~5 px do topo **por causa** do `scale(1.025)` da animação — é esperado.

Armadilhas já resolvidas (não repita):
- `1003 * 1080/564 = 1921` px de altura → o x264 recusa altura ímpar.
  Use `-vf scale=1080:1920:flags=lanczos` no encode de cada cena.
- `const D = window.__D` no topo do script roda antes de `__D` existir:
  leia `window.__D` **dentro** de cada função de cena.
- A pulsação infinita do preço precisa de `fill: 'forwards'` (não `'both'`),
  senão o keyframe inicial dela sobrescreve a animação de entrada.
- O `build()` monta o JS sem `import`; a chamada final é
  `({abertura, encerramento, produto})[window.__tipo]()`.

## 3. Trilha e efeitos (`build_trilha.py`)

Música (própria, sem licença): Fá maior, **100 BPM**, 27,5 s.
Progressão **F – Am – B♭ – C**, 1 compasso (2,4 s) por acorde.
Camadas: pad quente (0,085), baixo no 1º e 3º tempos, arpejo kalimba em colcheias
com padrão `[0,2,1,3,2,0,3,1]`, shaker leve nos contratempos.

**Efeitos de transição (obrigatórios neste projeto):**

| Efeito | Onde | Como |
|---|---|---|
| **whoosh** | nos 5 cortes, em `1,5 / 7,0 / 12,5 / 18,0 / 23,5 s` | ruído branco por passa-baixa com corte que varre (pico em 0,55 do efeito), envelope em sino, 0,55 s, ganho **0,52**, começando **0,26 s antes** do corte para o pico cair em cima dele |
| **acento do preço** | em `4,28 / 9,78 / 15,28 / 20,78 s` | sino kalimba em **C6** (ganho 0,33) + **G6** 75 ms depois (0,22) + batida grave ~80 Hz (0,26) |

Os tempos não são chumbados à mão: saem de `DURS` + `XFADE` + `PRICE_FRAC`
(os mesmos números do vídeo). Se mudar a duração de uma cena, os dois se
recalculam sozinhos — por isso `DURS` e `XFADE` existem nos dois scripts.

Mixagem: nivele o **leito musical a −20 dB antes** de somar os efeitos, e feche com
limitador macio `k*tanh(mix/k)` (k = 0,92) em vez de corte seco — corte seco
derruba a música inteira quando o whoosh estoura o pico.
Fade in 0,5 s / fade out 2,0 s. Alvo final: RMS ≈ −14,5 dBFS, pico < 0,8.

## 4. Verificação (sem abrir imagem)

```bash
ffprobe -v error -show_entries format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 reels-lila-pitanga-com-trilha.mp4
```

- **preço entrando**: extraia frames em `t` antes e depois do acento e compare o
  brilho do bloco do selo (região 1560–1720 × 620–1040 px). Fundo ≈ 246, selo ≈ 180.
- **animação viva**: diferença média de pixels entre dois frames da mesma cena
  deve ser > 10 (0 = slide travado).
- **arte final = arte aprovada**: frame do fim da cena vs `frames/cena-XX.png`
  deve dar diff pequeno (≈ 20, só o zoom de 10% da foto).
- **áudio**: RMS por trecho de 5 s (não pode zerar) e energia por banda —
  whoosh aparece em **4–10 kHz** (+25 dB ou mais sobre a base) e o acento em
  **1–2 kHz** (~14 dB, contra base de −13 a +13 conforme o acorde).

## Regras do cliente (não mexa)

- Preços: R$ 9,90 / 10,90 / 8,90 / 11,90.
- **Contato e endereço nunca vão para o repositório.** Ficam em `dados_cliente.json`
  (no `.gitignore`), lidos por `gen_board.py` nas chaves `whatsapp_tel`,
  `whatsapp_url` e `endereco`. Sem esse arquivo o board sai com marcadores genéricos.
  O número tem 8 dígitos por confirmação do cliente — não "corrija" para 9.
- Artefatos que estampam esses dados (frames, storyboard, mp4, áudio) também
  estão no `.gitignore`: gere localmente, nunca versione.
- Paleta: creme `#FAF5EF`, terracota `#641F10`, verde `#3F6B3A`, ouro `#C09247`.

## Modelos free (quando precisar de QA por outro agente)

OpenRouter grátis oscila. Já visto: `z-ai/glm-5.3:free` → 429 (pool esgotado),
`nvidia/nemotron-3.5-super-vl:free` → 503 no screening de imagem,
`nvidia/nemotron-3.5-lightning:free` → funciona, mas é texto (QA geométrico só).
Atalhos do opencode em `~/.free-pi/external-agents.json` (`oc-free`, `oc-vl`, `oc-glm`).
