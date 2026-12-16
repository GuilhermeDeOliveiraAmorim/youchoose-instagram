"""Gera os posts do YouChoose na fila (fila/<id>/).

  python gerar.py duelo                         # primeiro duelo de conteudo/duelo.yaml, no horário da grade
  python gerar.py duelo --episodio exemplo      # um duelo pelo id
  python gerar.py duelo --quando "2027-01-01 18:00"
  python gerar.py duelo --pr                    # gera, commita numa branch e abre o PR de aprovação

O merge do PR em main é a aprovação. O GitHub Actions publica no horário.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from ig import config, fila, filtros, fonte, redator, render, video
from ig.pautas import PAUTAS
from ig.pautas.comum import agora


def _renderizar(spec, p, estrito=True):
    """Grava as mídias do post em p e devolve os campos de post.json que dependem do formato.

    Conteúdo que passa da área útil derruba a geração (render.Estouro); com estrito=False, só avisa.
    """
    formato = spec.get("formato")
    if formato == "reel":
        with tempfile.TemporaryDirectory() as tmp:
            cenas = []
            for i, (tpl, c, segundos, fundir) in enumerate(spec["cenas"], 1):
                cenas.append((render.slide(tpl, Path(tmp) / f"{i:02d}.jpg", reel=True, estrito=estrito, **c), segundos, fundir))
            duracao = video.compor(cenas, p / "video.mp4")
        tpl, c = spec["capa"]
        render.slide(tpl, p / "capa.jpg", reel=True, estrito=estrito, **c)
        if not 3 <= duracao <= 15 * 60:
            raise ValueError(f"reel com {duracao:.1f} s; a API aceita de 3 s a 15 min")
        return {"formato": "reel", "video": "video.mp4", "capa": "capa.jpg", "duracao_s": round(duracao, 1),
                "imagens": ["capa.jpg"], "alt_text": []}
    vertical = formato == "story"
    if vertical and len(spec["slides"]) != 1:
        raise ValueError("story é uma mídia só; para uma sequência, crie uma pauta por story")
    imagens, alts = [], []
    for i, (tpl, c, alt) in enumerate(spec["slides"], 1):
        nome_img = f"{i:02d}.jpg"
        render.slide(tpl, p / nome_img, vertical=vertical, estrito=estrito, **c)
        imagens.append(nome_img)
        alts.append(alt)
    return {"formato": formato or ("carrossel" if len(imagens) > 1 else "imagem"), "imagens": imagens, "alt_text": alts}


def gerar_post(nome, t, n, opcoes):
    spec = PAUTAS[nome].montar(t, n, opcoes)
    post_id = spec["id"]
    p = fila.pasta(post_id)
    if (p / "publicado.json").exists():
        print(f"  {post_id}: já publicado, não regero")
        return None
    if opcoes.get("redator") and spec["legenda"]:
        spec["legenda"] = redator.melhorar(spec["legenda"])  # só a abertura; falha mantém o texto original
    # Tudo é feito numa pasta temporária: estouro, falha ou reprovação nos filtros não tocam no que já está na fila.
    with tempfile.TemporaryDirectory(prefix="post-") as tmp:
        t_dir = Path(tmp) / post_id
        t_dir.mkdir()
        midia = _renderizar(spec, t_dir, estrito=getattr(PAUTAS[nome], "GUARDA_ESTRITA", True))
        ag, exp = spec["agendado_para"], spec.get("expira_em")
        if exp and ag >= exp:
            print(f"  aviso: {post_id} agendado para depois de expirar ({exp:%d/%m %H:%M}); não vai ser publicado")
        fila.gravar_json(t_dir, "post.json", {
            "id": post_id, "pauta": spec["pauta"], "temporada": spec.get("temporada", t), "rodada": None, **midia,
            "agendado_para": ag.isoformat(), "expira_em": exp.isoformat() if exp else None,
            "legenda": spec["legenda"], "gerado_em": agora().isoformat(), "origem": spec.get("origem", {}),
            "depende_de": spec.get("depende_de_id"),
        })
        if spec["legenda"]:
            (t_dir / "legenda.txt").write_text(spec["legenda"] + "\n", encoding="utf-8")
        # Filtros automáticos: post com problema não entra na fila.
        novo = fila.ler(t_dir)
        problemas = filtros.conferir(novo, t_dir, [x for x in fila.todos() if x["id"] != post_id] + [novo])
        if problemas:
            raise fonte.ErroFonte(f"{post_id} reprovado nos filtros: " + "; ".join(problemas))
        if p.exists():
            shutil.rmtree(p)
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(t_dir), str(p))
    resumo = (f"reel de {midia['duracao_s']} s" if midia["formato"] == "reel"
              else f"{midia['formato']}, {len(midia['imagens'])} imagem(ns)")
    print(f"  {post_id}: {resumo}, publica a partir de {ag:%d/%m %H:%M}"
          + (f", expira {exp:%d/%m %H:%M}" if exp else ""))
    return post_id


def git(*args, **kw):
    return subprocess.run(["git", *args], cwd=config.RAIZ, check=True, text=True, capture_output=True, **kw).stdout.strip()


def abrir_pr(ids, t, n, momento, extras=()):
    """PR de aprovação com os posts de `ids` e os arquivos `extras` (ex.: YAMLs do calendário)."""
    repo = subprocess.run(["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"],
                          cwd=config.RAIZ, check=True, text=True, capture_output=True).stdout.strip()
    branch = f"post/{ids[0]}-{datetime.now():%H%M}"
    assunto = f"post {', '.join(ids)}"
    base = git("rev-parse", "--abbrev-ref", "HEAD")
    git("switch", "-c", branch)
    try:
        git("add", *[f"fila/{i}" for i in ids], *extras)
        git("commit", "-m", f"chore(fila): {assunto}")
        git("push", "-u", "origin", branch)
        corpo = []
        for i in ids:
            post = fila.ler(fila.pasta(i))
            raw = f"https://raw.githubusercontent.com/{repo}/{branch}/fila/{i}"
            fmt = post.get("formato", "carrossel")
            corpo.append(f"## {i} ({fmt})\n\nPublica a partir de **{post['agendado_para']}**"
                         + (f", expira {post['expira_em']}" if post["expira_em"] else "") + "\n")
            corpo.append(" ".join(f'<img src="{raw}/{img}" width="260">' for img in post["imagens"]))
            if fmt == "reel":
                corpo.append(f"\nCapa acima. [Assistir ao vídeo ({post['duracao_s']} s)]({raw}/{post['video']})\n")
            if post["legenda"]:
                corpo.append("\n<details><summary>Legenda</summary>\n\n```\n" + post["legenda"] + "\n```\n</details>\n")
            elif fmt == "story":
                corpo.append("\nStory não tem legenda.\n")
        corpo.append("Merge = aprovação. O Actions publica no horário agendado.")
        url = subprocess.run(["gh", "pr", "create", "--base", "main", "--head", branch,
                              "--title", assunto[0].upper() + assunto[1:], "--body", "\n".join(corpo)],
                             cwd=config.RAIZ, check=True, text=True, capture_output=True).stdout.strip()
        print(url)
    finally:
        git("switch", base)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("o_que", help="a pauta: " + ", ".join(PAUTAS))
    ap.add_argument("--ano", type=int, default=datetime.now().year)
    ap.add_argument("--quando", help="horário de Brasília, AAAA-MM-DD HH:MM (padrão: o da grade do YAML)")
    ap.add_argument("--episodio", help="duelo: id em conteudo/duelo.yaml")
    ap.add_argument("--pr", action="store_true", help="commita numa branch e abre o PR de aprovação")
    a = ap.parse_args()
    if a.o_que not in PAUTAS:
        sys.exit(f"pauta desconhecida: {a.o_que}")
    opcoes = {"episodio": a.episodio,
              "quando": datetime.strptime(a.quando, "%Y-%m-%d %H:%M").replace(tzinfo=config.FUSO) if a.quando else None}
    try:
        pid = gerar_post(a.o_que, a.ano, None, opcoes)
    except fonte.ErroFonte as e:
        sys.exit(f"{a.o_que}: {e}")
    if a.pr and pid:
        abrir_pr([pid], a.ano, None, a.o_que)


if __name__ == "__main__":
    main()
