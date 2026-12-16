"""Números no formato brasileiro. Ausência vira o marcador do site."""
VAZIO = "–"


def num(v, casas=2):
    if v is None:
        return VAZIO
    s = f"{v:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")
