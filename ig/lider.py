"""Post "quem lidera": o topo do ranking de uma lista, com dado real da API pública do site.

Só números que o site devolve (posição e duelos de cada filme). Poucos votos não viram post: o
filtro recusa. A coleta grava um retrato em conteudo/lider_lista.yaml, revisável no git.
"""
from datetime import datetime

import requests

from . import config, fonte
from .duelos import FONTE, grade

SITE = f"https://{config.DOMINIO}"
MIN_DUELOS_TOTAL = 30   # abaixo disso o ranking ainda é ruído
MIN_DUELOS_TOP = 5      # cada filme do pódio precisa ter jogado ao menos isso
TOP = 3


def _json(url, get):
    try:
        r = get(url, timeout=20)
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError) as e:
        raise fonte.ErroFonte(f"não consegui ler {url.removeprefix(SITE)} em {config.DOMINIO}: {type(e).__name__}") from None


def listas(get=requests.get):
    """[{id, name, ...}] das listas do site."""
    return _json(f"{SITE}/api/lists", get)


def buscar(lista_id, get=requests.get, todas=None):
    """(nome da lista, ranking) do site. Só lê; a URL é fixa e o id é validado.
    `todas` (de listas()) evita baixar a relação de listas de novo a cada chamada."""
    if not lista_id or not all(c.isalnum() or c == "-" for c in lista_id):
        raise fonte.ErroFonte(f"id de lista inválido: {lista_id!r}")
    todas = listas(get) if todas is None else todas
    nome = next((x["name"] for x in todas if x.get("id") == lista_id), None)
    if not nome:
        raise fonte.ErroFonte(f"lista '{lista_id}' não existe em {config.DOMINIO}")
    return nome, _json(f"{SITE}/api/lists/{lista_id}/ranking", get)


def total_duelos(ranking):
    """Cada duelo conta uma partida para cada um dos dois filmes."""
    return sum(r["ranking"]["matches"] for r in ranking) // 2


def legenda(nome, top):
    linhas = "\n".join(f"{x['posicao']}º {x['titulo']}" for x in top)
    return (f"Quem lidera o ranking de {nome} agora?\n\n{linhas}\n\n"
            f"É o ranking de todo mundo, e ele muda a cada voto. Vote nos duelos do {config.DOMINIO}.\n\n"
            f"{FONTE} (imagens e dados dos filmes)\n\n{config.HASHTAGS}")


def montar(lista_id, nome, ranking, quando, coletado_em=None):
    """O retrato do ranking como item de conteudo/lider_lista.yaml; fonte.ErroFonte se faltam votos."""
    ordenado = sorted(ranking, key=lambda r: r["position"])
    total = total_duelos(ordenado)
    if total < MIN_DUELOS_TOTAL:
        raise fonte.ErroFonte(f"'{lista_id}' tem {total} duelos; o mínimo para o post é {MIN_DUELOS_TOTAL}")
    top = [{"posicao": r["position"], "titulo": r["movie"]["title"], "poster": r["movie"]["posterUrl"],
            "duelos": r["ranking"]["matches"]} for r in ordenado[:TOP]]
    if len(top) < TOP or any(x["duelos"] < MIN_DUELOS_TOP for x in top):
        raise fonte.ErroFonte(f"o pódio de '{lista_id}' ainda tem filme com menos de {MIN_DUELOS_TOP} duelos")
    data = coletado_em or datetime.now(config.FUSO)
    return {
        "id": f"{lista_id}-{data:%Y-%m-%d}", "lista": lista_id, "nome": nome, "grade": grade(quando),
        "coletado_em": data.isoformat(), "total_duelos": total, "top": top, "legenda": legenda(nome, top),
    }
