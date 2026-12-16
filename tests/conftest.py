from datetime import datetime

import pytest

from ig import config
from ig.pautas import conteudo

# Os testes das pautas usam grades de 2027. Com o relógio real, passariam a falhar quando a data chegasse.
HOJE = datetime(2026, 12, 16, 12, 0, tzinfo=config.FUSO)


@pytest.fixture(autouse=True)
def relogio_fixo(monkeypatch):
    monkeypatch.setattr(conteudo, "agora", lambda: HOJE)
