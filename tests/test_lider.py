from datetime import datetime

import pytest
import requests

from ig import config, fonte, imagens, lider
from ig.pautas import conteudo, lider_lista

QUANDO = datetime(2027, 1, 8, 18, 0, tzinfo=config.FUSO)


def ranking(duelos=(20, 18, 15, 10), pos0=1):
    return [{"movie": {"id": f"f{i}", "title": f"Filme {i}", "posterUrl": f"https://image.tmdb.org/t/p/w500/p{i}.jpg"},
             "ranking": {"listId": "l", "movieId": f"f{i}", "score": 1200 + 10 * (4 - i), "matches": m},
             "position": pos0 + i} for i, m in enumerate(duelos)]


class Resp:
    def __init__(self, dados, erro=False):
        self.dados, self.erro = dados, erro

    def raise_for_status(self):
        if self.erro:
            raise requests.HTTPError("500")

    def json(self):
        return self.dados


def get_falso(listas, rank, chamadas=None):
    def get(url, timeout):
        if chamadas is not None:
            chamadas.append(url)
        return Resp(listas if url.endswith("/api/lists") else rank)
    return get


def test_buscar_reaproveita_a_relacao_de_listas_ja_baixada():
    chamadas = []
    todas = [{"id": "nolan", "name": "Nolan Movies"}]
    nome, _ = lider.buscar("nolan", get_falso([], ranking(), chamadas), todas=todas)
    assert nome == "Nolan Movies" and chamadas == ["https://uchoose.net/api/lists/nolan/ranking"]


def test_listas_com_erro_http_vira_erro_da_fonte():
    def get(url, timeout):
        return Resp([], erro=True)
    with pytest.raises(fonte.ErroFonte, match="/api/lists em uchoose.net: HTTPError"):
        lider.listas(get)


def test_buscar_so_le_do_site_do_projeto():
    chamadas = []
    nome, r = lider.buscar("nolan", get_falso([{"id": "nolan", "name": "Nolan Movies"}], ranking(), chamadas))
    assert nome == "Nolan Movies" and len(r) == 4
    assert chamadas == ["https://uchoose.net/api/lists", "https://uchoose.net/api/lists/nolan/ranking"]


@pytest.mark.parametrize("lista_id", ["", None, "../x", "a/b", "a b", "a?x=1"])
def test_buscar_recusa_id_suspeito(lista_id):
    with pytest.raises(fonte.ErroFonte, match="inválido"):
        lider.buscar(lista_id, get_falso([], []))


def test_buscar_lista_inexistente_e_falha_de_rede():
    with pytest.raises(fonte.ErroFonte, match="não existe"):
        lider.buscar("x", get_falso([{"id": "outra", "name": "Outra"}], []))

    def cai(url, timeout):
        raise requests.ConnectionError("sem rede")
    with pytest.raises(fonte.ErroFonte, match="ConnectionError"):
        lider.buscar("x", cai)


def test_total_conta_cada_duelo_uma_vez():
    assert lider.total_duelos(ranking((10, 10, 10, 10))) == 20


def test_montar_pega_o_podio_pela_posicao_real():
    item = lider.montar("l", "Lista L", list(reversed(ranking((20, 18, 15, 10)))), QUANDO)
    assert [x["titulo"] for x in item["top"]] == ["Filme 0", "Filme 1", "Filme 2"]
    assert [x["duelos"] for x in item["top"]] == [20, 18, 15]
    assert item["total_duelos"] == 31 and item["grade"] == "sex 08/01/2027, 18:00"
    assert "1º Filme 0" in item["legenda"] and lider.FONTE in item["legenda"]
    assert "—" not in item["legenda"] and "·" not in item["legenda"]


def test_poucos_votos_no_total_nao_gera_post():
    with pytest.raises(fonte.ErroFonte, match="mínimo para o post"):
        lider.montar("l", "L", ranking((8, 8, 6, 4)), QUANDO)


def test_podio_com_filme_pouco_jogado_nao_gera_post():
    with pytest.raises(fonte.ErroFonte, match="menos de"):
        lider.montar("l", "L", ranking((40, 40, 4, 4)), QUANDO)


def test_ranking_vazio_ou_curto_nao_gera_post():
    with pytest.raises(fonte.ErroFonte):
        lider.montar("l", "L", [], QUANDO)
    with pytest.raises(fonte.ErroFonte):
        lider.montar("l", "L", ranking((40, 40)), QUANDO)


@pytest.fixture
def baixadas(monkeypatch):
    chamadas = []
    monkeypatch.setattr(imagens, "baixar", lambda url: chamadas.append(url) or "data:image/jpeg;base64,x")
    return chamadas


def com_retratos(monkeypatch, retratos):
    monkeypatch.setattr(conteudo, "ler", lambda nome: {"retratos": retratos})


def retrato():
    return lider.montar("l", "Lista L", ranking(), QUANDO, coletado_em=datetime(2026, 12, 16, tzinfo=config.FUSO))


def test_pauta_monta_dois_slides_com_os_numeros_do_retrato(monkeypatch, baixadas):
    com_retratos(monkeypatch, [retrato()])
    spec = lider_lista.montar(2026, None, {})
    assert [s[0] for s in spec["slides"]] == ["lider.html", "cta.html"]
    itens = spec["slides"][0][1]["itens"]
    assert [(x["posicao"], x["titulo"], x["duelos"]) for x in itens] == [(1, "Filme 0", 20), (2, "Filme 1", 18), (3, "Filme 2", 15)]
    assert len(baixadas) == 3
    assert spec["origem"]["coletado_em"].startswith("2026-12-16")


def test_pauta_usa_o_retrato_mais_recente_e_aceita_episodio(monkeypatch, baixadas):
    velho = {**retrato(), "id": "velho"}
    novo = {**retrato(), "id": "novo"}
    com_retratos(monkeypatch, [velho, novo])
    assert lider_lista.montar(2026, None, {})["id"].endswith("novo")
    assert lider_lista.montar(2026, None, {"episodio": "velho"})["id"].endswith("velho")
    with pytest.raises(fonte.ErroFonte, match="sem retrato"):
        lider_lista.montar(2026, None, {"episodio": "nada"})


def test_pauta_exige_fonte_tmdb(monkeypatch, baixadas):
    com_retratos(monkeypatch, [{**retrato(), "legenda": "Quem lidera?"}])
    with pytest.raises(fonte.ErroFonte, match="Fonte: TMDB"):
        lider_lista.montar(2026, None, {})
    assert baixadas == []
