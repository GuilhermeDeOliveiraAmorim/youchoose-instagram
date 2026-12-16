"""CLIs de geração de calendário: gravam YAML revisável, validam argumentos e não usam rede."""
import json
import sys

import pytest
import yaml

import gerar_duelos
import gerar_lider
import gerar_quiz
from ig import config, fonte, lider
from tests.test_lider import ranking


def candidata(tmp_path, n=4):
    filmes = [{"id": f"f{i}", "title": f"Filme {i}", "year": 2000 + i, "tmdbId": i,
               "posterUrl": f"https://image.tmdb.org/t/p/w500/p{i}.jpg",
               "backdropUrl": f"https://image.tmdb.org/t/p/w1280/b{i}.jpg"} for i in range(n)]
    arq = tmp_path / "c.json"
    arq.write_text(json.dumps({"diretor": {"name": "Fulana"}, "lista": {"id": "fulana"}, "filmes": filmes}))
    return arq


def rodar(modulo, monkeypatch, *argv):
    monkeypatch.setattr(sys, "argv", ["x", *map(str, argv)])
    modulo.main()


def test_gerar_duelos_grava_o_yaml_e_substitui_so_a_mesma_lista(tmp_path, monkeypatch):
    saida = tmp_path / "d.yaml"
    saida.write_text(yaml.dump({"duelos": [{"id": "outro", "lista": "outra", "grade": "x"}]}))
    rodar(gerar_duelos, monkeypatch, candidata(tmp_path), "--inicio", "2027-01-05 18:00", "--saida", saida)
    duelos = yaml.safe_load(saida.read_text())["duelos"]
    assert [d["lista"] for d in duelos].count("fulana") == 6 and duelos[0]["id"] == "outro"
    rodar(gerar_duelos, monkeypatch, candidata(tmp_path), "--inicio", "2027-02-02 18:00", "--saida", saida)
    assert len(yaml.safe_load(saida.read_text())["duelos"]) == 7  # não duplicou


@pytest.mark.parametrize("modulo,arg", [(gerar_duelos, "--inicio"), (gerar_quiz, "--inicio")])
def test_cada_dias_zero_sai_com_erro_e_nao_grava(tmp_path, monkeypatch, modulo, arg):
    saida = tmp_path / "s.yaml"
    with pytest.raises(SystemExit, match="1 ou mais"):
        rodar(modulo, monkeypatch, candidata(tmp_path), arg, "2027-01-05 18:00", "--cada-dias", 0, "--saida", saida)
    assert not saida.exists()


def test_gerar_quiz_grava_um_quiz_por_filme_a_cada_6_dias(tmp_path, monkeypatch):
    saida = tmp_path / "q.yaml"
    rodar(gerar_quiz, monkeypatch, candidata(tmp_path), "--inicio", "2027-01-06 19:00", "--saida", saida)
    quizzes = yaml.safe_load(saida.read_text())["quizzes"]
    assert [q["grade"] for q in quizzes[:2]] == ["qua 06/01/2027, 19:00", "ter 12/01/2027, 19:00"]
    assert len(quizzes) == 4


def test_data_com_formato_errado_falha(tmp_path, monkeypatch):
    with pytest.raises(ValueError):
        rodar(gerar_quiz, monkeypatch, candidata(tmp_path), "--inicio", "06/01/2027", "--saida", tmp_path / "q.yaml")


def falso_buscar(monkeypatch, dados=None, erro=None):
    def buscar(lista_id, get=None, todas=None):
        if erro:
            raise erro
        return "Lista L", dados
    monkeypatch.setattr(lider, "buscar", buscar)


def test_gerar_lider_grava_e_troca_o_retrato_do_mesmo_dia(tmp_path, monkeypatch, capsys):
    saida = tmp_path / "l.yaml"
    falso_buscar(monkeypatch, ranking())
    for _ in range(2):
        rodar(gerar_lider, monkeypatch, "l", "--quando", "2027-01-08 18:00", "--saida", saida)
    retratos = yaml.safe_load(saida.read_text())["retratos"]
    assert len(retratos) == 1 and retratos[0]["lista"] == "l" and retratos[0]["total_duelos"] == 31
    assert "Filme 0" in capsys.readouterr().out


def test_gerar_lider_sem_votos_suficientes_sai_com_erro_e_nao_grava(tmp_path, monkeypatch):
    saida = tmp_path / "l.yaml"
    falso_buscar(monkeypatch, ranking((3, 3, 2, 2)))
    with pytest.raises(SystemExit, match="mínimo para o post"):
        rodar(gerar_lider, monkeypatch, "l", "--quando", "2027-01-08 18:00", "--saida", saida)
    assert not saida.exists()


def test_gerar_lider_erro_do_site_vira_saida_limpa(tmp_path, monkeypatch):
    falso_buscar(monkeypatch, erro=fonte.ErroFonte("site fora do ar"))
    with pytest.raises(SystemExit, match="site fora do ar"):
        rodar(gerar_lider, monkeypatch, "l", "--quando", "2027-01-08 18:00", "--saida", tmp_path / "l.yaml")


def test_parse_quando_usa_horario_de_brasilia():
    q = config.parse_quando("2027-01-05 18:00")
    assert q.utcoffset().total_seconds() == -3 * 3600 and (q.hour, q.minute) == (18, 0)
