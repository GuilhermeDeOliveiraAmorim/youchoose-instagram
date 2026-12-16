from datetime import datetime

import pytest

from ig import config, duelos


def candidata(n=8):
    filmes = [{"id": f"f{i}", "title": f"Filme {i}", "year": 2000 + i, "tmdbId": 100 + i,
               "posterUrl": f"https://image.tmdb.org/t/p/w500/p{i}.jpg"} for i in range(n)]
    return {"diretor": {"name": "Fulana de Tal"}, "lista": {"id": "fulana"}, "filmes": filmes}


@pytest.mark.parametrize("n", [2, 3, 7, 8, 9])
def test_round_robin_cada_par_uma_vez(n):
    ids = [f"f{i}" for i in range(n)]
    todos = duelos.pares(ids)
    assert len(todos) == n * (n - 1) // 2
    assert {frozenset(p) for p in todos} == {frozenset((a, b)) for i, a in enumerate(ids) for b in ids[i + 1:]}


@pytest.mark.parametrize("n", [4, 7, 8])
def test_ninguem_joga_duas_vezes_na_mesma_rodada(n):
    for rodada in duelos.rodadas([f"f{i}" for i in range(n)]):
        jogam = [x for par in rodada for x in par]
        assert len(jogam) == len(set(jogam))


def test_lados_equilibrados_em_oito_filmes():
    ids = [f"f{i}" for i in range(8)]
    lado_a = {i: 0 for i in ids}
    for a, _ in duelos.pares(ids):
        lado_a[a] += 1
    # 7 duelos por filme: 3 ou 4 no lado A
    assert all(3 <= v <= 4 for v in lado_a.values()), lado_a


def test_ids_repetidos_falham():
    with pytest.raises(ValueError, match="repetidos"):
        duelos.rodadas(["a", "a", "b"])


def test_grade_no_formato_que_o_pipeline_le():
    quando = datetime(2027, 1, 5, 18, 0, tzinfo=config.FUSO)
    assert duelos.grade(quando) == "ter 05/01/2027, 18:00"


def test_legenda_tem_fonte_tmdb_sem_travessao_e_dentro_do_limite():
    d = duelos.montar(candidata(), datetime(2027, 1, 5, 18, 0, tzinfo=config.FUSO))
    assert len(d) == 28
    for duelo in d:
        assert duelos.FONTE in duelo["legenda"]
        assert "—" not in duelo["legenda"]
        assert len(duelo["legenda"]) < 2200


def test_montar_agenda_um_duelo_a_cada_n_dias():
    d = duelos.montar(candidata(), datetime(2027, 1, 5, 18, 0, tzinfo=config.FUSO), cada_dias=3)
    assert [x["grade"] for x in d[:3]] == ["ter 05/01/2027, 18:00", "sex 08/01/2027, 18:00", "seg 11/01/2027, 18:00"]


def test_montar_copia_os_dados_da_candidata():
    d = duelos.montar(candidata(), datetime(2027, 1, 5, 18, 0, tzinfo=config.FUSO))[0]
    assert d["chapeu"] == "Fulana de Tal" and d["lista"] == "fulana"
    a, b = d["filmes"]
    assert a == {"id": a["id"], "titulo": f"Filme {a['id'][1:]}", "ano": 2000 + int(a["id"][1:]),
                 "tmdb_id": 100 + int(a["id"][1:]), "poster": f"https://image.tmdb.org/t/p/w500/p{a['id'][1:]}.jpg"}
    assert d["id"] == f"fulana-{a['id']}-vs-{b['id']}"


def test_mesclar_troca_so_os_duelos_da_mesma_lista():
    velhos = [{"id": "x1", "lista": "outra"}, {"id": "y1", "lista": "fulana"}]
    novos = [{"id": "y2", "lista": "fulana"}]
    assert duelos.mesclar(velhos, novos) == [{"id": "x1", "lista": "outra"}, {"id": "y2", "lista": "fulana"}]
