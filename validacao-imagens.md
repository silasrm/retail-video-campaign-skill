# Validação visual — storyboard Lila Pitanga

Arquivo validado: `storyboard.png` (1900×2739, prancha única, cenas 01–06)
Data: 29/12 (UTC)

## Ferramenta usada

Pedido: `opencode run --model sandbase/deepseek/deepseek-v4.1-flash-free`.
O endpoint free do sandbase estourou o limite diário (200 req/dia, reset 00:00 UTC) e o
modelo só existe lá como `...-1214:free`. Rodamos a mesma família por rota free alternativa:

- `orcarouter/deepseek/deepseek-v4.1-flash-1214-free` (principal) — aceita imagem, leitura correta
- `orcarouter/z-ai/glm-5.3-flash-free` (segunda opinião)

Descartados por erro: `opencode/nemotron-3.5-super-vl-free` (limite de uso),
`openrouter/nvidia/nemotron-3.5-super-vl:free` e `openrouter/google/gemma-4-*:free`
("Provider returned error" em qualquer anexo de imagem).

Comando base:

```bash
cd ~/Downloads/lila-pitanga-comercial && opencode run \
  --model orcarouter/deepseek/deepseek-v4.1-flash-1214-free \
  --file board_small.jpg \
  "NÃO use ferramentas. Só olhe a imagem anexada ..."
```

> `board_full.jpg` (1900px) e `board_small.jpg` (1250px) foram gerados a partir de
> `storyboard.png` só para a validação (JPEG, payload menor).

## Achados confirmados (validados por mim no PNG e no código-fonte)

| # | Sev. | Onde | Achado | Correção |
|---|------|------|--------|----------|
| 1 | ALTA | Cena 04 | A foto `assets/p3-dolomita-alecrim.webp` já vem suja: sobra de outra embalagem à direita ("A… B… INDICA…"), e o sachê está cortado em cima/embaixo (o "200g" some). | Reenquadrar (recortar ~15% da direita) ou trocar o asset por um recorte fechado só no sachê. |
| 2 | MÉDIA | Cenas 02–05 | As fotos não preenchem o card: faixas brancas (letterbox) em cima e embaixo, produto pequeno. Pior na cena 02 (as duas garrafas ficam minúsculas). | `object-fit: cover` com `object-position` por produto, ou molduras de aspecto fixo; aumentar o zoom do produto. |
| 3 | MÉDIA | Cena 06 | O CTA é um botão pequeno num card quase vazio; o telefone aparece como URL crua, em 18px, e sem ícone do WhatsApp. | Mostrar `(telefone do cliente — ver dados_cliente.json)` em corpo grande dentro/abaixo do botão, ícone do WhatsApp, e centralizar verticalmente o bloco. |
| 4 | MÉDIA | Cena 03 | Anuncia "Argila Branca em Pó" mas a arte dá o mesmo peso à Argila Preta + selo "100% natural". | Recortar a foto no pote de Argila Branca, ou trocar o título para "Argila Branca · com Argila Preta". |
| 5 | BAIXA | Cena 01 | Card quase vazio, logo pequeno — desequilíbrio frente às outras cenas. Aceitável se for intencional (abertura limpa). | Opcional: aumentar o logo ~20%. |
| 6 | BAIXA | Cenas 02–05 | Subtítulos em cinza claro muito pequenos (`STITCH · FENZZA`, `LABORENE · 200G`, `SOUL COSMÉTICOS`) — contraste baixo para story 1080×1920. | Escurecer para #641F10 e subir 2–3 pt. |
| 7 | BAIXA | Cena 05 | Título "Esfoliante Kiwi 100g" convive com o "Hidratante Kiwi" impresso na própria arte; a coluna de texto colada na borda. | Margem interna um pouco maior na arte. |

## Descartado por confirmação do cliente

- Cena 06 — número `(link do WhatsApp — ver dados_cliente.json)`: o modelo apontou falta do 9º dígito, mas o cliente
  confirmou que é o link oficial copiado do perfil e testado. **Mantido como está.**

## Falsos positivos dos modelos (NÃO são bugs)

- "Com niacinfamida" na cena 02 → é **`Com niacinamida`**, correto no HTML e no PNG.
- Erro de leitura de OCR no endereço da cena 06 → o texto do `storyboard.html` está correto
  (o endereço real vem de `dados_cliente.json`).
- "Asteriscos literais `**` na cena 03" → não existem no arquivo.
- "Selo circular" na cena 04 → é só a anotação do roteiro; o selo é retangular arredondado (coerente).
- "Brilho/anel cortado no topo" e "linha Texto: cortada" nas leituras por crop → são as bordas do recorte que eu fiz para ampliar, não existem na prancha.

