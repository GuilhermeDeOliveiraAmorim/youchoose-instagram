# Identidade visual

A do app (`../youchoose/src/app/theme.ts`), aplicada nos slides de `templates/`. Fonte da verdade: as variáveis em `templates/base.html`; se mudar lá, atualize aqui.

## Tipografia
- Título: Archivo 800, condensada (font-stretch 75%), caixa alta. `h1` 112px, `h2` 76px.
- Corpo: Archivo 400. O app usa Inter; ela não está no repo nem no runner do Actions, então o slide usa Archivo (OFL, em `templates/fontes/`). **a verificar** se vale adicionar a Inter.
- Dado e rótulo: IBM Plex Mono (topo, rodapé, chapéu).

## Paleta (tema escuro do app)
- Fundo `#0a0a0f`, fundo 2 `#12121a`, grade `rgba(0,194,255,.06)`
- Texto `#f0f0f0`, texto 2 `#c4c4d4`, texto 3 `#8888aa`, linha `#2a2a44`
- Destaque: verde neon `#39FF14` (marca-texto), azul `#00C2FF` (chapéu e função "escolha")
- Erro `#ff4d4d`

## Ativos distintivos
- Fundo escuro quadriculado de 24px
- Marca verde neon sobre a palavra principal da capa
- Topo "YouChoose" e @youchoose.app; rodapé com uchoose.net e a paginação "arraste →"
- Cartaz e cena só da TMDB, com "Fonte: TMDB" (regra revisada em 16/12/2026, ver `docs/regras-publicacao.md`). Sem logo de streaming ou distribuidora
- Duelo: ciano e rosa-choque (~`#FF1AAA`) como lados A e B sobre a base escura; ver `docs/conceito.md`

## Grade padrão
- Feed 4:5, 1080 x 1350 px; story e reel 9:16, 1080 x 1920 px com área segura de 240 px (topo) a 400 px (base)
- Margem 72px nas laterais e no topo, 64px na base; coluna única
- Logo do app: `../youchoose/public/logo.svg` (não usado nos slides ainda)

## Referências
- Templates: `capa_pergunta.html`, `texto.html`, `cta.html`
