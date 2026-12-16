from datetime import date, datetime

import pytest

from ig import config, semanal

AGORA = datetime(2027, 1, 1, 12, 0, tzinfo=config.FUSO)


def d(i, grade):
    return {"id": i, "lista": "l", "grade": grade}


def test_planeja_so_o_que_cai_na_janela_e_ainda_nao_esta_na_fila():
    duelos = [d("a", "ter 05/01/2027, 18:00"), d("b", "qui 07/01/2027, 18:00"), d("c", "ter 20/01/2027, 18:00"),
              d("velho", "qui 31/12/2026, 18:00")]
    plano = semanal.planejar(AGORA, 8, duelos, [], {"2026-duelo_filmes-b"})
    assert [(p, e) for p, e, _ in plano] == [("duelo_filmes", "a"), ("story_duelo", "a"), ("story_duelo", "b")]
    assert plano[1][2] == datetime(2027, 1, 5, 18, 30, tzinfo=config.FUSO)


def test_planeja_quiz_e_ignora_grade_sem_data():
    quizzes = [{"id": "q", "grade": "qua 06/01/2027, 19:00"}, {"id": "x", "grade": "sem data"}]
    assert semanal.planejar(AGORA, 8, [], quizzes, set()) == [
        ("quiz_cena", "q", datetime(2027, 1, 6, 19, 0, tzinfo=config.FUSO))]


def test_ja_na_fila_nao_planeja_de_novo():
    plano = semanal.planejar(AGORA, 8, [d("a", "ter 05/01/2027, 18:00")], [],
                             {"2026-duelo_filmes-a", "2026-story_duelo-a"})
    assert plano == []


def cand(lista="nova", n=4):
    filmes = [{"id": f"f{i}", "title": f"Filme {i}", "year": 2000 + i, "tmdbId": i, "posterUrl": "p", "backdropUrl": "b"}
              for i in range(n)]
    return {"diretor": {"name": "X"}, "lista": {"id": lista}, "filmes": filmes}


def test_listas_novas_sao_as_sem_duelo_no_calendario():
    assert [c["lista"]["id"] for c in semanal.listas_novas([cand("a"), cand("b")], [d("x", "g") | {"lista": "a"}])] == ["b"]


def test_calendario_olha_tambem_os_quizzes_existentes():
    # quizzes duram mais que os duelos em listas pequenas: a lista nova começa depois dos dois
    duelos_ex = [d("x", "dom 03/01/2027, 18:00")]
    quizzes_ex = [{"id": "q", "lista": "l", "grade": "sab 30/01/2027, 19:00"}]
    duelos, quizzes = semanal.calendario_da_lista(cand(), AGORA, duelos_ex, quizzes_ex)
    assert duelos[0]["grade"] == "seg 01/02/2027, 18:00"
    assert quizzes[0]["grade"] == "ter 02/02/2027, 19:00"


def test_duas_listas_seguidas_nunca_dividem_dia_de_feed():
    d1, q1 = semanal.calendario_da_lista(cand("a", 5), AGORA, [])
    d2, q2 = semanal.calendario_da_lista(cand("b", 5), AGORA, d1, q1)
    dias = [semanal.conteudo.parse_grade(x["grade"]).date() for x in d1 + q1 + d2 + q2]
    assert len(dias) == len(set(dias))


def test_calendario_da_lista_nova_comeca_depois_do_ultimo_duelo():
    existentes = [d("x", "dom 28/02/2027, 18:00")]
    duelos, quizzes = semanal.calendario_da_lista(cand(), AGORA, existentes)
    assert duelos[0]["grade"] == "ter 02/03/2027, 18:00"
    assert quizzes[0]["grade"] == "qua 03/03/2027, 19:00"
    assert len(duelos) == 6 and len(quizzes) == 4


def test_calendario_sem_duelos_antes_comeca_2_dias_depois_de_agora():
    duelos, _ = semanal.calendario_da_lista(cand(), AGORA, [])
    assert duelos[0]["grade"] == "dom 03/01/2027, 18:00"


def test_quiz_e_duelo_nunca_caem_no_mesmo_dia_do_calendario_gerado():
    duelos, quizzes = semanal.calendario_da_lista(cand(n=8), AGORA, [])
    dias_d = {semanal.conteudo.parse_grade(x["grade"]).date() for x in duelos}
    dias_q = {semanal.conteudo.parse_grade(x["grade"]).date() for x in quizzes}
    assert dias_d.isdisjoint(dias_q)


def test_dias_de_feed_ignora_story_e_publicado():
    posts = [{"formato": "carrossel", "agendado_para": "2027-01-05T18:00:00-03:00"},
             {"formato": "story", "agendado_para": "2027-01-06T18:30:00-03:00"},
             {"formato": "imagem", "agendado_para": "2027-01-07T18:00:00-03:00", "_publicado": {"id": 1}}]
    assert semanal.dias_de_feed(posts) == {date(2027, 1, 5)}


def test_proxima_lacuna_pula_dias_ocupados():
    ocupados = {date(2027, 1, 2), date(2027, 1, 3)}
    assert semanal.proxima_lacuna(AGORA, 8, ocupados) == datetime(2027, 1, 4, 12, 0, tzinfo=config.FUSO)
    todos = {date(2027, 1, 1 + i) for i in range(1, 9)}
    assert semanal.proxima_lacuna(AGORA, 8, todos) is None


def test_lista_do_lider_roda_por_semana():
    a = semanal.escolher_lista_lider(["c", "a", "b"], AGORA)
    b = semanal.escolher_lista_lider(["c", "a", "b"], datetime(2027, 1, 8, 12, tzinfo=config.FUSO))
    # 01/01/2027 é a semana ISO 53 (53 % 3 = 2); 08/01/2027 é a semana 1 (1 % 3 = 1)
    assert a == ["c", "a", "b"]
    assert b == ["b", "c", "a"]
    assert semanal.escolher_lista_lider([], AGORA) == []
