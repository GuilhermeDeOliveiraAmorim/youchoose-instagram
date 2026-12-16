"""Cada pauta monta um post a partir do texto aprovado em conteudo/<pauta>.yaml.

montar(ano, None, opcoes) devolve um dict com:
  pauta, legenda, agendado_para, expira_em, origem, id e temporada (o ano, só prefixo do id na fila)
  e, conforme o formato:
  - carrossel ou imagem (padrão): slides [(template, contexto, alt_text)], feed 4:5
  - "formato": "story": slides com um item, 9:16, sem legenda (a API não aceita)
  - "formato": "reel": cenas [(template, contexto, segundos, fundir)] e capa (template, contexto), 9:16

O YouChoose não tem rodada: toda pauta tem SEM_RODADA = True e lê o texto de conteudo/<pauta>.yaml.
Pauta nova: um módulo aqui, o YAML em conteudo/ e a entrada em PAUTAS.
"""
from . import duelo, duelo_filmes, lider_lista, quiz_cena, story_duelo

PAUTAS = {
    "duelo": duelo,
    "duelo_filmes": duelo_filmes,
    "lider_lista": lider_lista,
    "quiz_cena": quiz_cena,
    "story_duelo": story_duelo,
}
