"""Quem lidera: o pódio do ranking de uma lista, com o dado coletado por gerar_lider.py.

O texto e os números vêm de conteudo/lider_lista.yaml (retrato do dia da coleta). Cartaz só da TMDB,
"Fonte: TMDB" na legenda. A coleta recusa lista com poucos votos, então não há ranking inventado.
"""
from .. import config, fonte, imagens
from ..duelos import FONTE
from . import conteudo
from .comum import legenda, numerar

SEM_RODADA = True
NOME = "lider_lista"


def _escolher(retratos, ep):
    if not retratos:
        raise fonte.ErroFonte(f"conteudo/{NOME}.yaml sem a lista 'retratos'")
    if not ep:
        return retratos[-1]  # o mais recente
    for r in retratos:
        if r["id"] == ep:
            return r
    raise fonte.ErroFonte(f"conteudo/{NOME}.yaml sem retrato '{ep}'; o mais recente é '{retratos[-1]['id']}'")


def montar(t, n, opcoes):
    y = conteudo.ler(NOME)
    r = _escolher(y.get("retratos") or [], opcoes.get("episodio"))
    texto = legenda(r["legenda"])
    if FONTE not in texto:
        raise fonte.ErroFonte(f"{NOME} {r['id']}: a legenda precisa de \"{FONTE}\" (regra de atribuição da TMDB)")
    onde = f"{NOME} {r['id']}"
    itens = [{"posicao": x["posicao"], "titulo": x["titulo"], "duelos": x["duelos"]} for x in r["top"]]
    pod = {"chapeu": "Quem lidera agora", "nome": r["nome"], "itens": itens}
    cta = {"chapeu": "Sua vez", "titulo": "Seu voto muda o ranking",
           "texto": f"Compare dois filmes por vez no {config.DOMINIO} e veja o ranking geral."}
    alt_p = f"Pódio do ranking de {r['nome']}: " + ", ".join(f"{x['posicao']}º {x['titulo']}" for x in itens) + "."
    alt_c = f"Chamada para votar no {config.DOMINIO}."
    conteudo.verificar(NOME, texto, conteudo.publicado([{"campos": pod, "alt": alt_p}, {"campos": cta, "alt": alt_c}]))
    c1 = conteudo.contexto("lider.html", pod, reel=False, onde=f"{onde}, slide 1")
    c2 = conteudo.contexto("cta.html", cta, reel=False, onde=f"{onde}, slide 2")
    for item, x in zip(c1["itens"], r["top"]):
        item["poster"] = imagens.baixar(x["poster"])
    return {
        "pauta": NOME, "id": f"{conteudo.ENTRESSAFRA}-{NOME}-{r['id']}", "temporada": conteudo.ENTRESSAFRA,
        "slides": numerar([("lider.html", c1, alt_p), ("cta.html", c2, alt_c)]),
        "legenda": conteudo.conferir_legenda(NOME, texto),
        "agendado_para": conteudo.horario(r["grade"], opcoes, NOME), "expira_em": None,
        "origem": {"conteudo": f"conteudo/{NOME}.yaml", "retrato": r["id"], "coletado_em": r["coletado_em"],
                   "fonte_imagens": "TMDB"},
    }
