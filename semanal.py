"""Rotina semanal: completa o calendário, gera os posts da semana, aplica os filtros e abre o PR de aprovação.

  python semanal.py --dry-run          # só mostra o plano
  python semanal.py                    # gera na fila local
  python semanal.py --pr --redator     # no Actions: gera, abre o PR; abertura da legenda pela Claude API

Nada é publicado aqui: o merge do PR é a aprovação e o publicar.yml publica no horário.
Sem votos suficientes numa lista, o 'quem lidera' dela é pulado (filtro), não inventado.
"""
import argparse
import json
import sys
from pathlib import Path

from ig import config, duelos, fila, fonte, lider, quiz, semanal, yamlio
from ig.pautas.comum import agora
from gerar import abrir_pr, gerar_post

CANDIDATAS = config.RAIZ / "conteudo" / "candidatas"
DUELOS_YAML = config.RAIZ / "conteudo" / "duelo_filmes.yaml"
QUIZ_YAML = config.RAIZ / "conteudo" / "quiz_cena.yaml"
LIDER_YAML = config.RAIZ / "conteudo" / "lider_lista.yaml"


def _relativo(caminho):
    """Caminho relativo à raiz do repo, para o git add do PR."""
    try:
        return str(caminho.relative_to(config.RAIZ))
    except ValueError:
        return str(caminho)


def completar_calendario(t, dry):
    """Lista nova em conteudo/candidatas/ ganha duelos e quizzes no calendário.

    Devolve (arquivos alterados, duelos, quizzes) já com a lista nova, também no dry-run."""
    candidatas = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(CANDIDATAS.glob("*.json"))]
    d_yaml = yamlio.ler(DUELOS_YAML).get("duelos", [])
    q_yaml = yamlio.ler(QUIZ_YAML).get("quizzes", [])
    alterados = []
    for c in semanal.listas_novas(candidatas, d_yaml):
        novos_d, novos_q = semanal.calendario_da_lista(c, t, d_yaml, q_yaml)
        print(f"calendário: lista nova '{c['lista']['id']}' com {len(novos_d)} duelos e {len(novos_q)} quizzes, "
              f"de {novos_d[0]['grade']} a {novos_d[-1]['grade']}")
        d_yaml = duelos.mesclar(d_yaml, novos_d)  # em memória nos dois modos, para o dry-run mostrar as datas reais
        q_yaml = quiz.mesclar(q_yaml, novos_q)
        if dry:
            continue
        alterados = [DUELOS_YAML, QUIZ_YAML]
        yamlio.gravar(DUELOS_YAML, "# Pauta duelo_filmes: gerado por semanal.py/gerar_duelos.py (fonte TMDB).\n",
                      {"pauta": "duelo_filmes", "duelos": d_yaml})
        yamlio.gravar(QUIZ_YAML, "# Pauta quiz_cena: gerado por semanal.py/gerar_quiz.py (fonte TMDB).\n",
                      {"pauta": "quiz_cena", "quizzes": q_yaml})
    return alterados, d_yaml, q_yaml


def coletar_lider(t, dias, dry, ocupados, avisos):
    """Um 'quem lidera' por semana, na primeira lista do site com votos suficientes."""
    quando = semanal.proxima_lacuna(t, dias, ocupados)
    if not quando:
        print("lider_lista: sem dia livre na janela")
        return None
    try:
        listas = lider.listas()
    except fonte.ErroFonte as e:  # site fora do ar: o quem lidera é opcional, mas o aviso aparece no Actions
        avisos.append(f"lider_lista pulado: {e}")
        return None
    for lista_id in semanal.escolher_lista_lider([x["id"] for x in listas], t):
        try:
            nome, ranking = lider.buscar(lista_id, todas=listas)
            item = lider.montar(lista_id, nome, ranking, quando)
        except fonte.ErroFonte as e:
            print(f"lider_lista: {lista_id} pulada ({e})")
            continue
        if not dry:
            y = yamlio.ler(LIDER_YAML)
            retratos = [r for r in y.get("retratos", []) if r["id"] != item["id"]] + [item]
            yamlio.gravar(LIDER_YAML,
                          "# Pauta lider_lista: retratos coletados do site por semanal.py/gerar_lider.py.\n",
                          {"pauta": "lider_lista", "retratos": retratos})
        print(f"lider_lista: {item['id']} ({item['total_duelos']} duelos)")
        return item["id"], LIDER_YAML
    print("lider_lista: nenhuma lista com votos suficientes; pulado")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=8, help="janela do planejamento (padrão 8, cobre a semana seguinte)")
    ap.add_argument("--pr", action="store_true", help="abre o PR de aprovação com os posts gerados")
    ap.add_argument("--redator", action="store_true", help="abertura da legenda pela Claude API (ANTHROPIC_API_KEY)")
    ap.add_argument("--dry-run", action="store_true", help="só mostra o plano")
    a = ap.parse_args()
    t = agora()
    alterados, d_yaml, q_yaml = completar_calendario(t, a.dry_run)
    avisos = []
    existentes = {p.name for p in config.FILA.iterdir()} if config.FILA.exists() else set()
    plano = semanal.planejar(t, a.dias, d_yaml, q_yaml, existentes)
    ocupados = semanal.dias_de_feed(fila.todos()) | {q.date() for p, _, q in plano if p != "story_duelo"}
    achado = coletar_lider(t, a.dias, a.dry_run, ocupados, avisos)
    if achado:
        plano.append(("lider_lista", achado[0], None))
        if not a.dry_run:
            alterados.append(achado[1])
    for av in avisos:
        print(f"::warning::{av}")
    if not plano:
        print("nada novo para a janela")
        return
    for pauta, ep, quando in plano:
        print(f"plano: {pauta} {ep}" + (f" em {quando:%d/%m %H:%M}" if quando else ""))
    if a.dry_run:
        return
    gerados, falhas = [], []
    for pauta, ep, _ in plano:
        try:
            pid = gerar_post(pauta, t.year, None, {"episodio": ep, "quando": None, "redator": a.redator})
        except (fonte.ErroFonte, ValueError) as e:
            falhas.append(f"{pauta} {ep}: {e}")
            continue
        if pid:
            gerados.append(pid)
    for f in falhas:
        print(f"falhou: {f}")
    print(f"{len(gerados)} posts gerados, {len(falhas)} falhas")
    if a.pr and gerados:
        abrir_pr(gerados, t.year, None, "semanal", [_relativo(x) for x in alterados])
    if falhas:
        sys.exit(1)


if __name__ == "__main__":
    main()
