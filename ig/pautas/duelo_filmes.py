"""Duelo de filmes: dois cartazes frente a frente (ciano contra rosa) e o convite para votar.

Os duelos vêm de conteudo/duelo_filmes.yaml, gerado por gerar_duelos.py a partir de uma lista do app.
Imagem só da TMDB (ig/imagens.py) e "Fonte: TMDB" obrigatório na legenda (docs/regras-publicacao.md).
Sem --quando, sai na data do campo `grade` do duelo escolhido (--episodio <id>; sem ele, o primeiro).
"""
from .. import config, fonte, imagens
from . import conteudo
from .comum import legenda, numerar
from ..duelos import FONTE

SEM_RODADA = True
NOME = "duelo_filmes"


def _escolher(duelos, ep):
    if not duelos:
        raise fonte.ErroFonte(f"conteudo/{NOME}.yaml sem a lista 'duelos'")
    if not ep:
        return duelos[0]
    for d in duelos:
        if d["id"] == ep:
            return d
    raise fonte.ErroFonte(f"conteudo/{NOME}.yaml sem duelo '{ep}'; há {len(duelos)}, o primeiro é '{duelos[0]['id']}'")


def montar(t, n, opcoes):
    y = conteudo.ler(NOME)
    d = _escolher(y.get("duelos") or [], opcoes.get("episodio"))
    a, b = d["filmes"]
    texto = legenda(d["legenda"])
    if FONTE not in texto:
        raise fonte.ErroFonte(f"{NOME} {d['id']}: a legenda precisa de \"{FONTE}\" (regra de atribuição da TMDB)")
    onde = f"{NOME} {d['id']}"
    capa = {"chapeu": d["chapeu"], "titulo_a": a["titulo"], "ano_a": a["ano"],
            "titulo_b": b["titulo"], "ano_b": b["ano"]}
    cta = {"chapeu": "Sua vez", "titulo": "Escolha e veja o ranking",
           "texto": f"Compare dois filmes por vez no {config.DOMINIO} e veja o ranking geral."}
    alt_capa = f"Duelo de filmes: {a['titulo']} ({a['ano']}) contra {b['titulo']} ({b['ano']}), lado a lado."
    alt_cta = f"Chamada para votar no {config.DOMINIO}."
    conteudo.verificar(NOME, texto, conteudo.publicado([{"campos": capa, "alt": alt_capa}, {"campos": cta, "alt": alt_cta}]))
    # Os limites de texto são conferidos antes de baixar qualquer imagem.
    ctx_capa = conteudo.contexto("duelo.html", capa, reel=False, onde=f"{onde}, slide 1")
    ctx_cta = conteudo.contexto("cta.html", cta, reel=False, onde=f"{onde}, slide 2")
    ctx_capa["poster_a"] = imagens.baixar(a["poster"])
    ctx_capa["poster_b"] = imagens.baixar(b["poster"])
    return {
        "pauta": NOME, "id": f"{conteudo.ENTRESSAFRA}-{NOME}-{d['id']}", "temporada": conteudo.ENTRESSAFRA,
        "slides": numerar([("duelo.html", ctx_capa, alt_capa), ("cta.html", ctx_cta, alt_cta)]),
        "legenda": conteudo.conferir_legenda(NOME, texto),
        "agendado_para": conteudo.horario(d["grade"], opcoes, NOME), "expira_em": None,
        "origem": {"conteudo": f"conteudo/{NOME}.yaml", "duelo": d["id"], "fonte_imagens": "TMDB"},
    }
