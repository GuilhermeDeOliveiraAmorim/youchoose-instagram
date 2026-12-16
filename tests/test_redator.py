import pytest

from ig import redator

LEGENDA = "Arrival ou Incendies?\n\nDois filmes de Denis Villeneuve, uma escolha.\n\nFonte: TMDB\n\n#YouChoose"


class Resp:
    def __init__(self, texto):
        self.content = [type("B", (), {"text": texto})()]


class Cliente:
    def __init__(self, texto=None, erro=None):
        self.texto, self.erro, self.chamadas = texto, erro, []
        self.messages = self

    def create(self, **kw):
        self.chamadas.append(kw)
        if self.erro:
            raise self.erro
        return Resp(self.texto)


def melhorar(texto, **kw):
    logs = []
    return redator.melhorar(LEGENDA, Cliente(texto, **kw), log=logs.append), logs


def test_troca_so_a_abertura_e_preserva_o_resto():
    nova, logs = melhorar("Qual dos dois fica com o seu voto?")
    assert nova.split("\n")[0] == "Qual dos dois fica com o seu voto?"
    assert nova.split("\n", 1)[1] == LEGENDA.split("\n", 1)[1]
    assert logs == []


def test_envia_o_modelo_e_as_regras():
    c = Cliente("Qual você prefere?")
    redator.melhorar(LEGENDA, c)
    kw = c.chamadas[0]
    assert kw["model"] == redator.MODELO and "nunca use travessão" in kw["system"]


@pytest.mark.parametrize("ruim", [
    "A — B?", "A · B?", "Qual? #filmes", "Qual? https://x.com", "Em 2016 qual?", "x" * 91,
    "Duas linhas\nqual?", "", "Qual você prefere", "Qual? 🎬",
])
def test_abertura_reprovada_mantem_a_legenda_original(ruim):
    nova, logs = melhorar(ruim)
    assert nova == LEGENDA and logs


def test_numero_do_texto_original_e_permitido():
    original = "Quem vence em 2016?\n\nFonte: TMDB"
    c = Cliente("Em 2016, quem vence?")
    assert redator.melhorar(original, c, log=lambda _: None).startswith("Em 2016, quem vence?")


def test_falha_da_api_mantem_a_legenda_e_nao_vaza_a_mensagem():
    nova, logs = melhorar(None, erro=RuntimeError("chave sk-ant-segredo recusada"))
    assert nova == LEGENDA
    assert logs == ["  redator falhou (RuntimeError); legenda original mantida"]
    assert "segredo" not in " ".join(logs)


def test_sem_chave_nao_cria_cliente_nem_chama_a_rede(monkeypatch):
    import types
    import sys
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    falso = types.SimpleNamespace(Anthropic=lambda **kw: pytest.fail("não deveria criar cliente sem chave"))
    monkeypatch.setitem(sys.modules, "anthropic", falso)
    assert redator.melhorar(LEGENDA) == LEGENDA


def test_legenda_vazia_passa_direto():
    assert redator.melhorar("", Cliente("x")) == ""
