"""Filtros automáticos de um post antes de ele entrar na fila: o que a revisão humana não deveria precisar pegar.

conferir(post, outros) devolve a lista de problemas (vazia = passa). Não altera nada e não usa rede.
Cobre: símbolos proibidos, "A VERIFICAR", limites da legenda, fonte da TMDB, imagens no tamanho certo,
texto alternativo, horário no futuro, sem outro post no mesmo minuto e no máximo um post de feed por dia.
"""
import re
from datetime import datetime

from PIL import Image

from . import config
from .duelos import FONTE
from .pautas.conteudo import HASHTAGS, LEGENDA, PENDENTE, PROIBIDOS

FEED = ("carrossel", "imagem")


def _quando(post):
    return datetime.fromisoformat(post["agendado_para"])


def _tamanho_esperado(post):
    return (config.LARGURA, config.ALTURA_VERTICAL if post.get("formato") == "story" else config.ALTURA)


def conferir(post, pasta, outros=(), agora=None):
    """Problemas do post (dict de post.json) na `pasta`; `outros` são os demais posts da fila."""
    agora = agora or datetime.now(config.FUSO)
    p = []
    legenda = post.get("legenda") or ""
    textos = [legenda, *(post.get("alt_text") or [])]
    for simbolo, nome in PROIBIDOS.items():
        if any(simbolo in t for t in textos):
            p.append(f"texto com {nome}")
    if any(PENDENTE in t for t in textos):
        p.append(f'texto com "{PENDENTE}"')
    if len(legenda) > LEGENDA:
        p.append(f"legenda com {len(legenda)} caracteres, limite {LEGENDA}")
    n_hash = len(re.findall(r"(?<!\w)#\w", legenda))
    if n_hash > HASHTAGS:
        p.append(f"legenda com {n_hash} hashtags, limite {HASHTAGS}")
    tmdb = (post.get("origem") or {}).get("fonte_imagens") == "TMDB"
    if tmdb and post.get("formato") != "story" and FONTE not in legenda:
        p.append(f'imagem da TMDB sem "{FONTE}" na legenda')
    if post.get("formato") == "story" and legenda:
        p.append("story não aceita legenda")
    imagens = post.get("imagens") or []
    if not imagens:
        p.append("post sem imagens")
    if len(post.get("alt_text") or []) != len(imagens):
        p.append("texto alternativo não bate com o número de imagens")
    for nome in imagens:
        arq = pasta / nome
        if not arq.exists():
            p.append(f"imagem {nome} não existe")
            continue
        with Image.open(arq) as im:
            if im.size != _tamanho_esperado(post):
                p.append(f"imagem {nome} com {im.size[0]}x{im.size[1]}, esperado {'x'.join(map(str, _tamanho_esperado(post)))}")
    quando = _quando(post)
    if quando <= agora:
        p.append(f"agendado para {quando:%d/%m/%Y %H:%M}, que já passou")
    for o in outros:
        if o["id"] == post["id"]:
            continue
        qo = _quando(o)
        if qo.replace(second=0, microsecond=0) == quando.replace(second=0, microsecond=0):
            p.append(f"mesmo horário de {o['id']}")
        elif (post.get("formato") in FEED and o.get("formato") in FEED and qo.date() == quando.date()
              and not o.get("_publicado")):
            p.append(f"já há um post de feed no dia {quando:%d/%m} ({o['id']})")
    return p


def conferir_fila(posts, agora=None):
    """{id: [problemas]} dos posts ainda não publicados da fila."""
    pendentes = [x for x in posts if not x.get("_publicado")]
    saida = {}
    for post in pendentes:
        problemas = conferir(post, post["_pasta"], pendentes, agora)
        if problemas:
            saida[post["id"]] = problemas
    return saida
