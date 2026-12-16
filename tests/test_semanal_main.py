"""semanal.py: a rotina inteira com YAMLs e fila em pastas temporárias, gerar_post e o site falsos."""
import json
import sys
from datetime import datetime

import pytest
import yaml

import semanal as rotina
from ig import config, fonte, lider
from ig.pautas import comum
from tests.test_lider import ranking

HOJE = datetime(2026, 12, 16, 12, 0, tzinfo=config.FUSO)


@pytest.fixture
def raiz(tmp_path, monkeypatch):
    (tmp_path / "candidatas").mkdir()
    filmes = [{"id": f"f{i}", "title": f"Filme {i}", "year": 2000 + i, "tmdbId": i, "posterUrl": "p", "backdropUrl": "b"}
              for i in range(3)]
    (tmp_path / "candidatas" / "fulana.json").write_text(
        json.dumps({"diretor": {"name": "Fulana"}, "lista": {"id": "fulana"}, "filmes": filmes}))
    monkeypatch.setattr(rotina, "CANDIDATAS", tmp_path / "candidatas")
    monkeypatch.setattr(rotina, "DUELOS_YAML", tmp_path / "duelos.yaml")
    monkeypatch.setattr(rotina, "QUIZ_YAML", tmp_path / "quiz.yaml")
    monkeypatch.setattr(rotina, "LIDER_YAML", tmp_path / "lider.yaml")
    monkeypatch.setattr(config, "FILA", tmp_path / "fila")
    monkeypatch.setattr(rotina, "agora", lambda: HOJE)
    monkeypatch.setattr(rotina.semanal.conteudo, "agora", lambda: HOJE)
    # site: uma lista sem votos suficientes
    monkeypatch.setattr(lider, "listas", lambda get=None: [{"id": "l", "name": "Lista L"}])
    monkeypatch.setattr(lider, "buscar", lambda lista_id, get=None, todas=None: ("Lista L", ranking((3, 3, 2, 2))))
    return tmp_path


def rodar(monkeypatch, *argv):
    monkeypatch.setattr(sys, "argv", ["semanal.py", *argv])
    rotina.main()


def test_dry_run_mostra_o_plano_e_nao_grava_nada(raiz, monkeypatch, capsys):
    chamadas = []
    monkeypatch.setattr(rotina, "gerar_post", lambda *a, **k: chamadas.append(a))
    rodar(monkeypatch, "--dry-run", "--dias", "30")
    saida = capsys.readouterr().out
    assert "lista nova 'fulana'" in saida and "plano: duelo_filmes fulana-" in saida
    assert not (raiz / "duelos.yaml").exists() and not (raiz / "quiz.yaml").exists()
    assert chamadas == []


def test_rotina_grava_o_calendario_gera_os_posts_e_abre_o_pr_com_os_yamls(raiz, monkeypatch, capsys):
    gerados, prs = [], []
    monkeypatch.setattr(rotina, "gerar_post", lambda pauta, ano, n, op: gerados.append((pauta, op["episodio"], op["redator"])) or f"id-{pauta}-{op['episodio']}")
    monkeypatch.setattr(rotina, "abrir_pr", lambda ids, t, n, m, extras: prs.append((ids, extras)))
    rodar(monkeypatch, "--dias", "30", "--pr", "--redator")
    assert len(yaml.safe_load((raiz / "duelos.yaml").read_text())["duelos"]) == 3
    assert len(yaml.safe_load((raiz / "quiz.yaml").read_text())["quizzes"]) == 3
    assert gerados and all(redator is True for *_, redator in gerados)
    ids, extras = prs[0]
    assert len(ids) == len(gerados)
    assert any(str(e).endswith("duelos.yaml") for e in extras) and any(str(e).endswith("quiz.yaml") for e in extras)


def test_uma_pauta_que_falha_nao_derruba_as_outras_e_sai_com_codigo_1(raiz, monkeypatch, capsys):
    def gerar(pauta, ano, n, op):
        if pauta == "story_duelo":
            raise fonte.ErroFonte("reprovado nos filtros: teste")
        return f"id-{pauta}-{op['episodio']}"
    monkeypatch.setattr(rotina, "gerar_post", gerar)
    with pytest.raises(SystemExit) as e:
        rodar(monkeypatch, "--dias", "30")
    assert e.value.code == 1
    saida = capsys.readouterr().out
    assert "falhou: story_duelo" in saida and "posts gerados, " in saida and "0 posts gerados" not in saida


def test_site_fora_do_ar_vira_aviso_do_actions_e_nao_derruba_a_rotina(raiz, monkeypatch, capsys):
    def cai(get=None):
        raise fonte.ErroFonte("não consegui ler /api/lists em uchoose.net: ConnectionError")
    monkeypatch.setattr(lider, "listas", cai)
    monkeypatch.setattr(rotina, "gerar_post", lambda p, a, n, o: f"id-{p}-{o['episodio']}")
    rodar(monkeypatch, "--dias", "30")
    assert "::warning::lider_lista pulado" in capsys.readouterr().out


def test_lider_com_votos_suficientes_entra_no_plano_e_no_yaml(raiz, monkeypatch, capsys):
    monkeypatch.setattr(lider, "buscar", lambda lista_id, get=None, todas=None: ("Lista L", ranking()))
    gerados, prs = [], []
    monkeypatch.setattr(rotina, "gerar_post", lambda p, a, n, o: gerados.append(p) or f"id-{p}-{o['episodio']}")
    monkeypatch.setattr(rotina, "abrir_pr", lambda ids, t, n, m, extras: prs.append(extras))
    rodar(monkeypatch, "--dias", "30", "--pr")
    assert "lider_lista" in gerados
    assert len(yaml.safe_load((raiz / "lider.yaml").read_text())["retratos"]) == 1
    assert any(str(e).endswith("lider.yaml") for e in prs[0])


def test_nada_novo_nao_faz_nada(raiz, monkeypatch, capsys):
    (raiz / "candidatas" / "fulana.json").unlink()
    monkeypatch.setattr(lider, "listas", lambda get=None: [])
    chamadas = []
    monkeypatch.setattr(rotina, "gerar_post", lambda *a, **k: chamadas.append(a))
    rodar(monkeypatch, "--dias", "30")
    assert "nada novo" in capsys.readouterr().out and chamadas == []
