import pytest

from ig import texto


def test_limites_exatos_passam_e_um_a_mais_falha():
    assert texto.limites_da_legenda("x" * texto.LEGENDA) == []
    assert texto.limites_da_legenda("x" * (texto.LEGENDA + 1)) == [f"legenda com 2201 caracteres, limite 2200"]
    assert texto.limites_da_legenda(" ".join(f"#t{i}" for i in range(30))) == []
    assert texto.limites_da_legenda(" ".join(f"#t{i}" for i in range(31))) == ["legenda com 31 hashtags, limite 30"]


@pytest.mark.parametrize("t,n", [("#a #b", 2), ("a#b", 0), ("# sozinho", 0), ("texto #Filmes.", 1)])
def test_hashtag_so_conta_quando_nao_esta_colada_em_palavra(t, n):
    assert texto.n_hashtags(t) == n


def test_proibidos_cobrem_travessao_ponto_central_e_bolinha():
    assert set(texto.PROIBIDOS) == {"—", "·", "•"}
