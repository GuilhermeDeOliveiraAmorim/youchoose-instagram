"""Redator: pede à Claude API uma abertura nova para a legenda, e só a abertura.

O resto da legenda (fatos, números, fonte, hashtags) não passa pelo modelo. A abertura nova precisa passar
nas travas abaixo; qualquer falha (sem chave, rede, resposta ruim) devolve a legenda original. A chave vem
só do ambiente (ANTHROPIC_API_KEY) e nunca é registrada.
"""
import os
import re

from .pautas.conteudo import PROIBIDOS

MODELO = "claude-sonnet-5-5"
LIMITE_ABERTURA = 90

REGRAS = (
    "Você escreve a primeira linha da legenda de um post de Instagram sobre filmes, em português do Brasil, "
    "tom curto, direto e curioso. Responda só com a linha, sem aspas. Regras: no máximo 90 caracteres; "
    "nunca use travessão, ponto central ou bolinha; não use hashtag, emoji nem link; não invente fato, ano, "
    "número, nome de filme, pessoa ou citação; não diga qual é a resposta de um quiz; mantenha o sentido da "
    "linha original (pergunta continua pergunta)."
)


def _numeros(texto):
    return re.findall(r"\d+", texto)


def valida(abertura, original):
    """Motivo da recusa da abertura, ou None se passa nas travas."""
    if not abertura or "\n" in abertura:
        return "vazia ou com mais de uma linha"
    if len(abertura) > LIMITE_ABERTURA:
        return "passa de 90 caracteres"
    if any(s in abertura for s in PROIBIDOS):
        return "símbolo proibido"
    if re.search(r"#|https?:|www\.|@", abertura):
        return "hashtag, link ou menção"
    if any(n not in _numeros(original) for n in _numeros(abertura)):
        return "número que não está no texto original"
    if re.search(r"[\U0001F000-\U0001FAFF☀-➿]", abertura):
        return "emoji"
    if original.rstrip().endswith("?") and not abertura.rstrip().endswith("?"):
        return "perdeu a pergunta"
    return None


def melhorar(legenda, cliente=None, log=print):
    """A legenda com a abertura reescrita, ou a original se não der."""
    if not legenda:
        return legenda
    if cliente is None:
        chave = os.environ.get("ANTHROPIC_API_KEY")
        if not chave:
            return legenda
        try:
            import anthropic
            cliente = anthropic.Anthropic(api_key=chave)
        except Exception as e:  # noqa: BLE001  (biblioteca ausente ou chave recusada: segue sem redator)
            log(f"  redator indisponível ({type(e).__name__}); legenda original mantida")
            return legenda
    abertura, _, resto = legenda.partition("\n")
    try:
        resp = cliente.messages.create(
            model=MODELO, max_tokens=120, system=REGRAS,
            messages=[{"role": "user", "content": f"Linha original: {abertura}\n\nLegenda inteira, só de contexto:\n{legenda}"}],
        )
        nova = resp.content[0].text.strip()
    except Exception as e:  # noqa: BLE001  (qualquer falha da API mantém a legenda original)
        log(f"  redator falhou ({type(e).__name__}); legenda original mantida")
        return legenda
    motivo = valida(nova, abertura)
    if motivo:
        log(f"  abertura do redator recusada ({motivo}); legenda original mantida")
        return legenda
    return nova + "\n" + resto
