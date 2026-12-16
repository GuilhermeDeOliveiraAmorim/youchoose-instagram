"""Coleta o ranking de uma lista no site e grava o retrato em conteudo/lider_lista.yaml.

  python gerar_lider.py nolan --quando "2027-01-08 18:00"

Só lê a API pública do site. Sem votos suficientes, não grava nada e explica o motivo.
Para gerar o post: python gerar.py lider_lista --episodio <id>.
"""
import argparse
import sys
from datetime import datetime

from ig import config, fonte, lider, yamlio

CABECALHO = ("# Pauta lider_lista: retrato do ranking coletado por gerar_lider.py (dado real da API do site).\n"
             "# Os números são os do dia da coleta; coletar de novo gera outro item.\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lista", help="id da lista no site, ex.: nolan")
    ap.add_argument("--quando", required=True, help="horário do post, Brasília, AAAA-MM-DD HH:MM")
    ap.add_argument("--saida", default=config.RAIZ / "conteudo" / "lider_lista.yaml")
    a = ap.parse_args()
    quando = datetime.strptime(a.quando, "%Y-%m-%d %H:%M").replace(tzinfo=config.FUSO)
    try:
        nome, ranking = lider.buscar(a.lista)
        item = lider.montar(a.lista, nome, ranking, quando)
    except fonte.ErroFonte as e:
        sys.exit(f"lider_lista: {e}")
    from pathlib import Path
    saida = Path(a.saida)
    itens = [i for i in yamlio.ler(saida).get("retratos", []) if i["id"] != item["id"]] + [item]
    yamlio.gravar(saida, CABECALHO, {"pauta": "lider_lista", "retratos": itens})
    print(f"{item['id']}: {item['total_duelos']} duelos; pódio: " + ", ".join(x["titulo"] for x in item["top"]))


if __name__ == "__main__":
    main()