## Recorte por cena (assets usados, para referência)

| Cena | Asset | Tamanho |
|------|-------|---------|
| 01 | `assets/logo.png` | 375 KB |
| 02 | `assets/p1-agua-micelar.webp` | 480×480 |
| 03 | `assets/p2-argila-branca.webp` | 480×480 |
| 04 | `assets/p3-dolomita-alecrim.webp` | 480×480 |
| 05 | `assets/p4-esfoliante-kiwi.webp` | 480×480 |

## Correções aplicadas (rodada 2)

| Achado | O que foi feito |
|--------|-----------------|
| Cena 04 — foto suja | `recortes.py` gera `assets_clean/p3-dolomita-alecrim.webp` em (0,0,408,344): sai a embalagem vizinha e o corte do "200g"; frame com `aspect-ratio: 408/344` para não cortar "DOLOMITA & ALECRIM". |
| Cena 03 — Argila Preta disputando | `assets_clean/p2-argila-branca.webp` em (230,185,396,462): fecha só no sachê de Argila Branca. Roteiro de movimento atualizado. |
| Letterbox nas fotos | `.photo-wrap` virou quadrado fixo (`aspect-ratio: 1/1`) com `object-fit: cover`; acabaram as faixas brancas. Bloco de foto+copy centralizado verticalmente. |
| Cena 06 — CTA fraco | Botão com ícone do WhatsApp (SVG inline), 31 px; telefone em 30 px (`(telefone do cliente — ver dados_cliente.json)`); `(link do WhatsApp — ver dados_cliente.json)` em 16 px; endereço em 16 px peso 600 cor #5C3423. |
| Contraste dos subtítulos | `.psub` passou de #8B6355 13 px para var(--terracota) #641F10 14 px peso 600. |
| Cena 01 — logo pequeno | `.logo-open` de 88% para 96%. |
| Anotação "selo circular" | Texto do movimento da cena 04 corrigido para "selo retangular". |
| Cena 05 — tilt | Rotação da arte removida no board (fica só na nota de movimento), para não cortar o "Hidratante Kiwi" impresso. |

Ferramentas novas no projeto: `recortes.py` (recortes dos assets) e `render.py`
(HTML -> PNG via Playwright com `channel="chrome"`).

## Verificação (rodada 2, mesmo opencode + modelos free)

- `deepseek/deepseek-v4.1-flash-1214-free`: nenhum corte de texto, nenhuma sobra de produto,
  CTA com bom contraste; restaram só ressalvas BAIXA dentro das artes prontas dos fornecedores
  (rótulos miúdos nas cenas 03/05).
- `z-ai/glm-5.3-flash-free`: "nada crítico restou — só ajustes finos de baixa severidade".
- Ambos ainda apontam o número com 8 dígitos: **mantido**, conforme confirmação do cliente.

## Itens "OK"

Endereço (linha completa e sem corte), hierarquia de preços e selos, acentuação,
alinhamento da grade 2×3, rodapé de paleta/tipografia/transições, CTA comandando a cena 6
em tamanho (mas não em destaque) e ausência de sobreposição de texto.

## Verificação (rodada 3 — artes finais em `frames/`, 1080x1920)

QA **programático** (PIL/numpy), feito via `opencode` com modelo free da OpenRouter
(`nvidia/nemotron-3.5-lightning:free`), porque os modelos free de visão estavam fora do ar
(`z-ai/glm-5.3:free` → 429 rate-limit upstream; `nvidia/nemotron-3.5-super-vl:free` → 503
safety screening indisponível).

| Cena | Tamanho | % fundo creme | Contraste centro×borda | Margem 40 px |
|------|---------|---------------|------------------------|--------------|
| 01 | 1080×1920 ✓ | 98,7% | 11,4 | livre |
| 02 | 1080×1920 ✓ | 53,1% | 350,3 | livre |
| 03 | 1080×1920 ✓ | 41,8% | 284,5 | livre |
| 04 | 1080×1920 ✓ | 61,1% | 217,8 | livre |
| 05 | 1080×1920 ✓ | 30,7% | 345,0 | livre |
| 06 | 1080×1920 ✓ | 91,5% | 15,8 | livre |

- Todas as 6 artes com 1080×1920 exatos.
- Nenhuma faixa de letterbox: as bordas são o creme `#FAF5EF` do fundo, cor da paleta.
- Nenhum pixel de conteúdo nos 40 px de margem → nada encostando ou cortado.
- Área vazia alta só nas cenas 01 e 06 (abertura/encerramento, por design).
- Nenhuma alteração de código foi necessária nesta rodada.

**Pendente:** conferência visual humana (ou nova tentativa com modelo free de visão quando
o pool da OpenRouter voltar), já que o QA acima é só geométrico.
