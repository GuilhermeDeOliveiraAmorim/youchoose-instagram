"""Pacote de revisão dos posts da fila que ainda não foram publicados, para ler (ou para o Claude Code revisar).

  python revisar.py              # todos os pendentes
  python revisar.py <id> [<id>]  # só estes

As imagens saem como caminhos locais: o agente as abre com a ferramenta de leitura de imagem.
Custo zero: nada aqui chama API.
"""
import sys

from ig import fila, filtros, revisao


def main():
    ids = set(sys.argv[1:])
    posts = [p for p in fila.todos() if not p["_publicado"] and (not ids or p["id"] in ids)]
    if ids and len(posts) != len(ids):
        sys.exit("id fora da fila: " + ", ".join(sorted(ids - {p["id"] for p in posts})))
    if not posts:
        sys.exit("nada pendente na fila")
    print(revisao.INSTRUCAO + "\n")
    for p in posts:
        problemas = filtros.conferir(p, p["_pasta"], [x for x in posts if x["id"] != p["id"]] + [p])
        print(revisao.pacote(p, str(p["_pasta"]), html=False, problemas=problemas))


if __name__ == "__main__":
    main()
