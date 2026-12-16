---
name: publicar-instagram
model: sonnet
description: Gera o post do YouChoose para o Instagram (@youchoose.app) a partir de conteudo/ e abre o PR de aprovação. Use quando o usuário pedir para "postar no Instagram", "gerar o post", "agendar o duelo" ou equivalente.
---

# Publicar no Instagram

Roda neste repo (`youchoose-instagram`). PT-BR, sem travessão, sem narrar os passos. Regras em `docs/regras-publicacao.md`.

## 1. Antes

- O texto do post já está aprovado em `conteudo/<pauta>.yaml` (sem "A VERIFICAR"). Sem texto, passe pelo `copywriter` (ordem em `CLAUDE.md`).
- `git status --porcelain` limpo; com alteração local, pare e avise.
- Com remote: `git switch main && git pull --ff-only` (o Actions commita em `main`). Sem remote, o estado é só local e a skill para na prévia.

## 2. Prévia

```bash
.venv/bin/python gerar.py duelo [--episodio <id>] [--quando "AAAA-MM-DD HH:MM"]
```

- `ErroFonte` ou `Estouro` é bloqueio: mostre a mensagem e devolva ao `copywriter` ou `diretor-de-arte`.
- Mostre cada `fila/<id>/NN.jpg`, a `legenda.txt` e o horário que o `gerar.py` imprimiu. Confira que o texto bate com o YAML e que toda imagem vem da TMDB, que a legenda tem "Fonte: TMDB" e que não há número ou fala sem fonte.

## 3. PR

Com o aceite do usuário e **só se o repo tiver remote**: apague a pasta da prévia (`rm -rf fila/<id>`) e rode de novo com `--pr`. Mande o link do PR.

- O merge publica no horário. Peça confirmação explícita antes de fazer o merge (`gh pr merge <n> --merge`), mesmo que o usuário já tenha aceitado a prévia.
- Sem token (`IG_TOKEN`) e sem repo público, o merge não publica nada: avise.

## 4. Métricas

Se o usuário perguntar como os posts foram, leia `metricas/RELATORIO.md` depois de um `git pull`. Pauta com alerta de alcance baixo pode virar conversa com o `estrategista-conteudo`.
