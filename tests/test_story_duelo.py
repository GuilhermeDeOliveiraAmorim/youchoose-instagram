from datetime import datetime

import pytest

from ig import config, fonte, imagens
from ig.pautas import conteudo, story_duelo


def duelo(**extra):
    d = {
        "id": "l-a-vs-b", "lista": "l", "grade": "ter 05/01/2027, 18:00", "chapeu": "Fulana de Tal",
        "filmes": [
            {"id": "a", "titulo": "Filme A", "ano": 2001, "tmdb_id": 1, "poster": "https://image.tmdb.org/t/p/w500/a.jpg"},
            {"id": "b", "titulo": "Filme B", "ano": 2002, "tmdb_id": 2, "poster": "https://image.tmdb.org/t/p/w500/b.jpg"},
        ],
        "legenda": "Filme A ou Filme B?\n\nFonte: TMDB",
    }
    d.update(extra)
    return d


@pytest.fixture
def baixadas(monkeypatch):
    chamadas = []
    monkeypatch.setattr(imagens, "baixar", lambda url: chamadas.append(url) or "data:image/jpeg;base64,x")
    monkeypatch.setattr(conteudo, "ler", lambda nome: {"duelos": [duelo()]})
    return chamadas


def test_story_sem_legenda_um_slide_e_30_minutos_depois_do_post(baixadas):
    spec = story_duelo.montar(2026, None, {})
    assert spec["formato"] == "story" and spec["legenda"] == ""
    assert len(spec["slides"]) == 1 and spec["slides"][0][0] == "duelo_story.html"
    assert spec["agendado_para"] == datetime(2027, 1, 5, 18, 30, tzinfo=config.FUSO)
    assert spec["expira_em"] == datetime(2027, 1, 6, 18, 30, tzinfo=config.FUSO)
    assert spec["id"] == "2026-story_duelo-l-a-vs-b"
    assert spec["origem"]["fonte_imagens"] == "TMDB"


def test_quando_manual_nao_soma_os_30_minutos(baixadas):
    quando = datetime(2027, 3, 1, 12, 0, tzinfo=config.FUSO)
    assert story_duelo.montar(2026, None, {"quando": quando})["agendado_para"] == quando


def test_story_nao_aceita_travessao_nem_ponto_no_titulo(monkeypatch, baixadas):
    d = duelo()
    d["filmes"][0]["titulo"] = "Filme · A"
    monkeypatch.setattr(conteudo, "ler", lambda nome: {"duelos": [d]})
    with pytest.raises(fonte.ErroFonte, match="ponto central"):
        story_duelo.montar(2026, None, {})
    assert baixadas == []


def test_poster_fora_da_tmdb_falha(monkeypatch):
    d = duelo()
    d["filmes"][0]["poster"] = "https://exemplo.com/a.jpg"
    monkeypatch.setattr(conteudo, "ler", lambda nome: {"duelos": [d]})
    with pytest.raises(fonte.ErroFonte, match="fora da TMDB"):
        story_duelo.montar(2026, None, {})
