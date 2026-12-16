"""Story de duelo (9:16): os dois cartazes e a pergunta, na data do duelo, 30 minutos depois do post.

Usa os mesmos duelos de conteudo/duelo_filmes.yaml. A API não aceita legenda nem enquete em story:
a atribuição "Fonte: TMDB" vai na própria imagem e a enquete é figurinha posta à mão no app.
"""
from datetime import timedelta

from .. import config, imagens
from . import conteudo
from .comum import numerar
from .duelo_filmes import _escolher

SEM_RODADA = True
NOME = "story_duelo"
FONTE_YAML = "duelo_filmes"
DEPOIS_DO_POST = timedelta(minutes=30)


def montar(t, n, opcoes):
    y = conteudo.ler(FONTE_YAML)
    d = _escolher(y.get("duelos") or [], opcoes.get("episodio"))
    a, b = d["filmes"]
    capa = {"chapeu": d["chapeu"], "titulo_a": a["titulo"], "ano_a": a["ano"],
            "titulo_b": b["titulo"], "ano_b": b["ano"]}
    alt = (f"Story de duelo: {a['titulo']} ({a['ano']}) contra {b['titulo']} ({b['ano']}). "
           f"Vote na enquete e no {config.DOMINIO}.")
    conteudo.verificar(NOME, conteudo.publicado([{"campos": capa, "alt": alt}]))
    ctx = conteudo.contexto("duelo_story.html", capa, reel=False, onde=f"{NOME} {d['id']}")
    ctx["poster_a"] = imagens.baixar(a["poster"])
    ctx["poster_b"] = imagens.baixar(b["poster"])
    quando = conteudo.horario(d["grade"], opcoes, NOME)
    if not opcoes.get("quando"):
        quando += DEPOIS_DO_POST
    return {
        "pauta": NOME, "formato": "story", "id": f"{conteudo.ENTRESSAFRA}-{NOME}-{d['id']}",
        "temporada": conteudo.ENTRESSAFRA, "slides": numerar([("duelo_story.html", ctx, alt)]),
        "legenda": "", "agendado_para": quando, "expira_em": quando + timedelta(hours=24),
        "origem": {"conteudo": f"conteudo/{FONTE_YAML}.yaml", "duelo": d["id"], "fonte_imagens": "TMDB"},
    }
