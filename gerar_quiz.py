"""Cria os quizzes "Qual é o filme?" de uma lista do app em conteudo/quiz_cena.yaml.

  python gerar_quiz.py ../youchoose/data/candidatas/denis-villeneuve.json --inicio "2027-01-06 19:00"

Só escreve o YAML (revisável no git). Para gerar o post: python gerar.py quiz_cena --episodio <id>.
A cena é a imagem de fundo do filme na TMDB: confira no PR que ela não traz o título escrito.
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from ig import config, quiz, yamlio

CABECALHO = ("# Pauta quiz_cena: gerado por gerar_quiz.py a partir de uma candidata do app (fonte TMDB).\n"
             "# Dica só com dado verificável (ano, letras do título). Confira a cena no PR: sem título escrito.\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidata", type=Path)
    ap.add_argument("--inicio", required=True, help="primeiro quiz, horário de Brasília, AAAA-MM-DD HH:MM")
    ap.add_argument("--cada-dias", type=int, default=quiz.CADA_DIAS)
    ap.add_argument("--saida", type=Path, default=config.RAIZ / "conteudo" / "quiz_cena.yaml")
    a = ap.parse_args()
    if a.cada_dias < 1:
        sys.exit("--cada-dias precisa ser 1 ou mais")
    inicio = datetime.strptime(a.inicio, "%Y-%m-%d %H:%M").replace(tzinfo=config.FUSO)
    candidata = json.loads(a.candidata.read_text(encoding="utf-8"))
    novos = quiz.montar(candidata, inicio, a.cada_dias)
    todos = quiz.mesclar(yamlio.ler(a.saida).get("quizzes", []), novos)
    yamlio.gravar(a.saida, CABECALHO, {"pauta": "quiz_cena", "quizzes": todos})
    print(f"{len(novos)} quizzes de '{candidata['lista']['id']}' em {a.saida} ({len(todos)} no total)")


if __name__ == "__main__":
    main()
