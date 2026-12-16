import base64
import io

import pytest
import requests
from PIL import Image

from ig import fonte, imagens


def jpeg():
    buf = io.BytesIO()
    Image.new("RGB", (4, 6), "red").save(buf, "JPEG")
    return buf.getvalue()


class Resposta:
    def __init__(self, conteudo, ok=True):
        self.content, self._ok = conteudo, ok

    def raise_for_status(self):
        if not self._ok:
            raise requests.HTTPError("500")


@pytest.fixture(autouse=True)
def cache_temporario(tmp_path, monkeypatch):
    monkeypatch.setattr(imagens, "CACHE", tmp_path / "cache")


@pytest.mark.parametrize("url", [
    "http://image.tmdb.org/t/p/w500/a.jpg",          # sem https
    "https://exemplo.com/a.jpg",                       # outro host
    "https://image.tmdb.org.evil.com/a.jpg",           # host que só começa igual
    "https://evil.com/image.tmdb.org/a.jpg",           # host só no caminho
    "", None,
])
def test_recusa_url_fora_da_tmdb(url):
    with pytest.raises(fonte.ErroFonte, match="fora da TMDB"):
        imagens.validar_url(url)


def test_baixa_e_devolve_data_uri(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *a, **k: Resposta(jpeg()))
    uri = imagens.baixar("https://image.tmdb.org/t/p/w500/a.jpg")
    assert uri.startswith("data:image/jpeg;base64,")
    assert base64.b64decode(uri.split(",", 1)[1]) == jpeg()


def test_aceita_png(monkeypatch):
    buf = io.BytesIO()
    Image.new("RGB", (2, 2)).save(buf, "PNG")
    monkeypatch.setattr(requests, "get", lambda *a, **k: Resposta(buf.getvalue()))
    assert imagens.baixar("https://image.tmdb.org/t/p/w500/a.png").startswith("data:image/png;base64,")


def test_segunda_chamada_usa_o_cache(monkeypatch):
    chamadas = []
    monkeypatch.setattr(requests, "get", lambda *a, **k: chamadas.append(1) or Resposta(jpeg()))
    url = "https://image.tmdb.org/t/p/w500/a.jpg"
    imagens.baixar(url)
    imagens.baixar(url)
    assert len(chamadas) == 1


def test_nao_consulta_a_rede_para_host_proibido(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("não deveria baixar"))
    with pytest.raises(fonte.ErroFonte):
        imagens.baixar("https://exemplo.com/a.jpg")


def test_falha_de_rede_vira_erro_da_fonte_sem_vazar_a_url_completa(monkeypatch):
    def cai(*a, **k):
        raise requests.ConnectionError("sem rede")
    monkeypatch.setattr(requests, "get", cai)
    with pytest.raises(fonte.ErroFonte, match="ConnectionError"):
        imagens.baixar("https://image.tmdb.org/t/p/w500/a.jpg")


def test_conteudo_que_nao_e_imagem_falha_e_nao_fica_no_cache(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *a, **k: Resposta(b"<html>erro</html>"))
    with pytest.raises(fonte.ErroFonte, match="não é uma imagem"):
        imagens.baixar("https://image.tmdb.org/t/p/w500/a.jpg")
    assert not any(imagens.CACHE.iterdir())


def test_formato_diferente_de_jpeg_e_png_falha(monkeypatch):
    buf = io.BytesIO()
    Image.new("RGB", (2, 2)).save(buf, "GIF")
    monkeypatch.setattr(requests, "get", lambda *a, **k: Resposta(buf.getvalue()))
    with pytest.raises(fonte.ErroFonte, match="GIF"):
        imagens.baixar("https://image.tmdb.org/t/p/w500/a.jpg")
