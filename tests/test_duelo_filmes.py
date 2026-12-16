import pytest

from ig import fonte, imagens
from ig.pautas import conteudo, duelo_filmes


def duelo(**extra):
    d = {
        "id": "l-a-vs-b", "lista": "l", "grade": "ter 05/01/2027, 18:00", "chapeu": "Fulana de Tal",
        "filmes": [
            {"id": "a", "titulo": "Filme A", "ano": 2001, "tmdb_id": 1, "poster": "https://image.tmdb.org/t/p/w500/a.jpg"},
            {"id": "b", "titulo": "Filme B", "ano": 2002, "tmdb_id": 2, "poster": "https://image.tmdb.org/t/p/w500/b.jpg"},
        ],
        "legenda": "Filme A ou Filme B?\n\nVote no uchoose.net.\n\nFonte: TMDB (imagens e dados dos filmes)\n\n#YouChoose",
    }
    d.update(extra)
    return d


@pytest.fixture
def baixadas(monkeypatch):
    chamadas = []
    monkeypatch.setattr(imagens, "baixar", lambda url: chamadas.append(url) or f"data:image/jpeg;base64,{len(chamadas)}")
    return chamadas


def com_yaml(monkeypatch, duelos):
    monkeypatch.setattr(conteudo, "ler", lambda nome: {"duelos": duelos})


def test_monta_dois_slides_com_os_dados_do_yaml(monkeypatch, baixadas):
    com_yaml(monkeypatch, [duelo()])
    spec = duelo_filmes.montar(2026, None, {})
    (tpl1, c1, alt1), (tpl2, c2, _) = spec["slides"]
    assert (tpl1, tpl2) == ("duelo.html", "cta.html")
    assert (c1["titulo_a"], c1["ano_a"], c1["titulo_b"], c1["ano_b"]) == ("Filme A", 2001, "Filme B", 2002)
    assert c1["chapeu"] == "Fulana de Tal"
    assert c1["poster_a"].startswith("data:image/jpeg") and c1["poster_b"] != c1["poster_a"]
    assert alt1 == "Duelo de filmes: Filme A (2001) contra Filme B (2002), lado a lado."
    assert baixadas == ["https://image.tmdb.org/t/p/w500/a.jpg", "https://image.tmdb.org/t/p/w500/b.jpg"]
    assert spec["id"] == "2026-duelo_filmes-l-a-vs-b"
    assert spec["origem"]["fonte_imagens"] == "TMDB"
    assert c1["pagina"] == 1 and c2["paginas"] == 2


def test_sem_episodio_usa_o_primeiro_e_com_episodio_o_pedido(monkeypatch, baixadas):
    com_yaml(monkeypatch, [duelo(), duelo(id="outro")])
    assert duelo_filmes.montar(2026, None, {})["id"].endswith("l-a-vs-b")
    assert duelo_filmes.montar(2026, None, {"episodio": "outro"})["id"].endswith("outro")


def test_episodio_inexistente_lista_o_que_ha(monkeypatch, baixadas):
    com_yaml(monkeypatch, [duelo()])
    with pytest.raises(fonte.ErroFonte, match="sem duelo 'nao-existe'"):
        duelo_filmes.montar(2026, None, {"episodio": "nao-existe"})


def test_yaml_sem_duelos_falha(monkeypatch, baixadas):
    com_yaml(monkeypatch, [])
    with pytest.raises(fonte.ErroFonte, match="sem a lista 'duelos'"):
        duelo_filmes.montar(2026, None, {})


def test_legenda_sem_fonte_tmdb_falha_antes_de_baixar(monkeypatch, baixadas):
    com_yaml(monkeypatch, [duelo(legenda="Filme A ou Filme B?")])
    with pytest.raises(fonte.ErroFonte, match="Fonte: TMDB"):
        duelo_filmes.montar(2026, None, {})
    assert baixadas == []


def test_legenda_com_travessao_falha(monkeypatch, baixadas):
    com_yaml(monkeypatch, [duelo(legenda="A — B\n\nFonte: TMDB")])
    with pytest.raises(ValueError, match="travessão"):
        duelo_filmes.montar(2026, None, {})


def test_titulo_acima_do_limite_falha_antes_de_baixar(monkeypatch, baixadas):
    d = duelo()
    d["filmes"][0]["titulo"] = "X" * 51
    com_yaml(monkeypatch, [d])
    with pytest.raises(fonte.ErroFonte, match="titulo_a"):
        duelo_filmes.montar(2026, None, {})
    assert baixadas == []


def test_campo_a_verificar_derruba_a_geracao(monkeypatch, baixadas):
    d = duelo()
    d["filmes"][1]["titulo"] = "A VERIFICAR"
    com_yaml(monkeypatch, [d])
    with pytest.raises(fonte.ErroFonte, match="A VERIFICAR"):
        duelo_filmes.montar(2026, None, {})


def test_poster_fora_da_tmdb_falha(monkeypatch):
    d = duelo()
    d["filmes"][0]["poster"] = "https://exemplo.com/a.jpg"
    com_yaml(monkeypatch, [d])
    with pytest.raises(fonte.ErroFonte, match="fora da TMDB"):
        duelo_filmes.montar(2026, None, {})


@pytest.mark.parametrize("simbolo", ["·", "•"])
def test_legenda_com_ponto_central_ou_bolinha_falha(monkeypatch, baixadas, simbolo):
    com_yaml(monkeypatch, [duelo(legenda=f"Filme A {simbolo} Filme B\n\nFonte: TMDB")])
    with pytest.raises(ValueError, match="ponto central|bolinha"):
        duelo_filmes.montar(2026, None, {})


def test_titulo_de_slide_com_ponto_central_falha(monkeypatch, baixadas):
    d = duelo()
    d["filmes"][0]["titulo"] = "Filme · A"
    com_yaml(monkeypatch, [d])
    with pytest.raises(fonte.ErroFonte, match="ponto central"):
        duelo_filmes.montar(2026, None, {})
