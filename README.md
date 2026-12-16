# Instagram do YouChoose

Automação do [@youchoose.app](https://www.instagram.com/youchoose.app/): gera os posts a partir do texto aprovado em `conteudo/`, agenda, publica pela API oficial do Instagram e coleta as métricas. Vitrine do app https://uchoose.net/. Derivado do `agendamento` do Cartola em Dados, sem os dados do modelo.

**Estado (16/12/2026):** montado só local. Sem remote, sem token, nenhum post na fila. A pauta `duelo` tem um duelo de exemplo para o gerador funcionar; troque por filmes reais antes de publicar.

## Duelos em série (round-robin)

```
.venv/bin/python gerar_duelos.py ../youchoose/data/candidatas/<diretor>.json --inicio "2027-01-05 18:00" --cada-dias 2
.venv/bin/python gerar.py duelo_filmes --episodio <id>
```

Gera todos os confrontos de uma lista (cada par uma vez, lados alternados) em `conteudo/duelo_filmes.yaml`. Imagens e dados vêm da TMDB (uso não comercial). Testes: `.venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m pytest`.

## Pautas

| Pauta | Formato | Quando publica | O que mostra |
| --- | --- | --- | --- |
| `duelo_filmes` | carrossel, 2 slides (cartazes lado a lado com a pergunta, convite a votar) | data do campo `grade` | duelo de uma lista de filmes, gerado por `gerar_duelos.py` a partir de uma candidata do repo `youchoose`; cartazes baixados da TMDB (só `image.tmdb.org`) e legenda com "Fonte: TMDB" |
| `duelo` | carrossel, 3 slides (capa com a pergunta, os dois lados, convite a votar) | data do campo `grade` do duelo, ou `--quando` | dois filmes frente a frente e a chamada para o uchoose.net |

Pauta nova: um arquivo em `ig/pautas/` com `montar(ano, None, opcoes)`, `SEM_RODADA = True`, o registro em `ig/pautas/__init__.py` e o texto em `conteudo/<pauta>.yaml`. O formato sai do campo `formato` do dict (carrossel por padrão, `story` ou `reel`); o contrato está no docstring de `ig/pautas/__init__.py`. Regras em `docs/regras-publicacao.md`.

## Fluxo

```
conteudo/duelo.yaml (texto aprovado)
        ▼
gerar.py duelo [--episodio id] [--quando ...] --pr    local: renderiza os JPEG e abre um PR com a prévia
        ▼  merge do PR = aprovação
GitHub Actions publicar.yml  no merge e a cada 30 min: publica o que está no horário
GitHub Actions metricas.yml  todo dia 09:00: métricas dos posts e da conta, metricas/RELATORIO.md
GitHub Actions token.yml     toda segunda: renova o token (só no login do Instagram legado)
```

As imagens são servidas pelo próprio repositório (`raw.githubusercontent.com`), por isso **o repositório precisa ser público**. Por isso, nunca ponha nada privado aqui. Os segredos ficam nos Secrets do GitHub.

## Uso

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt   # precisa de google-chrome e ffmpeg
.venv/bin/python gerar.py duelo --quando "2027-01-01 18:00"          # prévia em fila/<id>/; apague depois
.venv/bin/python gerar.py duelo --episodio <id> --pr                 # PR de aprovação (exige remote e gh)
.venv/bin/python publicar.py --simular                               # o que sairia agora
```

## Configuração (uma vez, nada feito ainda)

1. Criar o repo **público** no GitHub (conta do Guilherme) e `git remote add origin ...`.
2. Conta do Instagram @youchoose.app como **profissional** (Criador de conteúdo ou Empresa).
3. App na Meta ([developers.facebook.com/apps](https://developers.facebook.com/apps)) com o caso de uso **Gerenciar mensagens e conteúdo no Instagram**, login unificado, permissões `instagram_content_publish` e `instagram_manage_insights`, expiração do token **Nunca**, URL de redirecionamento `https://uchoose.net/`.
4. Gerar o token (a conta entra como testadora do Instagram) e gravar o segredo sem passar pelo histórico do shell:
   ```bash
   read -rs -p "Token: " IG_TOKEN && echo && export IG_TOKEN \
     && .venv/bin/python checar.py \
     && printf %s "$IG_TOKEN" | gh secret set IG_TOKEN -R <dono>/<repo>
   ```
5. Se o `checar.py` mostrar data de expiração, gerar novo token antes dela. `IG_LOGIN` e `IG_USER_ID` são variáveis opcionais do repo.

Os detalhes da Meta mudam: conferir a documentação atual antes de seguir (a skill `formatos-instagram` marca o que está a verificar).

## Métricas

Mesmo esquema do Cartola: `metricas/posts.csv` (uma linha por post e por dia, 30 dias), `metricas/conta.csv` (por dia), `metricas/RELATORIO.md`. Story só tem métrica nas primeiras 24 h; algumas métricas de conta só aparecem com 100 seguidores. Os arquivos nascem na primeira coleta.

## Estrutura

```
gerar.py           gera o post na fila (local) e abre o PR
publicar.py        publica o que está no horário (Actions)
metricas.py        coleta métricas e gera o relatório (Actions)
renovar_token.py   renova o token do login do Instagram legado (Actions)
checar.py          confere token, conta e cota de publicação
ig/                config, renderização, vídeo (ffmpeg), fila, cliente da API
ig/pautas/         uma pauta por arquivo
conteudo/          texto aprovado (YAML) e ESPEC.md com os limites por campo
templates/         HTML/CSS dos slides (tema escuro do app) e as fontes (OFL)
fila/              posts gerados, aprovados e publicados
metricas/          CSVs, relatório e testes.md
contexto/          perfil, tom de voz e identidade visual, lidos pelos agentes
docs/              regras de publicação
.claude/           agentes, skills e a skill publicar-instagram
```
