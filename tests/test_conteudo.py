from datetime import datetime

import pytest

from ig import config, fonte
from ig.pautas import conteudo


def test_limite_exato_passa_e_um_a_mais_falha_no_feed_e_no_reel():
    c = lambda n: {"chapeu": "x", "titulo_a": "a" * n, "titulo_b": "b", "ano_a": 1, "ano_b": 2}
    conteudo.conferir_limites("t", "duelo.html", c(50), False)
    conteudo.conferir_limites("t", "duelo.html", c(50), True)
    for reel in (False, True):
        with pytest.raises(fonte.ErroFonte, match="titulo_a com 51"):
            conteudo.conferir_limites("t", "duelo.html", c(51), reel)


def test_chapeu_acima_de_30_falha():
    with pytest.raises(fonte.ErroFonte, match="chapeu"):
        conteudo.conferir_limites("t", "quiz.html", {"chapeu": "x" * 31, "dica": "ok"}, False)


@pytest.mark.parametrize("tpl,campo,teto,extra", [
    ("quiz.html", "dica", 90, {"chapeu": "x"}),
    ("quiz_resposta.html", "titulo", 40, {"chapeu": "x", "detalhe": "d"}),
    ("quiz_resposta.html", "detalhe", 60, {"chapeu": "x", "titulo": "t"}),
    ("lider.html", "nome", 40, {"chapeu": "x", "itens": []}),
])
def test_limites_dos_templates_novos(tpl, campo, teto, extra):
    conteudo.conferir_limites("t", tpl, {**extra, campo: "a" * teto}, False)
    with pytest.raises(fonte.ErroFonte, match=campo):
        conteudo.conferir_limites("t", tpl, {**extra, campo: "a" * (teto + 1)}, False)


def test_lider_limita_o_titulo_de_cada_item():
    itens = lambda n: [{"posicao": 1, "titulo": "a" * n, "duelos": 9}]
    conteudo.conferir_limites("t", "lider.html", {"chapeu": "x", "nome": "n", "itens": itens(34)}, False)
    with pytest.raises(fonte.ErroFonte, match="item 1 titulo"):
        conteudo.conferir_limites("t", "lider.html", {"chapeu": "x", "nome": "n", "itens": itens(35)}, False)


def test_texto_com_lista_no_feed_aceita_4_itens_sem_nota_e_recusa_5_ou_4_com_nota():
    base = {"chapeu": "x", "titulo": "t", "texto": "t"}
    conteudo.conferir_limites("t", "texto.html", {**base, "itens": ["i"] * 4}, False)
    with pytest.raises(fonte.ErroFonte, match="itens"):
        conteudo.conferir_limites("t", "texto.html", {**base, "itens": ["i"] * 5}, False)
    with pytest.raises(fonte.ErroFonte, match="itens e nota"):
        conteudo.conferir_limites("t", "texto.html", {**base, "itens": ["i"] * 4, "nota": "n"}, False)


def test_conferir_legenda_fronteiras():
    assert conteudo.conferir_legenda("p", "x" * conteudo.LEGENDA)
    with pytest.raises(fonte.ErroFonte, match="2201"):
        conteudo.conferir_legenda("p", "x" * (conteudo.LEGENDA + 1))
    conteudo.conferir_legenda("p", " ".join(f"#t{i}" for i in range(conteudo.HASHTAGS)))
    with pytest.raises(fonte.ErroFonte, match="31 hashtags"):
        conteudo.conferir_legenda("p", " ".join(f"#t{i}" for i in range(conteudo.HASHTAGS + 1)))
    conteudo.conferir_legenda("p", "a#b a#c")  # # colado em palavra não é hashtag


@pytest.mark.parametrize("texto", [None, ""])
def test_conferir_simbolos_aceita_texto_vazio(texto):
    conteudo.conferir_simbolos("onde", texto)


def test_parse_grade():
    assert conteudo.parse_grade("ter 05/01/2027, 18:00") == datetime(2027, 1, 5, 18, 0, tzinfo=config.FUSO)
    assert conteudo.parse_grade("05/01/2027 18:00") == datetime(2027, 1, 5, 18, 0, tzinfo=config.FUSO)
    assert conteudo.parse_grade(None) is None
    assert conteudo.parse_grade("ter 31/02/2027, 18:00") is None  # data que não existe
    assert conteudo.parse_grade("ter 05/01/2027, 25:00") is None
    assert conteudo.parse_grade("em breve") is None


def test_horario_usa_quando_a_grade_ou_falha():
    quando = datetime(2030, 1, 1, tzinfo=config.FUSO)
    assert conteudo.horario("lixo", {"quando": quando}, "p") == quando
    assert conteudo.horario("ter 05/01/2027, 18:00", {}, "p") == datetime(2027, 1, 5, 18, 0, tzinfo=config.FUSO)
    with pytest.raises(fonte.ErroFonte, match="já passou"):
        conteudo.horario("qui 01/01/2026, 18:00", {}, "p")
    with pytest.raises(fonte.ErroFonte, match="não tem data"):
        conteudo.horario("sem data", {}, "p")
