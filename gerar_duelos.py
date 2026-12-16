"""Cria os duelos round-robin de uma lista do app em conteudo/duelo_filmes.yaml.

  python gerar_duelos.py ../youchoose/data/candidatas/denis-villeneuve.json --inicio "2027-01-05 18:00"

Só escreve o YAML (revisável no git). Para gerar os posts: python gerar.py duelo_filmes --episodio <id>.
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from ig import config, duelos

class _Dumper(yaml.SafeDumper):
    """Texto de várias linhas em bloco literal, legível no git."""


_Dumper.add_representer(str, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", v, style="|" if "\n" in v else None))

CABECALHO = ("# Pauta duelo_filmes: gerado por gerar_duelos.py a partir de uma candidata do app (fonte TMDB).\n"
             "# Texto determinístico, sem IA. Para trocar a legenda de um duelo, edite aqui e gere de novo o post.\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidata", type=Path, help="data/candidatas/<lista>.json do youchoose")
    ap.add_argument("--inicio", required=True, help="primeiro duelo, horário de Brasília, AAAA-MM-DD HH:MM")
    ap.add_argument("--cada-dias", type=int, default=2, help="intervalo entre duelos (padrão 2)")
    ap.add_argument("--saida", type=Path, default=config.RAIZ / "conteudo" / "duelo_filmes.yaml")
    a = ap.parse_args()
    inicio = datetime.strptime(a.inicio, "%Y-%m-%d %H:%M").replace(tzinfo=config.FUSO)
    if a.cada_dias < 1:
        sys.exit("--cada-dias precisa ser 1 ou mais")
    candidata = json.loads(a.candidata.read_text(encoding="utf-8"))
    novos = duelos.montar(candidata, inicio, a.cada_dias)
    existentes = []
    if a.saida.exists():
        existentes = (yaml.safe_load(a.saida.read_text(encoding="utf-8")) or {}).get("duelos", [])
    todos = duelos.mesclar(existentes, novos)
    a.saida.write_text(CABECALHO + yaml.dump({"pauta": "duelo_filmes", "duelos": todos}, Dumper=_Dumper,
                                             allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
    print(f"{len(novos)} duelos de '{candidata['lista']['id']}' em {a.saida} ({len(todos)} no total)")
    print(f"primeiro: {novos[0]['grade']}; último: {novos[-1]['grade']}")


if __name__ == "__main__":
    main()
