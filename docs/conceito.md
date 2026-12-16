# Conceito do You Choose (2021 a hoje)

Fonte: pasta "YOU CHOOSE" do Drive do Guilherme (mar/2021) e capturas do perfil @youchoose.app em 16/12/2026. O que está marcado **hipótese** não foi confirmado.

## A ideia
Um perfil de cinema que faz o público **escolher**: entre dois filmes (duelo) ou descobrindo de que filme é uma cena (quiz). O app uchoose.net (voto + ranking Elo) é a evolução do duelo manual de 2021.

## Formatos que existiram em 2021

| Formato | Onde | Como era |
| --- | --- | --- |
| **Duelo** | story "You Choose" e post | Tela dividida ao meio, ciano à esquerda e rosa-choque à direita, cartaz de um filme em cada lado, "Título (ano)", diretor no topo, logo YC na junção. No story, botões "<-" e "->" (enquete). Round-robin por diretor: Nolan (11 filmes, 55 duelos) e Capitão América. |
| **Quiz "Qual é o filme?"** | post em carrossel e story | Duas cenas empilhadas com legenda amarela em português, uma fala e a resposta (ex.: "Você é familiarizado com a frase..." / "É mentira..."). A legenda do post revela: título, título original, nota IMDb, diretor, roteiristas, atores, hashtags. |
| **Bio de diretor** | post em carrossel | Foto do diretor e texto biográfico (no exemplo, texto de terceiro creditado "Adoro Cinema"). |
| **Frases** | story | Citação do filme sobre foto em duotom, com personagem e filme. |

Marca: círculo verde-petróleo com Y ciano e C verde neon em forma de seta. Ícone de duelo: círculo ciano e rosa com duas setas.

## Identidade para o ciclo novo (mesclagem, decisão do Guilherme)
Base do app (`contexto/identidade-visual.md`: fundo escuro, verde neon `#39FF14`, azul `#00C2FF`) mais os dois lados do duelo (ciano e rosa-choque, aprox. `#FF1AAA`). Rosa só no duelo, como cor do "lado B". Tipografia e grade seguem `templates/base.html`. Layouts novos de duelo lado a lado e de quiz: abrir pelo `diretor-de-arte`.

## Automação total (desenho)
1. **Pauta:** a partir de uma lista do app (`../youchoose/data/lists.json`), gerar duelos (round-robin ou pares do `PairSelectionService`).
2. **Dados e imagens:** TMDB (título, ano, diretor, elenco, nota, cartaz, backdrop), com atribuição.
3. **Texto:** o modelo escreve só o que não é fato de filme (gancho, CTA). Fato vem da TMDB; fala não é inventada.
4. **Filtros automáticos** antes de publicar: `docs/regras-publicacao.md` (sem travessão, sem número sem fonte, sem fala inventada, atribuição presente, limites de texto, render sem estouro).
5. **Ciclo fechado:** voto no site, ranking Elo, post "quem lidera na lista X" com dado real e data.
6. **Publicação:** Actions semanal.

## Pontos abertos
* Quiz de cena (feito): backdrop da TMDB sem legenda mais dica verificável (ano e letras do título); a fala fica para exceção manual. A cena às vezes pode trazer o título escrito: conferir no PR.
* Status (16/12/2026): duelo, story de duelo, quiz de cena, quem lidera, filtros, rotina semanal e redator estão prontos e testados. Falta ligar: remote público no GitHub, segredos `ANTHROPIC_API_KEY` e `IG_TOKEN`, e a opção "Allow GitHub Actions to create pull requests".
* Enquete do story: a API não cria figurinha; o story deixa folga e a enquete é posta à mão.
* Termos da TMDB sobre republicar imagem em rede social: a verificar.
* Nível de autonomia: o Guilherme escolheu "autônomo com filtros". Enquanto o repo não tem remote, token e segredos, nada publica.
