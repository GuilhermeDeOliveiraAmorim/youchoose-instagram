"""Imagens de filme na arte: só da TMDB (regra em docs/regras-publicacao.md).

O Chrome do render não baixa nada: a imagem entra no template como data URI, já validada.
Falha de rede ou imagem inválida derruba a geração em vez de publicar um slide sem cartaz.
"""
import base64
import hashlib
import io
from urllib.parse import urlparse

import requests
from PIL import Image

from . import config, fonte

HOST_PERMITIDO = "image.tmdb.org"
CACHE = config.RAIZ / ".cache" / "tmdb"


def validar_url(url):
    u = urlparse(url or "")
    if u.scheme != "https" or u.hostname != HOST_PERMITIDO:
        raise fonte.ErroFonte(f"imagem fora da TMDB ({u.hostname or url!r}); só {HOST_PERMITIDO} é permitido")
    return url


def baixar(url):
    """Devolve a imagem como data URI JPEG ou PNG, com cache em .cache/tmdb/."""
    validar_url(url)
    arq = CACHE / hashlib.sha1(url.encode()).hexdigest()
    if not arq.exists():
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
        except requests.RequestException as e:
            raise fonte.ErroFonte(f"não consegui baixar {url}: {type(e).__name__}") from None
        CACHE.mkdir(parents=True, exist_ok=True)
        arq.write_bytes(r.content)
    dados = arq.read_bytes()
    try:
        formato = Image.open(io.BytesIO(dados)).format
    except Exception:
        arq.unlink(missing_ok=True)
        raise fonte.ErroFonte(f"{url} não é uma imagem válida") from None
    if formato not in ("JPEG", "PNG"):
        raise fonte.ErroFonte(f"{url} veio como {formato}; só JPEG e PNG")
    return f"data:image/{formato.lower()};base64,{base64.b64encode(dados).decode()}"
