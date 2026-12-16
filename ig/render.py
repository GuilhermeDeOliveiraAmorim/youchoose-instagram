"""Renderiza slides HTML (Jinja2) em JPEG com o Chrome headless.

Feed: 1080x1350 (4:5). Vertical (stories e reels): 1080x1920 (9:16), com o conteúdo
dentro da área segura (config.FAIXA_TOPO e config.FAIXA_BASE).
"""
import html as htmllib
import json
import re
import subprocess
import tempfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from PIL import Image

from . import config, fonte, formato

_env = Environment(loader=FileSystemLoader(config.TEMPLATES), undefined=StrictUndefined, autoescape=True)
_env.filters.update(num=formato.num)
_env.globals.update(DOMINIO=config.DOMINIO, PERFIL=config.PERFIL,
                    FONTES=(config.TEMPLATES / "fontes").as_uri())


class Estouro(fonte.ErroFonte):
    """O conteúdo do slide passou da área útil: a geração falha em vez de publicar texto cortado."""


# Medida feita no próprio Chrome, depois de carregar as fontes: o fundo do conteúdo de .corpo tem de ficar
# pelo menos data-folga px acima do fio do rodapé (ou da chamada), e nenhum bloco pode transbordar.
MEDIR = """<script>
document.fonts.ready.then(() => {
  const corpo = document.querySelector('.corpo');
  const c = corpo.getBoundingClientRect(), folga = parseFloat(corpo.dataset.folga || 0);
  const nome = el => el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).trim().split(/\\s+/).join('.') : '');
  let fundo = c.top, ultimo = null; const erros = [];
  for (const el of corpo.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    // Oculto (quadro de reel antes da revelação) não aparece; o quadro em que ele aparece é medido à parte.
    if ((!r.width && !r.height) || getComputedStyle(el).visibility === 'hidden') continue;
    if (r.bottom > fundo) { fundo = r.bottom; ultimo = el; }
    if (r.right > c.right + 1 || r.left < c.left - 1) erros.push(nome(el) + ' passa da lateral');
    // Bloco que transborda a própria altura sobrepõe o vizinho. Entrelinha menor que 1 deixa a letra passar
    // uns px da caixa: só conta acima de 0,3 da maior fonte dentro do bloco. Corte de propósito
    // (overflow hidden, reticências) não conta.
    const s = getComputedStyle(el);
    if (s.display === 'inline' || s.position === 'absolute' || s.overflowY !== 'visible' || !el.clientHeight) continue;
    let fonte = parseFloat(s.fontSize);
    for (const d of el.querySelectorAll('*')) fonte = Math.max(fonte, parseFloat(getComputedStyle(d).fontSize));
    if (el.scrollHeight - el.clientHeight > Math.max(4, 0.3 * fonte))
      erros.push(nome(el) + ' transborda (' + el.scrollHeight + ' px em ' + el.clientHeight + ')');
  }
  const sobra = Math.round(c.bottom - fundo);
  if (sobra < folga) erros.push((sobra < 0 ? 'o conteúdo passa ' + (-sobra) + ' px do fio do rodapé'
                                         : 'o conteúdo termina ' + sobra + ' px antes do fio do rodapé')
                                + ', mínimo ' + folga + ' antes (' + nome(ultimo) + ')');
  document.body.dataset.medida = JSON.stringify({erros: erros, sobra: sobra, altura: Math.round(c.height),
                                                 vazio: Math.round(100 * sobra / c.height)});
});
</script>"""


def medida(dom):
    """Lê o resultado do MEDIR no DOM devolvido pelo Chrome."""
    m = re.search(r'data-medida="([^"]*)"', dom)
    if not m:
        raise Estouro("o Chrome não devolveu a medida do slide")
    return json.loads(htmllib.unescape(m.group(1)))


def tamanho(vertical=False):
    return (config.LARGURA, config.ALTURA_VERTICAL if vertical else config.ALTURA)


def html(template, vertical=False, reel=False, **ctx):
    vertical = vertical or reel
    w, h = tamanho(vertical)
    tela = {"largura": w, "altura": h, "vertical": vertical,
            "faixa_topo": config.FAIXA_TOPO if vertical else 0, "faixa_base": config.FAIXA_BASE if vertical else 0,
            "faixa_direita": config.FAIXA_DIREITA_REEL if reel else 0}
    ctx.setdefault("pagina", None)
    ctx.setdefault("paginas", None)
    ctx.setdefault("chamada", None)
    return _env.get_template(template).render(tela=tela, **ctx)


def slide(template, destino: Path, vertical=False, reel=False, estrito=True, **ctx):
    """Grava o JPEG. Com estouro, falha (Estouro); com estrito=False, só avisa."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    w, h = tamanho(vertical or reel)
    with tempfile.TemporaryDirectory() as tmp:
        pagina = Path(tmp) / "slide.html"
        png = Path(tmp) / "slide.png"
        pagina.write_text(html(template, vertical, reel, **ctx).replace("</body>", MEDIR + "\n</body>"), encoding="utf-8")
        dom = subprocess.run([
            config.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
            "--force-device-scale-factor=1", f"--window-size={w},{h}",
            "--virtual-time-budget=4000", "--allow-file-access-from-files",
            f"--screenshot={png}", "--dump-dom", pagina.as_uri(),
        ], check=True, capture_output=True, text=True).stdout
        img = Image.open(png).convert("RGB")
        if img.size != (w, h):
            img = img.crop((0, 0, w, h))
        img.save(destino, "JPEG", quality=92, optimize=True, progressive=True)
    # A imagem fica gravada para conferir o estouro; o gerar.py apaga a pasta do post quando falha.
    m = medida(dom)
    if m["erros"]:
        msg = f"{destino.name} ({template}): " + "; ".join(m["erros"])
        if estrito:
            raise Estouro(msg)
        print(f"  aviso de estouro: {msg}")
    return destino
