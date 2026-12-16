"""Quiz "Qual é o filme?": uma cena (imagem de fundo da TMDB) e dicas que dá para conferir.

As dicas saem só de dado verificável da candidata (ano e número de letras do título). Nada de fala ou
citação gerada. A cena vem da TMDB e precisa de "Fonte: TMDB" na legenda (docs/regras-publicacao.md).
"""
import re
from datetime import timedelta

from . import config
from .duelos import FONTE, grade


def letras(titulo):
    """Quantas letras tem o título, sem espaço, número nem pontuação."""
    return len(re.findall(r"[^\W\d_]", titulo))


def dica(filme):
    return f"Lançado em {filme['year']}. O título tem {letras(filme['title'])} letras."


def legenda(filme, diretor):
    return (f"Qual é o filme?\n\n"
            f"{dica(filme)} É um filme de {diretor}. A resposta está no próximo slide.\n\n"
            f"Vote nos duelos do {config.DOMINIO} e ajude a montar o ranking de todo mundo.\n\n"
            f"{FONTE} (imagens e dados dos filmes)\n\n"
            f"{config.HASHTAGS}")


CADA_DIAS = 6  # com duelos a cada 2 dias, o quiz do dia seguinte ao 1º duelo nunca cai em dia de duelo


def montar(candidata, inicio, cada_dias=CADA_DIAS):
    """Um quiz por filme da candidata, um a cada `cada_dias` dias."""
    diretor = candidata["diretor"]["name"]
    lista = candidata["lista"]["id"]
    quizzes = []
    for i, f in enumerate(candidata["filmes"]):
        if not f.get("backdropUrl"):
            continue  # sem cena não há quiz
        quizzes.append({
            "id": f"{lista}-{f['id']}",
            "lista": lista,
            "grade": grade(inicio + timedelta(days=cada_dias * len(quizzes))),
            "chapeu": diretor,
            "filme": {"id": f["id"], "titulo": f["title"], "ano": f["year"], "tmdb_id": f["tmdbId"],
                      "cena": f["backdropUrl"], "poster": f["posterUrl"]},
            "dica": dica(f),
            "legenda": legenda(f, diretor),
        })
    return quizzes


def mesclar(existentes, novos):
    listas = {q["lista"] for q in novos}
    return [q for q in existentes if q.get("lista") not in listas] + novos
