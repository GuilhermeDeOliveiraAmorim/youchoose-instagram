"""Pautas sem rodada (entressafra): texto aprovado em conteudo/<pauta>.yaml.

O YAML é a fonte do texto; o código só monta os slides e as cenas. Campo com "A VERIFICAR"
derruba a geração. O pyyaml só é importado aqui dentro: o publicar.py do Actions não precisa dele.
"""
import re
from datetime import datetime

from .. import config, fonte
from ..texto import HASHTAGS, LEGENDA, PENDENTE, PROIBIDOS, limites_da_legenda  # noqa: F401  (reexportados)
from .comum import agora

# Prefixo do id na fila das pautas sem rodada: <ano>-<pauta>. Troque quando o ano virar.
ENTRESSAFRA = 2026

# Variáveis opcionais de cada template: com o StrictUndefined, ausente precisa existir como vazio.
OPCIONAIS = {
    "capa_pergunta.html": {"marca": None, "selo": None},
    "texto.html": {"texto": None, "itens": [], "nota": None},
    "cta.html": {"itens": []},
    "duelo.html": {},
    "duelo_story.html": {},
    "lider.html": {},
    "quiz.html": {},
    "quiz_resposta.html": {},
}


def post_id(pauta, item_id):
    """Id do post na fila: <ano>-<pauta>-<item>. Todas as pautas e o planejamento usam esta função."""
    return f"{ENTRESSAFRA}-{pauta}-{item_id}"


def ler(nome):
    import yaml
    caminho = config.RAIZ / "conteudo" / f"{nome}.yaml"
    if not caminho.exists():
        raise fonte.ErroFonte(f"sem {caminho.relative_to(config.RAIZ)}")
    return yaml.safe_load(caminho.read_text(encoding="utf-8"))


