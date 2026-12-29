# Lila Pitanga — vídeos animados por código

Pipeline que transforma HTML/CSS em dois vídeos de Instagram (Reels 9:16 e Feed 4:5),
com animação por elemento, trilha sintetizada e efeitos de transição — tudo gerado
localmente, sem banco de imagens e sem música licenciada.

Guias de execução e decisões de design: `.agents/skills/lila-reels-animado/SKILL.md`.

## O que sai no final

| formato | arquivo final | tamanho |
|---|---|---|
| `reels` | `reels-lila-pitanga-com-trilha.mp4` | 1080×1920, 27,5 s, 30 fps |
| `feed`  | `feed-lila-pitanga-com-trilha.mp4`  | 1080×1350, 27,5 s, 30 fps |

Ambos com H.264 + AAC 192 kbps estéreo e `+faststart`.

## Requisitos

- Python 3.10+
- `ffmpeg` e `ffprobe` no PATH
- Google Chrome instalado (o Playwright usa `channel="chrome"`)
- Dependências: `pip install -r requirements.txt`

```bash
pip install -r requirements.txt
python3 -m playwright install chromium   # só se o Chrome do sistema não servir
```

## Configuração do cliente (não vem no clone)

Os dados de contato **não ficam no repositório**. Copie o modelo e preencha:

```bash
cp dados_cliente.example.json dados_cliente.json
```

```json
{
  "whatsapp_tel": "00 0000-0000",
  "whatsapp_url": "wa.me/550000000000",
  "endereco": "Nome do Local • Bairro"
}
```

`gen_board.py` lê esse arquivo. **Sem ele o pipeline roda normalmente**, mas a cena 06
sai com esses marcadores genéricos no lugar do telefone, do link e do endereço.
`dados_cliente.json` está no `.gitignore` — nunca versione.

## Rodar em 5 comandos

```bash
python3 gen_board.py                        # storyboard.html (prancha das 6 cenas)
python3 gen_frames.py --formato ambos       # artes finais em frames/reels e frames/feed
python3 build_video_anim.py --formato ambos # *_animado.mp4 (mudos, animados)
python3 build_trilha.py                     # audio/trilha-lila-pitanga.wav
python3 finalizar.py --formato ambos        # *_com-trilha.mp4 (vídeo + trilha)
```

Tempo aproximado: ~15 s para o board, ~30 s para as artes, ~2 min por formato de
vídeo, ~10 s para a trilha e o mux é instantâneo (cópia de stream).

## Escolher um formato ou os dois

Cada script aceita `--formato reels|feed|ambos`. Para mudar o padrão de vez, edite a
constante `SELECAO` no topo de `build_video_anim.py`, `gen_frames.py` ou `finalizar.py`.

```bash
python3 build_video_anim.py --formato feed    # só o 4:5
python3 finalizar.py --formato reels          # só o 9:16
```

## Mapa dos arquivos

| arquivo | o que faz |
|---|---|
| `gen_board.py` | `CENAS` (conteúdo, tempos e CSS) e a prancha `storyboard.html` |
| `gen_frames.py` | artes finais estáticas por formato (`frames/reels/`, `frames/feed/`) |
| `build_video_anim.py` | renderiza cada cena animada frame a frame e monta o vídeo mudo |
| `build_trilha.py` | sintetiza a música e os efeitos (whoosh nos cortes, acento no preço) |
| `finalizar.py` | cola a trilha nos vídeos, sem recodificar (stream copy) |
| `build_video.py` | versão antiga e leve: Ken Burns sobre `frames/reels/`, 15,5 s |
| `recortes.py` | recorta os assets sujos em `assets_clean/` |
| `render.py` | `storyboard.html` → `storyboard.png` |
| `validacao-imagens.md` | histórico das rodadas de QA e critérios acordados |
| `assets/`, `assets_clean/` | logo e fotos dos produtos |
| `dados_cliente.json` | **(local, gitignored)** contato do cliente |

Gerados e ignorados pelo git: `frames/`, `audio/`, `*.mp4`, `storyboard.html`,
`storyboard.png`, `board_*.jpg`.

## Checagem rápida depois de gerar

```bash
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,nb_frames \
  -of default=noprint_wrappers=1 feed-lila-pitanga-com-trilha.mp4
```

Detalhes de verificação por pixel/energia de banda e as armadilhas já resolvidas
(viewport 1921 px, `window.__D`, `fill: 'forwards'`) estão na skill.
