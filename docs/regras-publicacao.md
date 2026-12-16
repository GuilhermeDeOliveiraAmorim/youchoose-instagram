# Regras de publicação

Valem para tudo que o `youchoose-instagram` gera. Em conflito com uma regra de skill ou de agente, vale esta. Adaptadas das regras do Cartola em Dados (`../cartola-hub/docs/regras-publicacao.md`), sem as de mercado, especialistas e campeonato, que não se aplicam.

## Dados e números

* Ausência de dado é `–` no post e `null` em qualquer JSON. Nunca `0`.
* Nenhum número publicado sai de fora de `conteudo/*.yaml` ou de dado real do app (`../youchoose`). Número de uso (votos, filmes comparados) só com a fonte e a data no YAML. Sem número inventado, sem "milhares de pessoas" sem prova.
* Campo com "A VERIFICAR" no YAML derruba a geração.

## Filmes, imagens e direitos

Revisada em 16/12/2026 por decisão do Guilherme: o perfil volta ao formato de 2021 (duelo com cartaz e quiz de cena). A regra anterior proibia cartaz e frame.

* **Permitido:** cartaz (`poster_path`) e cena (`backdrop_path`) obtidos pela API da TMDB, no duelo e no quiz de cena. Só imagem baixada da TMDB; nunca imagem de outra origem.
* **Proibido na geração automática:** frame tirado de arquivo de vídeo, legenda queimada, foto de ator fora da TMDB, trailer. Frame com legenda só entra como exceção manual, fornecido pelo Guilherme, com a origem anotada no YAML.
* **Uso não comercial.** A licença gratuita da TMDB não cobre uso comercial. Voltou monetização (anúncio, parceria paga, venda)? Esta seção deixa de valer até conferir de novo com a TMDB.
* **Atribuição obrigatória** em todo post com imagem ou dado da TMDB: "Fonte: TMDB" na legenda. O aviso completo ("This product uses the TMDB API but is not endorsed or certified by TMDB") e o logo ficam no site (política de privacidade ou página "sobre"). **A verificar:** os termos consultados não dizem se republicar imagem em rede social é permitido. Conferir em https://www.themoviedb.org/api-terms-of-use antes do primeiro post automático.
* **Direito autoral do cartaz e da cena continua do estúdio.** A TMDB não transfere direito. Risco assumido pelo Guilherme; se vier notificação, o post sai do ar no mesmo dia.
* **Texto de filme (fala, frase, citação):** nunca gerado por IA. Só vale texto com fonte conferida (campo da TMDB como `tagline`, ou fala fornecida pelo Guilherme com a origem). Fala inventada derruba a geração.
* Sem marca de streaming ou de distribuidora como destaque.
* **Story não aceita legenda:** a atribuição "Fonte: TMDB" vai escrita na própria imagem (rodapé). A enquete do story é figurinha posta à mão no app; a API não cria.
* **Cena de quiz:** a imagem de fundo da TMDB costuma vir sem título escrito, mas não há garantia. Quem aprova o PR confere que a cena não entrega o título.
* **Número só real:** o post "quem lidera" usa o ranking e os duelos que a API do site devolve, com piso de votos (30 duelos no total e 5 por filme do pódio). Abaixo disso o post não é gerado.
* **Redator (Claude API):** reescreve só a primeira linha da legenda, nunca fato, número ou fonte. Passa por travas (sem travessão, ponto central, hashtag, número novo); falhou, vale o texto do YAML.

## Promessas e tom

* O ranking é geral: um só por lista, calculado por Elo a partir dos votos de todo mundo. Nunca "seu ranking" nem "ranking personalizado". Nunca "o melhor filme", "ranking oficial" ou "a crítica decidiu".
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
