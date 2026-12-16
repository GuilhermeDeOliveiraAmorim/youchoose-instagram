# Instagram do YouChoose

Automação do [@youchoose.app](https://www.instagram.com/youchoose.app/): gera os posts do texto em `conteudo/`, publica pela API oficial do Instagram no GitHub Actions e coleta as métricas. Vitrine do app https://uchoose.net/ (repo `../youchoose`). Derivado do `../agendamento` do Cartola em Dados, sem os dados do modelo. Detalhes em `README.md`.

## Estado

Montado em 16/12/2026, **só local**: sem remote, sem token, sem post na fila. Nada publica até o Guilherme criar o repo público no GitHub, gravar o segredo `IG_TOKEN` (passo a passo em `README.md`) e aprovar um PR. Frente de portfólio, teto de 2h/semana (ver `../youchoose/CLAUDE.md`).

## Agentes de conteúdo

Subagentes em `.claude/agents/` e skills em `.claude/skills/`. Servem para pauta nova, mudança de legenda ou arte e análise de métricas. Siga a ordem sem pular etapas:

1. `estrategista-conteudo` decide se a peça deve existir e com que ângulo
2. `copywriter` escreve o texto (vai para `conteudo/<pauta>.yaml`)
3. `diretor-de-arte` (carrossel, em `templates/`) ou `roteirista-reels` (vídeo, ainda sem pipeline) especifica a execução
4. `dev-pautas` implementa em `ig/` e `templates/`
5. `revisor-senior` aprova ou devolve com pendências
6. `analista-performance` fecha o ciclo com `metricas/` e alimenta o próximo

A skill `publicar-instagram` roda `gerar.py` e abre o PR de aprovação.

Rotina automática: `semanal.py` (calendário, posts da semana, filtros e PR), com `gerar_duelos.py`, `gerar_quiz.py` e `gerar_lider.py` por baixo; `ig/filtros.py` reprova post com problema; `ig/redator.py` só reescreve a abertura da legenda. O ranking do site é geral, nunca "seu ranking".

Duelos em série: `gerar_duelos.py` cria `conteudo/duelo_filmes.yaml` a partir de uma candidata do repo `youchoose`; a pauta `duelo_filmes` baixa cartazes só de `image.tmdb.org` e exige "Fonte: TMDB" na legenda. Testes: `python -m pytest` (deps em `requirements-dev.txt`).

## Regras

* O contexto do perfil vive em `contexto/` (perfil, tom de voz, identidade visual). Agente lê o arquivo, não pergunta o que já está escrito. Campo "a preencher" vira suposição declarada.
* Regras de publicação em `docs/regras-publicacao.md`; valem acima de qualquer skill.
* Histórico de testes em `metricas/testes.md`, atualização obrigatória a cada teste.
* Nenhum agente afirma comportamento de algoritmo como fato nem inventa número de desempenho, depoimento ou especificação técnica.
* Especificação de plataforma vem da skill `formatos-instagram`, sempre revalidada; o que não foi confirmado é marcado "a verificar".

## Git

* `main` é produção: o Actions publica o que está na fila de `main`.
* Posts entram por PR (`gerar.py --pr`). Código entra por branch e PR para `main`, Conventional Commits em PT-BR, com o rodapé de atribuição padrão.
* O Actions commita direto em `main` (`chore(fila): estado da publicação`, `chore(metricas): coleta de ...`). Antes de criar branch, `git pull --ff-only`.
* Nunca commitar token, `.env` ou resposta da API. Push, merge e segredo só com pedido explícito do Guilherme.

## Idioma e estilo

PT-BR em tudo. Nunca travessão (`—`) nem ponto central ou bolinha (`·`, `•`) para separar palavras ou frases, nem em legenda (derruba a geração). Mensagens curtas e diretas, sem narrar os passos.
