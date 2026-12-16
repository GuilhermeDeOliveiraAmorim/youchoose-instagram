"""Quiz "Qual é o filme?": a cena, a resposta e o convite para votar.

Os quizzes vêm de conteudo/quiz_cena.yaml (gerar_quiz.py). Cena e cartaz só da TMDB (ig/imagens.py) e
"Fonte: TMDB" obrigatório na legenda. A pergunta nunca mostra o título; a resposta vem no slide 2.
"""
from .. import config, fonte, imagens
from ..duelos import FONTE
from . import conteudo
from .comum import legenda, numerar

SEM_RODADA = True
NOME = "quiz_cena"


def _escolher(quizzes, ep):
    if not quizzes:
        raise fonte.ErroFonte(f"conteudo/{NOME}.yaml sem a lista 'quizzes'")
    if not ep:
        return quizzes[0]
    for q in quizzes:
        if q["id"] == ep:
            return q
    raise fonte.ErroFonte(f"conteudo/{NOME}.yaml sem quiz '{ep}'; há {len(quizzes)}, o primeiro é '{quizzes[0]['id']}'")


def montar(t, n, opcoes):
    y = conteudo.ler(NOME)
    q = _escolher(y.get("quizzes") or [], opcoes.get("episodio"))
    f = q["filme"]
    texto = legenda(q["legenda"])
    if FONTE not in texto:
        raise fonte.ErroFonte(f"{NOME} {q['id']}: a legenda precisa de \"{FONTE}\" (regra de atribuição da TMDB)")
    if f["titulo"].lower() in texto.lower():
        raise fonte.ErroFonte(f"{NOME} {q['id']}: a legenda entrega o título do filme")
    onde = f"{NOME} {q['id']}"
    pergunta = {"chapeu": "Qual é o filme?", "dica": q["dica"]}
    resposta = {"chapeu": "É esse aqui", "titulo": f["titulo"], "detalhe": f"{f['ano']}, de {q['chapeu']}"}
    cta = {"chapeu": "Sua vez", "titulo": "Agora vote nos duelos",
           "texto": f"Compare dois filmes por vez no {config.DOMINIO} e veja o ranking geral."}
    alt_p = f"Cena de um filme de {q['chapeu']} para adivinhar. {q['dica']}"
    alt_r = f"Resposta: {f['titulo']} ({f['ano']}), cartaz do filme."
    alt_c = f"Chamada para votar no {config.DOMINIO}."
    conteudo.verificar(NOME, texto, conteudo.publicado([
        {"campos": pergunta, "alt": alt_p}, {"campos": resposta, "alt": alt_r}, {"campos": cta, "alt": alt_c}]))
    # Limites de texto antes de baixar qualquer imagem.
    c1 = conteudo.contexto("quiz.html", pergunta, reel=False, onde=f"{onde}, slide 1")
    c2 = conteudo.contexto("quiz_resposta.html", resposta, reel=False, onde=f"{onde}, slide 2")
    c3 = conteudo.contexto("cta.html", cta, reel=False, onde=f"{onde}, slide 3")
    c1["cena"] = imagens.baixar(f["cena"])
    c2["poster"] = imagens.baixar(f["poster"])
    return {
        "pauta": NOME, "id": f"{conteudo.ENTRESSAFRA}-{NOME}-{q['id']}", "temporada": conteudo.ENTRESSAFRA,
        "slides": numerar([("quiz.html", c1, alt_p), ("quiz_resposta.html", c2, alt_r), ("cta.html", c3, alt_c)]),
        "legenda": conteudo.conferir_legenda(NOME, texto),
        "agendado_para": conteudo.horario(q["grade"], opcoes, NOME), "expira_em": None,
        "origem": {"conteudo": f"conteudo/{NOME}.yaml", "quiz": q["id"], "fonte_imagens": "TMDB"},
    }
