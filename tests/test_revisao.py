import pytest

from ig import filtros, revisao


def post(pauta="duelo_filmes", **extra):
    p = {"id": "2026-x", "pauta": pauta, "formato": "carrossel", "imagens": ["01.jpg", "02.jpg"],
         "alt_text": ["primeiro", "segundo"], "agendado_para": "2027-01-05T18:00:00-03:00", "expira_em": None,
         "legenda": "Qual?\n\nFonte: TMDB", "origem": {"conteudo": "conteudo/x.yaml", "duelo": "a-vs-b", "fonte_imagens": "TMDB"}}
    p.update(extra)
    return p


def test_pacote_do_pr_traz_imagens_legenda_alt_origem_filtros_e_checklist():
    md = revisao.pacote(post(), "https://raw/x", html=True)
    assert '<img src="https://raw/x/01.jpg"' in md and '<img src="https://raw/x/02.jpg"' in md
    assert "Qual?\n\nFonte: TMDB" in md
    assert "1. primeiro" in md and "2. segundo" in md
    assert "- duelo: a-vs-b" in md and "- fonte_imagens: TMDB" in md and "- pauta: duelo_filmes" in md
    assert all(f"- {v}" in md for v in filtros.VERIFICACOES)
    assert "passou em todas as verificações" in md
    assert md.count("- [ ] ") == len(revisao.COMUNS) + len(revisao.POR_PAUTA["duelo_filmes"])


def test_pacote_local_usa_caminhos_e_nao_html():
    md = revisao.pacote(post(), "/fila/x", html=False)
    assert "- /fila/x/01.jpg" in md and "<img" not in md


def test_filtro_reprovado_aparece_no_lugar_do_passou():
    md = revisao.pacote(post(), "b", problemas=["texto com travessão"])
    assert "REPROVADO" in md and "- texto com travessão" in md and "passou em todas" not in md


def test_quiz_marca_a_cena_sem_titulo_como_bloqueante():
    md = revisao.pacote(post("quiz_cena"), "b")
    assert "BLOQUEANTE: a cena do slide 1 NÃO mostra o título" in md


def test_story_lembra_a_enquete_manual_e_nao_tem_legenda():
    md = revisao.pacote(post("story_duelo", formato="story", imagens=["01.jpg"], alt_text=["a"], legenda=""), "b")
    assert "Story não tem legenda." in md and "enquete" in md and "<details" not in md


def test_lider_manda_conferir_o_dia_da_coleta():
    assert "coletado_em" in revisao.pacote(post("lider_lista"), "b")


def test_pauta_sem_checklist_proprio_ainda_tem_o_comum():
    assert revisao.pacote(post("outra"), "b").count("- [ ] ") == len(revisao.COMUNS)


def test_corpo_do_pr_junta_posts_instrucao_e_regra_do_merge():
    corpo = revisao.corpo_do_pr([(post(), "u1", None), (post(id="2026-y"), "u2", ["ruim"])])
    assert corpo.startswith(revisao.INSTRUCAO)
    assert corpo.count("## 2026-") == 2 and "REPROVADO" in corpo
    assert corpo.rstrip().endswith("Merge = aprovação. O Actions publica no horário agendado.")


def test_nenhum_texto_do_pacote_usa_simbolo_proibido():
    from ig.texto import PROIBIDOS
    texto = revisao.corpo_do_pr([(post(p), "b", None) for p in ("duelo_filmes", "story_duelo", "quiz_cena", "lider_lista", "duelo")])
    assert not [s for s in PROIBIDOS if s in texto]
