# Limites de texto por template (seção 4)

Os limites são conferidos no código (`LIMITES` em `ig/pautas/conteudo.py`) e derrubam a geração. Passou do limite, volta ao `copywriter`. A guarda do render (`render.Estouro`) vale além destes: mede o slide no Chrome e falha se o conteúdo passar do rodapé ou da lateral.

Telas: feed 1080 x 1350 (4:5); story e reel 1080 x 1920 (9:16), com conteúdo entre 240 px do topo e 400 px da base (`ig/config.py`, medidas a verificar no aparelho).

| Template | Campo | Feed | Reel |
| --- | --- | --- | --- |
| todos | `chapeu` | 30 | 30 |
| `capa_pergunta.html` | `titulo` + `marca` | 72 | 55 |
| `capa_pergunta.html` | `selo.etiqueta` / `selo.texto` | 40 / 38 | 40 / 38 |
| `texto.html` | `titulo` | 44 | 40 |
| `texto.html` | `texto` (sem lista) | 220 | 180 |
| `texto.html` | `texto` (com lista) | 110 | 60 |
| `texto.html` | `nota` | 85 | 75 |
| `texto.html` | `itens` | até 4 sem nota (80 cada) ou 3 (120; 90 com nota); no reel até 3 (90) | |
| `cta.html` | `titulo` / `texto` | 40 / 120 | 40 / 110 |

Os limites vieram do Cartola em Dados, medidos com a fonte Source Serif 4. O YouChoose usa Archivo no corpo (`templates/base.html`), que é mais larga ou mais estreita conforme o texto: se um slide estourar com texto dentro do limite, reduza o limite aqui e em `LIMITES`.

Templates que existem (base em `base.html`): `capa_pergunta.html`, `texto.html`, `cta.html`, `duelo.html`, `duelo_story.html`, `quiz.html`, `quiz_resposta.html`, `lider.html`.

| Template | Campo | Limite |
| --- | --- | --- |
| `duelo.html`, `duelo_story.html` | `titulo_a` / `titulo_b` | 50 |
| `quiz.html` | `dica` | 90 |
| `quiz_resposta.html` | `titulo` / `detalhe` | 40 / 60 |
| `lider.html` | `nome` / `titulo` de cada item | 40 / 34 |

`duelo.html` mostra dois cartazes lado a lado (ciano e rosa-choque). `duelo_story.html` é o 9:16, com folga abaixo da pergunta para a enquete. `quiz.html` mostra a cena sem o título e a dica; `quiz_resposta.html` revela o filme. `lider.html` mostra o pódio com os duelos reais do site. Precisa de outro layout (duelo lado a lado, por exemplo): abrir pelo `diretor-de-arte`, implementar pelo `dev-pautas`.