def _textos(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for x in v.values():
            yield from _textos(x)
    elif isinstance(v, list):
        for x in v:
            yield from _textos(x)


def verificar(nome, *publicado):
    """Falha se algum campo que vai ao post ainda tem "A VERIFICAR"."""
    if any(PENDENTE in s for s in _textos(list(publicado))):
        raise fonte.ErroFonte(f"{nome}: há campo com \"{PENDENTE}\" no YAML; confirme o número antes de gerar")


def publicado(blocos):
    """O que vai ao post de cada slide ou cena: campos e texto alternativo."""
    return [{"campos": b.get("campos"), "alt": b.get("alt")} for b in blocos]


def parse_grade(grade):
    """Data e hora de "ter 05/01/2027, 18:00" (campo grade do YAML), ou None se não tiver."""
    m = re.search(r"(\d{2})/(\d{2})/(\d{4}),? (\d{2}):(\d{2})", grade or "")
    if not m:
        return None
    d, mes, a, h, mi = map(int, m.groups())
    try:
        return datetime(a, mes, d, h, mi, tzinfo=config.FUSO)
    except ValueError:  # 31/02, 25:00
        return None


def horario(grade, opcoes, nome):
    """--quando, ou a data e hora da grade do YAML (que segue o calendário de conteúdo)."""
    if opcoes.get("quando"):
        return opcoes["quando"]
    quando = parse_grade(grade)
    if quando is None:
        raise fonte.ErroFonte(f"{nome}: a grade não tem data e hora ({grade!r}); use --quando")
    if quando <= agora():
        raise fonte.ErroFonte(f"{nome}: a data da grade ({quando:%d/%m/%Y %H:%M}) já passou; use --quando")
    return quando


def _intervalo(tempo):
    m = re.fullmatch(r"\s*([\d,]+) a ([\d,]+)\s*", tempo)
    if not m:
        raise fonte.ErroFonte(f"tempo de cena ilegível: {tempo!r}")
    return tuple(float(x.replace(",", ".")) for x in m.groups())


def segundos(tempo):
    """Duração de "3,0 a 6,5" (campo tempo do roteiro)."""
    ini, fim = _intervalo(tempo)
    return round(fim - ini, 2)


# Limites de caracteres da seção 4 do conteudo/ESPEC.md, (feed, reel). Passou, volta ao copywriter.
# A guarda do render (estouro medido no Chrome) vale além destes.
LIMITES = {
    "capa_pergunta.html": {"pergunta": (72, 55), "selo.etiqueta": (40, 40), "selo.texto": (38, 38)},
    "texto.html": {"titulo": (44, 40), "texto": (220, 180), "texto com lista": (110, 60), "nota": (85, 75)},
    "cta.html": {"titulo": (40, 40), "texto": (120, 110)},
    "duelo.html": {"titulo": (50, 50)},
    "duelo_story.html": {"titulo": (50, 50)},
    "lider.html": {"nome": (40, 40), "titulo": (34, 34)},
    "quiz.html": {"dica": (90, 90)},
    "quiz_resposta.html": {"titulo": (40, 40), "detalhe": (60, 60)},
}
CHAPEU = 30


def _medir(tpl, c, reel):
    """[(campo, texto, limite)] de um slide, com as regras de combinação da seção 4."""
    lim = LIMITES.get(tpl, {})
    k = 1 if reel else 0
    campos = [("chapeu", c.get("chapeu"), CHAPEU)]
    if tpl == "capa_pergunta.html":
        pergunta = c["titulo"] + (" " + c["marca"] if c.get("marca") else "")
        campos.append(("titulo + marca", pergunta, lim["pergunta"][k]))
        if c.get("selo"):
            campos += [("selo.etiqueta", c["selo"]["etiqueta"], lim["selo.etiqueta"][k]),
                       ("selo.texto", c["selo"]["texto"], lim["selo.texto"][k])]
    elif tpl == "texto.html":
        itens = c.get("itens") or []
        if itens and not reel:
            # Com lista no feed: título de 1 linha; 4 itens de até 80 sem nota, ou 3 de até 120 (90 com nota).
            if len(itens) > 4 or (len(itens) == 4 and c.get("nota")):
                raise fonte.ErroFonte(f"texto.html com {len(itens)} itens{' e nota' if c.get('nota') else ''}; "
                                      "no feed cabem 4 sem nota ou 3")
            teto = 80 if len(itens) == 4 else 90 if c.get("nota") else 120
            campos.append(("titulo (com lista)", c["titulo"], 24))
        elif itens:
            if len(itens) > 3:
                raise fonte.ErroFonte(f"texto.html com {len(itens)} itens; no reel cabem 3")
            teto = 90
        campos.append(("titulo", c["titulo"], lim["titulo"][k]))
        campos.append(("texto", c.get("texto"), lim["texto com lista" if itens else "texto"][k]))
        campos += [(f"item {i}", x, teto) for i, x in enumerate(itens, 1)]
        campos.append(("nota", c.get("nota"), lim["nota"][k]))
    elif tpl == "cta.html":
        campos += [("titulo", c["titulo"], lim["titulo"][k]), ("texto", c.get("texto"), lim["texto"][k])]
    elif tpl in ("duelo.html", "duelo_story.html"):
        campos += [("titulo_a", c["titulo_a"], lim["titulo"][k]), ("titulo_b", c["titulo_b"], lim["titulo"][k])]
    elif tpl == "lider.html":
        campos.append(("nome", c["nome"], lim["nome"][k]))
        campos += [(f"item {i} titulo", x["titulo"], lim["titulo"][k]) for i, x in enumerate(c["itens"], 1)]
    elif tpl == "quiz.html":
        campos.append(("dica", c["dica"], lim["dica"][k]))
    elif tpl == "quiz_resposta.html":
        campos += [("titulo", c["titulo"], lim["titulo"][k]), ("detalhe", c["detalhe"], lim["detalhe"][k])]
    return campos


def conferir_limites(onde, tpl, c, reel):
    """Falha se algum campo do slide passa do limite de caracteres do ESPEC (seção 4)."""
    try:
        campos = _medir(tpl, c, reel)
    except fonte.ErroFonte as e:
        raise fonte.ErroFonte(f"{onde}: {e} (conteudo/ESPEC.md, seção 4)") from None
    for campo, texto, teto in campos:
        conferir_simbolos(f"{onde} ({tpl}): {campo}", texto)
        if texto and len(texto) > teto:
            raise fonte.ErroFonte(f"{onde} ({tpl}): {campo} com {len(texto)} caracteres, limite {teto} no "
                                  f"{'reel' if reel else 'feed'} (conteudo/ESPEC.md, seção 4); volta ao copywriter")


def conferir_simbolos(onde, texto):
    """Nunca travessão nem ponto/círculo como separador de palavras ou frases."""
    for simbolo, nome in PROIBIDOS.items():
        if texto and simbolo in texto:
            raise fonte.ErroFonte(f"{onde}: texto com {nome}; use vírgula, ponto, dois-pontos ou quebra de linha")


def conferir_legenda(nome, texto):
    conferir_simbolos(f"{nome}: legenda", texto)
    problemas = limites_da_legenda(texto)
    if problemas:
        raise fonte.ErroFonte(f"{nome}: " + "; ".join(problemas))
    return texto


def contexto(tpl, campos, *, reel=None, onde=None, **extra):
    """Contexto do template. Com `onde` (nome da pauta e do slide), confere os limites do ESPEC."""
    c = {**OPCIONAIS.get(tpl, {}), **campos, **extra}
    if onde is not None:
        conferir_limites(onde, tpl, c, bool(reel))
    return c
