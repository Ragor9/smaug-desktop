"""Aplica a paleta do Smaug sobre o visual do João (gera o patch 0003).

Uso: python ferramentas/tema_smaug.py <pasta do código do Bitwarden já com 0001, 0002 e extras>

Regras (paleta do Smaug: Covil #0f0d0c, Rocha #1a1614, Pergaminho #f2e8d8, Tesouro #d4a23a):
- cinzas (neutros ou levemente azulados) viram tons quentes; os escuros escurecem, como o
  "covil" da paleta (#262626 do João vira a "rocha", #1a1614);
- azuis de destaque viram dourado (#006fe6 vira o "tesouro", #d4a23a);
- em bloco com fundo azul de botão, texto branco vira escuro (texto sobre o dourado);
- outras cores (categorias, ícones dos cofres, verde/vermelho do medidor) ficam como estão.
"""

import colorsys
import re
import sys
from pathlib import Path

ARQUIVOS = [
    "apps/desktop/src/scss/cofre-catalog.scss",
    "apps/desktop/src/scss/cofre-desktop.scss",
    "apps/desktop/src/scss/cofre-details.scss",
    "apps/desktop/src/scss/cofre-forms.scss",
    "apps/desktop/src/scss/cofre-navigation.scss",
    "apps/desktop/src/main/window.main.ts",
]

TESOURO = "#d4a23a"
TESOURO_VIVO = "#e8be5c"
SOBRE_TESOURO = "#0f0d0c"

# Azuis do João com destino exato na paleta.
EXATOS = {
    "#006fe6": TESOURO,
    "#0077ff": TESOURO,
    "#086cdf": TESOURO,
    "#1683f7": TESOURO_VIVO,
    "#66aaff": TESOURO_VIVO,
    "#77b6ff": TESOURO_VIVO,
}
AZUIS_DE_BOTAO = ("#006fe6", "#0077ff", "#086cdf", "#1683f7")

HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def hexa(r, g, b):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in (r, g, b))


def neutro(r, g, b):
    _, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    return max(r, g, b) - min(r, g, b) < 28 or s < 0.22


def azul(r, g, b):
    h, _, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    return 195 <= h * 360 <= 235 and s >= 0.22


def cinza_quente(r, g, b):
    v = (r + g + b) / 3
    if v <= 160:
        v = v * (0.66 + 0.34 * (v / 160) ** 2)
    t = min(v / 242, 1)
    # Tom da "rocha" nos escuros, do "pergaminho" nos claros.
    fr = 1.15 + (0.99 - 1.15) * t
    fg = 0.97 + (0.95 - 0.97) * t
    fb = 0.88
    return hexa(v * fr, v * fg, v * fb)


def dourado(r, g, b):
    _, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    r2, g2, b2 = colorsys.hls_to_rgb(40 / 360, l, min(s, 0.65))
    return hexa(r2 * 255, g2 * 255, b2 * 255)


def cor(h):
    h = h.lower()
    if len(h) == 4:
        h = "#" + "".join(c * 2 for c in h[1:])
    if h in EXATOS:
        return EXATOS[h]
    r, g, b = rgb(h)
    if azul(r, g, b):
        return dourado(r, g, b)
    if neutro(r, g, b):
        return cinza_quente(r, g, b)
    return h


def texto_escuro_em_botao(texto):
    """Em blocos { } com fundo azul de botão, color:#fff vira o texto escuro do dourado."""

    def bloco(m):
        corpo = m.group(0)
        if re.search(r"background(-color)?:\s*(%s)" % "|".join(AZUIS_DE_BOTAO), corpo, re.I):
            corpo = re.sub(r"(?<![-\w])color:\s*#fff(fff)?\b", "color:@@SOBRE@@", corpo, flags=re.I)
        return corpo

    # Trecho de "{" até a próxima chave: pega também as declarações antes de um bloco aninhado.
    return re.sub(r"\{[^{}]*", bloco, texto)


def aplicar(texto):
    texto = texto_escuro_em_botao(texto)
    # Variáveis do Bitwarden em trinca: "--color-x:38 38 38" e "--color-x-rgb:38,38,38".
    texto = re.sub(r"(--[\w-]+:\s*)(\d{1,3})([ ,])(\d{1,3})\3(\d{1,3})", lambda m: _trinca(m), texto)
    texto = HEX.sub(lambda m: cor(m.group(0)), texto)
    return texto.replace("@@SOBRE@@", SOBRE_TESOURO)


def _trinca(m):
    r, g, b = int(m.group(2)), int(m.group(4)), int(m.group(5))
    r2, g2, b2 = rgb(cor(hexa(r, g, b)))
    sep = m.group(3)
    return f"{m.group(1)}{r2}{sep}{g2}{sep}{b2}"


def main():
    raiz = Path(sys.argv[1])
    for rel in ARQUIVOS:
        p = raiz / rel
        # newline="" preserva o fim de linha de cada arquivo.
        with open(p, encoding="utf-8", newline="") as f:
            antes = f.read()
        depois = aplicar(antes)
        if depois != antes:
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(depois)
            print("tema aplicado:", rel)


if __name__ == "__main__":
    main()
