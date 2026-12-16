"""Planejamento semanal: o que entra na fila nos próximos dias. Funções puras, sem rede nem disco.

semanal.py (na raiz) usa isto para gerar os posts, aplicar os filtros e abrir o PR de aprovação.
"""
from datetime import date, datetime, time, timedelta

from . import config, duelos, quiz
from .pautas import conteudo

DEPOIS_DO_POST = timedelta(minutes=30)
HORA_DUELO, HORA_QUIZ, HORA_LIDER = time(18, 0), time(19, 0), time(12, 0)
CADA_DIAS_DUELO, CADA_DIAS_QUIZ = 2, 6  # 2 e 6 dias: quiz no dia seguinte ao primeiro duelo cai sempre em dia ímpar


def post_id(pauta, item_id):
    return f"{conteudo.ENTRESSAFRA}-{pauta}-{item_id}"


def na_janela(agora, dias, grade):
    quando = conteudo.parse_grade(grade)
    return quando if quando and agora < quando <= agora + timedelta(days=dias) else None


def planejar(agora, dias, duelos_yaml, quizzes_yaml, existentes):
    """[(pauta, episodio, quando)] dos itens da grade na janela que ainda não estão na fila."""
    plano = []
    for d in duelos_yaml:
        q = na_janela(agora, dias, d.get("grade"))
        if not q:
            continue
        if post_id("duelo_filmes", d["id"]) not in existentes:
            plano.append(("duelo_filmes", d["id"], q))
        if q + DEPOIS_DO_POST > agora and post_id("story_duelo", d["id"]) not in existentes:
            plano.append(("story_duelo", d["id"], q + DEPOIS_DO_POST))
    for z in quizzes_yaml:
        q = na_janela(agora, dias, z.get("grade"))
        if q and post_id("quiz_cena", z["id"]) not in existentes:
            plano.append(("quiz_cena", z["id"], q))
    return sorted(plano, key=lambda x: x[2])


def listas_novas(candidatas, duelos_yaml):
    """Candidatas (dicts) cuja lista ainda não tem duelos no calendário."""
    com_duelos = {d["lista"] for d in duelos_yaml}
    return [c for c in candidatas if c["lista"]["id"] not in com_duelos]


def _hora(dia, hora):
    return datetime.combine(dia, hora, tzinfo=config.FUSO)


def calendario_da_lista(candidata, agora, duelos_yaml):
    """Duelos e quizzes de uma lista nova, começando depois do último duelo agendado (ou 2 dias após agora)."""
    ultimo = max((q for q in (conteudo.parse_grade(d.get("grade")) for d in duelos_yaml) if q), default=None)
    primeiro_dia = (max(ultimo, agora) if ultimo else agora).date() + timedelta(days=CADA_DIAS_DUELO)
    inicio_duelos = _hora(primeiro_dia, HORA_DUELO)
    inicio_quizzes = _hora(primeiro_dia + timedelta(days=1), HORA_QUIZ)
    return (duelos.montar(candidata, inicio_duelos, CADA_DIAS_DUELO),
            quiz.montar(candidata, inicio_quizzes, CADA_DIAS_QUIZ))


def dias_de_feed(posts_pendentes):
    """Datas que já têm post de feed na fila."""
    return {datetime.fromisoformat(p["agendado_para"]).date() for p in posts_pendentes
            if p.get("formato") in ("carrossel", "imagem") and not p.get("_publicado")}


def proxima_lacuna(agora, dias, ocupados, hora=HORA_LIDER):
    """Primeiro horário da janela, em dia sem post de feed; None se não houver."""
    for i in range(1, dias + 1):
        dia = agora.date() + timedelta(days=i)
        if dia not in ocupados:
            return _hora(dia, hora)
    return None


def escolher_lista_lider(listas_ids, agora):
    """Roda as listas do site semana a semana, para o 'quem lidera' não repetir sempre a mesma."""
    if not listas_ids:
        return []
    ordem = sorted(listas_ids)
    semana = agora.isocalendar()[1] % len(ordem)
    return ordem[semana:] + ordem[:semana]
