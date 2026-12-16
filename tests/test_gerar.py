"""gerar_post: renderiza numa pasta temporária, passa pelos filtros e só então substitui o post da fila."""
from datetime import datetime

import pytest
from PIL import Image

import gerar
from ig import config, fila, fonte, render

QUANDO = datetime(2027, 1, 5, 18, 0, tzinfo=config.FUSO)


def legenda_boa():
    return "Texto.\n\nFonte: TMDB (imagens e dados dos filmes)\n\n#YouChoose"


class Pauta:
    def __init__(self, quando=QUANDO, legenda=None):
        self.quando, self.legenda = quando, legenda or legenda_boa()

    def montar(self, t, n, opcoes):
        return {"pauta": "falsa", "id": "2026-falsa-x", "temporada": 2026, "legenda": self.legenda,
                "slides": [("t.html", {}, "alt")], "agendado_para": self.quando, "expira_em": None,
                "origem": {"fonte_imagens": "TMDB"}}


@pytest.fixture
def ambiente(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "FILA", tmp_path / "fila")
    monkeypatch.setattr(gerar, "agora", lambda: datetime(2026, 12, 16, 12, 0, tzinfo=config.FUSO))
    # o filtro compara o horário com o relógio real do módulo de filtros
    from ig import filtros
    monkeypatch.setattr(filtros, "datetime", type("D", (datetime,), {"now": classmethod(lambda c, tz=None: datetime(2026, 12, 16, 12, 0, tzinfo=tz))}))

    def slide(template, destino, vertical=False, reel=False, estrito=True, **ctx):
        Image.new("RGB", (config.LARGURA, config.ALTURA)).save(destino)
        return destino
    monkeypatch.setattr(render, "slide", slide)

    def usar(pauta):
        monkeypatch.setitem(gerar.PAUTAS, "falsa", pauta)
    return usar


def test_sucesso_grava_post_e_legenda_na_fila(ambiente):
    ambiente(Pauta())
    assert gerar.gerar_post("falsa", 2026, None, {}) == "2026-falsa-x"
    p = fila.pasta("2026-falsa-x")
    assert {x.name for x in p.iterdir()} == {"01.jpg", "post.json", "legenda.txt"}
    assert fila.ler(p)["agendado_para"] == QUANDO.isoformat()


def test_reprovado_nos_filtros_nao_toca_no_post_que_ja_estava_na_fila(ambiente):
    ambiente(Pauta())
    gerar.gerar_post("falsa", 2026, None, {})
    antes = (fila.pasta("2026-falsa-x") / "post.json").read_text()
    ambiente(Pauta(legenda="Sem fonte e com travessão —"))
    with pytest.raises(fonte.ErroFonte, match="reprovado nos filtros"):
        gerar.gerar_post("falsa", 2026, None, {})
    assert (fila.pasta("2026-falsa-x") / "post.json").read_text() == antes


def test_reprovado_sem_post_anterior_nao_deixa_pasta(ambiente):
    ambiente(Pauta(legenda="travessão —"))
    with pytest.raises(fonte.ErroFonte):
        gerar.gerar_post("falsa", 2026, None, {})
    assert not fila.pasta("2026-falsa-x").exists()


def test_post_publicado_nao_e_regerado(ambiente):
    ambiente(Pauta())
    gerar.gerar_post("falsa", 2026, None, {})
    (fila.pasta("2026-falsa-x") / "publicado.json").write_text("{}")
    assert gerar.gerar_post("falsa", 2026, None, {}) is None


def test_redator_so_e_chamado_quando_pedido(ambiente, monkeypatch):
    chamadas = []
    monkeypatch.setattr(gerar.redator, "melhorar", lambda t: chamadas.append(t) or t)
    ambiente(Pauta())
    gerar.gerar_post("falsa", 2026, None, {})
    assert chamadas == []
    gerar.gerar_post("falsa", 2026, None, {"redator": True})
    assert chamadas == [legenda_boa()]


def test_falha_na_renderizacao_nao_deixa_pasta(ambiente, monkeypatch):
    ambiente(Pauta())

    def quebra(*a, **k):
        raise render.Estouro("estourou")
    monkeypatch.setattr(render, "slide", quebra)
    with pytest.raises(render.Estouro):
        gerar.gerar_post("falsa", 2026, None, {})
    assert not fila.pasta("2026-falsa-x").exists()
