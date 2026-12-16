"""Regras de texto compartilhadas (sem dependência de pautas): símbolos proibidos, limites da legenda."""
import re

PROIBIDOS = {"—": "travessão", "·": "ponto central (·)", "•": "bolinha (•)"}
PENDENTE = "A VERIFICAR"
LEGENDA, HASHTAGS = 2200, 30
_HASHTAG = re.compile(r"(?<!\w)#\w")


def n_hashtags(texto):
    return len(_HASHTAG.findall(texto))


def limites_da_legenda(texto):
    """Problemas de tamanho da legenda (lista vazia = passa)."""
    p = []
    if len(texto) > LEGENDA:
        p.append(f"legenda com {len(texto)} caracteres, limite {LEGENDA}")
    n = n_hashtags(texto)
    if n > HASHTAGS:
        p.append(f"legenda com {n} hashtags, limite {HASHTAGS}")
    return p
