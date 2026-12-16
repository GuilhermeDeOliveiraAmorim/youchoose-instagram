# Regras de publicação

Valem para tudo que o `youchoose-instagram` gera. Em conflito com uma regra de skill ou de agente, vale esta. Adaptadas das regras do Cartola em Dados (`../cartola-hub/docs/regras-publicacao.md`), sem as de mercado, especialistas e campeonato, que não se aplicam.

## Dados e números

* Ausência de dado é `–` no post e `null` em qualquer JSON. Nunca `0`.
* Nenhum número publicado sai de fora de `conteudo/*.yaml` ou de dado real do app (`../youchoose`). Número de uso (votos, filmes comparados) só com a fonte e a data no YAML. Sem número inventado, sem "milhares de pessoas" sem prova.
* Campo com "A VERIFICAR" no YAML derruba a geração.

## Filmes, imagens e direitos

* **Sem cartaz, foto de ator, frame ou trailer** na arte. Filme aparece pelo título em texto (e ano, se ajudar). O app usa dados e imagens do TMDB, mas a licença do TMDB não cobre republicar imagem em post: conferir antes de mudar esta regra.
* Atribuição: se um post usar dado do TMDB (nota, ano, sinopse), levar "Fonte: TMDB" no rodapé da arte ou na legenda. Isto é suposição a confirmar nos termos do TMDB.
* Sem marca de streaming ou de distribuidora como destaque.

## Promessas e tom

* O ranking é o do usuário, calculado por Elo a partir das escolhas dele. Nunca "o melhor filme", "ranking oficial" ou "a crítica decidiu".
* Honestidade antes de tudo: sem urgência inventada, sem "garantido", sem prometer o que o app não faz.
* Duelo não ridiculariza filme, elenco, diretor ou quem gosta dele. Sem spoiler na capa.
* CTA único por post (votar no uchoose.net). Dois CTAs valem zero.

## Texto

* PT-BR, números no formato brasileiro.
* Nunca travessão (`—`) em texto novo. Na legenda do Instagram ele derruba a geração.
* Limite de legenda: 2.200 caracteres e 30 hashtags (`ig/pautas/conteudo.py`).

## Privacidade (LGPD)

* Nunca dado de usuário do app (nome, e-mail, IP, lista de filmes identificável) em post, legenda ou métrica. Só agregado e anonimizado, e só com fonte.
* Resposta de caixa de pergunta ou comentário de seguidor não vira post com nome ou @ sem autorização da pessoa.
* `.env`, token e resposta crua da API ficam fora do git.
