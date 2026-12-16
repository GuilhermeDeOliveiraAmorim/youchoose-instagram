"""Duelo: carrossel de dois filmes frente a frente, a pergunta na capa e o convite para votar no fim.

Texto em conteudo/duelo.yaml (lista `duelos`, cada um com `id`). Sem número que não esteja no YAML.
Sem --quando, sai na data do campo `grade` do duelo escolhido (--episodio <id>; sem ele, o primeiro).
Sem cartaz, foto ou trailer de terceiro na arte: só texto e o título dos filmes.
"""
from .. import fonte
from . import conteudo
from .comum import legenda, numerar

SEM_RODADA = True
NOME = "duelo"


def montar(t, n, opcoes):
    y = conteudo.ler(NOME)
    duelos = y.get("duelos") or []
    if not duelos:
        raise fonte.ErroFonte(f"conteudo/{NOME}.yaml sem a lista 'duelos'")
    ep = opcoes.get("episodio")
    escolhido = next((d for d in duelos if d["id"] == ep), None) if ep else duelos[0]
    if escolhido is None:
        raise fonte.ErroFonte(f"conteudo/{NOME}.yaml sem duelo '{ep}': " + ", ".join(d["id"] for d in duelos))
    conteudo.verificar(NOME, escolhido["legenda"], conteudo.publicado(escolhido["slides"]))
    slides = []
    for i, s in enumerate(escolhido["slides"], 1):
        ctx = conteudo.contexto(s["template"], s["campos"], reel=False, onde=f"{NOME} {escolhido['id']}, slide {i}")
        slides.append((s["template"], ctx, s["alt"]))
    return {
        "pauta": NOME, "id": f"{conteudo.ENTRESSAFRA}-{NOME}-{escolhido['id']}", "temporada": conteudo.ENTRESSAFRA,
        "slides": numerar(slides),
        "legenda": conteudo.conferir_legenda(NOME, legenda(escolhido["legenda"])),
        "agendado_para": conteudo.horario(escolhido["grade"], opcoes, NOME), "expira_em": None,
        "origem": {"conteudo": f"conteudo/{NOME}.yaml", "duelo": escolhido["id"]},
    }
