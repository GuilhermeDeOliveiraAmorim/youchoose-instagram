"""Duelos de uma lista do app: round-robin e o texto determinístico de cada post.

Nada aqui é escrito por IA: título, ano e cartaz vêm da candidata gerada pelo youchoose
(`npm run gerar-lista`, fonte TMDB) e o texto é um molde fixo. A lógica é pura, sem rede nem disco.
"""
from datetime import datetime, timedelta

from . import config

DIAS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
FONTE = "Fonte: TMDB"


def rodadas(ids):
    """Rodadas de todos contra todos (método do círculo): cada par uma vez e ninguém joga duas
    vezes na mesma rodada. O lado de cada um alterna para equilibrar A e B."""
    xs = list(ids)
    if len(set(xs)) != len(xs):
        raise ValueError("ids repetidos")
    if len(xs) % 2:
        xs.append(None)
    n = len(xs)
    saida = []
    for r in range(n - 1):
        rodada = []
        for i in range(n // 2):
            a, b = xs[i], xs[n - 1 - i]
            if a is not None and b is not None:
                a_primeiro = r % 2 == 0 if i == 0 else i % 2 == 0
                rodada.append((a, b) if a_primeiro else (b, a))
        saida.append(rodada)
        xs = [xs[0], xs[-1], *xs[1:-1]]
    return saida


def pares(ids):
    """As rodadas em fila: (a, b) na ordem dos duelos."""
    return [par for rodada in rodadas(ids) for par in rodada]


def grade(quando):
    return f"{DIAS[quando.weekday()]} {quando:%d/%m/%Y}, {quando:%H:%M}"


def legenda(a, b, diretor):
    return (f"{a['title']} ou {b['title']}?\n\n"
            f"Dois filmes de {diretor}, uma escolha. Vote no {config.DOMINIO} e ajude a montar o ranking de todo mundo.\n\n"
            f"{FONTE} (imagens e dados dos filmes)\n\n"
            f"{config.HASHTAGS}")


CADA_DIAS = 2


def montar(candidata, inicio, cada_dias=CADA_DIAS):
    """Lista de duelos (dicts do conteudo/duelo_filmes.yaml) de uma candidata, um a cada `cada_dias` dias."""
    filmes = {f["id"]: f for f in candidata["filmes"]}
    diretor = candidata["diretor"]["name"]
    lista = candidata["lista"]["id"]
    duelos = []
    for i, (ida, idb) in enumerate(pares(list(filmes))):
        a, b = filmes[ida], filmes[idb]
        duelos.append({
            "id": f"{lista}-{ida}-vs-{idb}",
            "lista": lista,
            "grade": grade(inicio + timedelta(days=cada_dias * i)),
            "chapeu": diretor,
            "filmes": [
                {"id": f["id"], "titulo": f["title"], "ano": f["year"], "tmdb_id": f["tmdbId"], "poster": f["posterUrl"]}
                for f in (a, b)
            ],
            "legenda": legenda(a, b, diretor),
        })
    return duelos


def mesclar(existentes, novos):
    """Troca os duelos da mesma lista pelos novos e preserva os das outras."""
    listas = {d["lista"] for d in novos}
    return [d for d in existentes if d.get("lista") not in listas] + novos
