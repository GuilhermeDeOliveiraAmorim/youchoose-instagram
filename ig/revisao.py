"""Pacote de revisão de um post: tudo o que quem aprova precisa ver, num texto só.

Serve ao corpo do PR (imagens por URL) e ao `revisar.py` local (imagens por caminho, para o Claude Code ler).
Reúne o que a máquina já conferiu (filtros) e o que só uma pessoa, ou o agente revisor, confere.
"""
from . import filtros

COMUNS = [
    "Nenhum travessão, ponto central ou bolinha como separador (os filtros pegam; confira o texto das imagens também).",
    "Todo número e todo nome vêm do arquivo indicado em 'Origem' (conteudo/*.yaml). Nada inventado.",
    "O ranking é geral, de todo mundo. Nunca \"seu ranking\" nem \"ranking personalizado\".",
    "Tom do perfil: curto, direto, sem zoar filme, elenco ou quem gosta dele; sem spoiler na capa.",
    "Um único convite: votar no uchoose.net.",
]

POR_PAUTA = {
    "duelo_filmes": [
        "Cada cartaz corresponde ao título e ao ano escritos embaixo dele.",
        "Os dois filmes são do mesmo diretor citado no chapéu.",
    ],
    "story_duelo": [
        "A atribuição \"Fonte: TMDB\" está escrita na imagem (story não tem legenda).",
        "Ao publicar, falta a enquete: a figurinha é posta à mão no app, na folga abaixo da pergunta.",
    ],
    "quiz_cena": [
        "BLOQUEANTE: a cena do slide 1 NÃO mostra o título do filme escrito.",
        "A dica não entrega a resposta e confere com o filme (ano e número de letras).",
        "O cartaz do slide 2 é o do filme da cena.",
    ],
    "lider_lista": [
        "Posição, título e número de duelos batem com o ranking do dia da coleta (campo 'coletado_em').",
        "O ranking pode ter mudado desde a coleta; o post mostra o retrato do dia, e a legenda diz 'agora': aceitável só se for publicado logo.",
    ],
    "duelo": ["O duelo de exemplo foi trocado por filmes reais."],
}

INSTRUCAO = (
    "Revisor: leia as imagens e a legenda abaixo. Marque cada item da lista como aprovado ou reprovado "
    "(bloqueante, importante ou detalhe) e termine com o veredito em uma linha. Regras completas em "
    "`docs/regras-publicacao.md` e `contexto/tom-de-voz.md`."
)


def _imagens(post, base, html):
    if html:
        return " ".join(f'<img src="{base}/{img}" width="260">' for img in post["imagens"])
    return "\n".join(f"- {base}/{img}" for img in post["imagens"])


def _origem(post):
    o = post.get("origem") or {}
    linhas = [f"- pauta: {post['pauta']}"] + [f"- {k}: {v}" for k, v in o.items()]
    return "\n".join(linhas)


def pacote(post, base, *, html=True, problemas=None):
    """Markdown da revisão do post. `base` é a URL (html=True) ou a pasta local das imagens."""
    fmt = post.get("formato", "carrossel")
    exp = f", expira {post['expira_em']}" if post.get("expira_em") else ""
    out = [f"## {post['id']} ({fmt})", "", f"Publica a partir de **{post['agendado_para']}**{exp}", "",
           _imagens(post, base, html), ""]
    if fmt == "reel":
        out += [f"Capa acima; vídeo de {post['duracao_s']} s em `{post['video']}`.", ""]
    if post.get("legenda"):
        out += ["<details open><summary>Legenda</summary>", "", "```", post["legenda"], "```", "</details>", ""]
    elif fmt == "story":
        out += ["Story não tem legenda.", ""]
    if post.get("alt_text"):
        out += ["Texto alternativo:", *[f"{i}. {a}" for i, a in enumerate(post["alt_text"], 1)], ""]
    out += ["Origem:", _origem(post), ""]
    if problemas:
        out += ["**Filtros automáticos: REPROVADO**", *[f"- {p}" for p in problemas], ""]
    else:
        out += ["Filtros automáticos: passou em todas as verificações:",
                *[f"- {v}" for v in filtros.VERIFICACOES], ""]
    out += ["Só a revisão confere (marque cada item):",
            *[f"- [ ] {c}" for c in COMUNS + POR_PAUTA.get(post["pauta"], [])], ""]
    return "\n".join(out)


def corpo_do_pr(posts_com_base):
    """Corpo do PR: o pacote de cada post, mais a instrução de revisão e a regra do merge."""
    partes = [INSTRUCAO, ""]
    partes += [pacote(post, base, html=True, problemas=problemas) for post, base, problemas in posts_com_base]
    partes.append("Merge = aprovação. O Actions publica no horário agendado.")
    return "\n".join(partes)
