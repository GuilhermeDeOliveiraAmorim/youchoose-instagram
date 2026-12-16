"""Confere os posts ainda não publicados da fila com os filtros automáticos.

  python filtrar.py          # sai com código 1 se algum post tem problema
"""
import sys

from ig import fila, filtros


def main():
    problemas = filtros.conferir_fila(fila.todos())
    if not problemas:
        print("fila ok")
        return
    for pid, lista in problemas.items():
        print(f"{pid}:")
        for x in lista:
            print(f"  - {x}")
    sys.exit(1)


if __name__ == "__main__":
    main()
