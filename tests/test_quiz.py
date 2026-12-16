from datetime import datetime

import pytest

from ig import config, fonte, imagens, quiz
from ig.pautas import conteudo, quiz_cena

INICIO = datetime(2027, 1, 6, 19, 0, tzinfo=config.FUSO)


def candidata(n=3, sem_cena=()):
    filmes = [{"id": f"f{i}", "title": f"Filme {i}", "year": 2000 + i, "tmdbId": 100 + i,
               "posterUrl": f"https://image.tmdb.org/t/p/w500/p{i}.jpg",
               "backdropUrl": "" if i in sem_cena else f"https://image.tmdb.org/t/p/w1280/b{i}.jpg"} for i in range(n)]
    return {"diretor": {"name": "Fulana de Tal"}, "lista": {"id": "fulana"}, "filmes": filmes}


@pytest.mark.parametrize("titulo,n", [("Arrival", 7), ("Blade Runner 2049", 11), ("Dune: Part Two", 11), ("Se7en", 4), ("Amélie", 6)])
def test_letras_ignora_espaco_numero_e_pontuacao(titulo, n):
    assert quiz.letras(titulo) == n


def test_dica_so_com_dado_verificavel():
    assert quiz.dica({"title": "Arrival", "year": 2016}) == "Lançado em 2016. O título tem 7 letras."


def test_legenda_nao_entrega_o_titulo_e_tem_fonte():
    f = candidata(1)["filmes"][0]
    texto = quiz.legenda(f, "Fulana de Tal")
    assert f["title"] not in texto
    assert quiz.FONTE in texto and "—" not in texto and "·" not in texto
    assert len(texto) < 2200


def test_montar_agenda_um_a_cada_6_dias_e_pula_filme_sem_cena():
    q = quiz.montar(candidata(4, sem_cena=(1,)), INICIO)
    assert [x["id"] for x in q] == ["fulana-f0", "fulana-f2", "fulana-f3"]
    assert [x["grade"] for x in q][:2] == ["qua 06/01/2027, 19:00", "ter 12/01/2027, 19:00"]
    assert q[0]["filme"]["cena"].startswith("https://image.tmdb.org/")


def test_intervalo_do_quiz_e_o_mesmo_no_modulo_e_no_cli():
    import gerar_quiz  # noqa: F401  (o CLI usa quiz.CADA_DIAS como padrão, sem número próprio)
    assert quiz.CADA_DIAS == 6


def test_mesclar_troca_so_os_quizzes_da_mesma_lista():
    velhos = [{"id": "x", "lista": "outra"}, {"id": "y", "lista": "fulana"}]
    assert quiz.mesclar(velhos, [{"id": "z", "lista": "fulana"}]) == [{"id": "x", "lista": "outra"}, {"id": "z", "lista": "fulana"}]


@pytest.fixture
def baixadas(monkeypatch):
    chamadas = []
    monkeypatch.setattr(imagens, "baixar", lambda url: chamadas.append(url) or f"data:image/jpeg;base64,{len(chamadas)}")
    return chamadas


def com_yaml(monkeypatch, quizzes):
    monkeypatch.setattr(conteudo, "ler", lambda nome: {"quizzes": quizzes})


def um_quiz(**extra):
    q = quiz.montar(candidata(1), INICIO)[0]
    q.update(extra)
    return q


def test_pauta_monta_tres_slides_e_pergunta_nao_tem_o_titulo(monkeypatch, baixadas):
    com_yaml(monkeypatch, [um_quiz()])
    spec = quiz_cena.montar(2026, None, {})
    assert [s[0] for s in spec["slides"]] == ["quiz.html", "quiz_resposta.html", "cta.html"]
    pergunta, resposta = spec["slides"][0][1], spec["slides"][1][1]
    assert "Filme 0" not in " ".join(str(v) for k, v in pergunta.items() if k != "cena")
    assert "Filme 0" not in spec["slides"][0][2]  # alt da pergunta também não entrega
    assert resposta["titulo"] == "Filme 0"
    assert baixadas == ["https://image.tmdb.org/t/p/w1280/b0.jpg", "https://image.tmdb.org/t/p/w500/p0.jpg"]
    assert spec["origem"]["fonte_imagens"] == "TMDB"


def test_legenda_que_entrega_o_titulo_falha_antes_de_baixar(monkeypatch, baixadas):
    q = um_quiz()
    q["legenda"] += "\n\nÉ Filme 0, claro."
    com_yaml(monkeypatch, [q])
    with pytest.raises(fonte.ErroFonte, match="entrega o título"):
        quiz_cena.montar(2026, None, {})
    assert baixadas == []


def test_legenda_sem_fonte_falha(monkeypatch, baixadas):
    com_yaml(monkeypatch, [um_quiz(legenda="Qual é o filme?")])
    with pytest.raises(fonte.ErroFonte, match="Fonte: TMDB"):
        quiz_cena.montar(2026, None, {})


def test_cena_fora_da_tmdb_falha(monkeypatch):
    q = um_quiz()
    q["filme"]["cena"] = "https://exemplo.com/cena.jpg"
    com_yaml(monkeypatch, [q])
    with pytest.raises(fonte.ErroFonte, match="fora da TMDB"):
        quiz_cena.montar(2026, None, {})


def test_episodio_inexistente_e_yaml_vazio(monkeypatch, baixadas):
    com_yaml(monkeypatch, [um_quiz()])
    with pytest.raises(fonte.ErroFonte, match="sem quiz 'nada'"):
        quiz_cena.montar(2026, None, {"episodio": "nada"})
    com_yaml(monkeypatch, [])
    with pytest.raises(fonte.ErroFonte, match="sem a lista 'quizzes'"):
        quiz_cena.montar(2026, None, {})
