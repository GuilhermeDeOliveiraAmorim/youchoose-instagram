"""Vigia os YAMLs de verdade: o calendário gravado não pode ter dois posts de feed no mesmo dia."""
from collections import Counter

import yaml

from ig import config
from ig.pautas import conteudo


def grades(arquivo, chave):
    caminho = config.RAIZ / "conteudo" / arquivo
    itens = yaml.safe_load(caminho.read_text(encoding="utf-8")).get(chave, [])
    return [(i["id"], conteudo.parse_grade(i["grade"])) for i in itens]


def test_toda_grade_dos_yamls_tem_data_valida():
    for arquivo, chave in [("duelo_filmes.yaml", "duelos"), ("quiz_cena.yaml", "quizzes"), ("lider_lista.yaml", "retratos")]:
        for item_id, quando in grades(arquivo, chave):
            assert quando is not None, f"{arquivo}: {item_id} sem data válida"


def test_calendario_nao_tem_dois_posts_de_feed_no_mesmo_dia():
    feed = [q.date() for arq, ch in [("duelo_filmes.yaml", "duelos"), ("quiz_cena.yaml", "quizzes")]
            for _, q in grades(arq, ch)]
    repetidos = [d.isoformat() for d, n in Counter(feed).items() if n > 1]
    assert repetidos == []
