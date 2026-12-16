from datetime import datetime

import pytest
from PIL import Image

from ig import config, filtros

AGORA = datetime(2026, 12, 16, 12, 0, tzinfo=config.FUSO)


def post(pid="p1", quando="2027-01-05T18:00:00-03:00", formato="carrossel", imagens=("01.jpg",), **extra):
    p = {"id": pid, "formato": formato, "imagens": list(imagens), "alt_text": ["alt"] * len(imagens),
         "agendado_para": quando, "legenda": "Texto.\n\nFonte: TMDB (imagens e dados dos filmes)\n\n#YouChoose",
         "origem": {"fonte_imagens": "TMDB"}}
    p.update(extra)
    return p


@pytest.fixture
def pasta(tmp_path):
    Image.new("RGB", (config.LARGURA, config.ALTURA)).save(tmp_path / "01.jpg")
    Image.new("RGB", (config.LARGURA, config.ALTURA_VERTICAL)).save(tmp_path / "vertical.jpg")
    return tmp_path


def problemas(p, pasta, outros=()):
    return filtros.conferir(p, pasta, outros, AGORA)


def test_post_correto_passa(pasta):
    assert problemas(post(), pasta) == []


@pytest.mark.parametrize("simbolo,nome", [("—", "travessão"), ("·", "ponto central"), ("•", "bolinha")])
def test_simbolos_proibidos_na_legenda_e_no_alt(pasta, simbolo, nome):
    assert any(nome in x for x in problemas(post(legenda=f"A {simbolo} B\n\nFonte: TMDB"), pasta))
    p = post()
    p["alt_text"] = [f"A {simbolo} B"]
    assert any(nome in x for x in problemas(p, pasta))


def test_a_verificar_legenda_longa_e_hashtags_demais(pasta):
    assert any("A VERIFICAR" in x for x in problemas(post(legenda="A VERIFICAR Fonte: TMDB"), pasta))
    assert any("caracteres" in x for x in problemas(post(legenda="x" * 2201 + "Fonte: TMDB"), pasta))
    tags = " ".join(f"#t{i}" for i in range(31)) + " Fonte: TMDB"
    assert any("hashtags" in x for x in problemas(post(legenda=tags), pasta))


def test_fronteira_da_legenda_2200_caracteres_e_30_hashtags_passam(pasta):
    fonte = "Fonte: TMDB"
    exata = "x" * (2200 - len(fonte)) + fonte
    assert len(exata) == 2200 and problemas(post(legenda=exata), pasta) == []
    assert any("caracteres" in x for x in problemas(post(legenda="y" + exata), pasta))
    trinta = " ".join(f"#t{i}" for i in range(30)) + " " + fonte
    assert problemas(post(legenda=trinta), pasta) == []
    assert any("hashtags" in x for x in problemas(post(legenda=trinta + " #t30"), pasta))


def test_imagem_da_tmdb_sem_fonte_na_legenda(pasta):
    assert any("TMDB" in x for x in problemas(post(legenda="Sem atribuição"), pasta))
    sem_tmdb = post(legenda="Sem atribuição", origem={"fonte_imagens": None})
    assert problemas(sem_tmdb, pasta) == []


def test_story_sem_legenda_passa_e_com_legenda_falha(pasta):
    story = post(formato="story", imagens=("vertical.jpg",), legenda="")
    assert problemas(story, pasta) == []
    assert any("story" in x for x in problemas({**story, "legenda": "oi"}, pasta))


def test_imagem_ausente_ou_do_tamanho_errado(pasta):
    assert any("não existe" in x for x in problemas(post(imagens=("nao.jpg",)), pasta))
    assert any("esperado" in x for x in problemas(post(formato="story", imagens=("01.jpg",), legenda=""), pasta))
    assert any("sem imagens" in x for x in problemas(post(imagens=()), pasta))


def test_alt_text_precisa_bater_com_as_imagens(pasta):
    assert any("alternativo" in x for x in problemas(post(alt_text=[]), pasta))


def test_horario_no_passado(pasta):
    assert any("já passou" in x for x in problemas(post(quando="2026-12-01T18:00:00-03:00"), pasta))


def test_mesmo_minuto_e_um_post_de_feed_por_dia(pasta):
    outro = post("p2")
    assert any("mesmo horário" in x for x in problemas(post(), pasta, [outro]))
    mesmo_dia = post("p2", quando="2027-01-05T20:00:00-03:00")
    assert any("post de feed no dia 05/01" in x for x in problemas(post(), pasta, [mesmo_dia]))


def test_story_no_mesmo_dia_do_post_de_feed_e_permitido(pasta):
    story = post("s", quando="2027-01-05T18:30:00-03:00", formato="story", imagens=("vertical.jpg",), legenda="")
    assert problemas(post(), pasta, [story]) == []
    assert problemas(story, pasta, [post()]) == []


def test_publicado_nao_conta_para_o_limite_diario(pasta):
    publicado = {**post("p2", quando="2027-01-05T20:00:00-03:00"), "_publicado": {"id": 1}}
    assert problemas(post(), pasta, [publicado]) == []


def test_conferir_fila_ignora_publicados_e_agrupa_por_post(pasta):
    ok = {**post("ok", quando="2027-01-06T18:00:00-03:00"), "_pasta": pasta, "_publicado": None}
    ruim = {**post("ruim", quando="2027-01-07T18:00:00-03:00", legenda="A — B"), "_pasta": pasta, "_publicado": None}
    antigo = {**post("antigo", quando="2020-01-01T18:00:00-03:00"), "_pasta": pasta, "_publicado": {"id": 1}}
    saida = filtros.conferir_fila([ok, ruim, antigo], AGORA)
    assert list(saida) == ["ruim"]


def test_fila_pendentes_filtra_publicado_futuro_e_expirado(tmp_path, monkeypatch):
    import json
    from ig import fila
    monkeypatch.setattr(config, "FILA", tmp_path)

    def grava(nome, quando, expira=None, publicado=False):
        pasta = tmp_path / nome
        pasta.mkdir()
        (pasta / "post.json").write_text(json.dumps({"id": nome, "agendado_para": quando, "expira_em": expira}))
        if publicado:
            (pasta / "publicado.json").write_text(json.dumps({"media_id": "123"}))
    grava("futuro", "2027-02-01T18:00:00-03:00")
    grava("expirado", "2026-12-10T18:00:00-03:00", expira="2026-12-16T12:00:00-03:00")
    grava("publicado", "2026-12-10T18:00:00-03:00", publicado=True)
    grava("b-valido", "2026-12-12T18:00:00-03:00")
    grava("a-valido", "2026-12-11T18:00:00-03:00")
    assert [p["id"] for p in fila.pendentes(AGORA)] == ["a-valido", "b-valido"]
