"""Leva a marca do Smaug (pasta marca/ deste repositório) para o app de desktop.

Uso:
  python ferramentas/marca_smaug.py icones <pasta da marca>
      gera extras-smaug/ (ícone do .exe, da bandeja e da janela) a partir de icone-512.png e dos
      favicons; só Python padrão, sem biblioteca de imagem.
  python ferramentas/marca_smaug.py logos <pasta da marca> <pasta do código do Bitwarden>
      troca os SVG do logo (barra lateral, tela de entrada, símbolo) pelos do Smaug, no código;
      o diff vira o patch 0004.
"""

import re
import struct
import sys
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


# --- PNG mínimo (8 bits, RGB ou RGBA, sem entrelaçamento) -------------------------------


def ler_png(caminho):
    dados = Path(caminho).read_bytes()
    assert dados[:8] == b"\x89PNG\r\n\x1a\n", caminho
    pos, idat, info = 8, b"", None
    while pos < len(dados):
        n, tipo = struct.unpack(">I4s", dados[pos : pos + 8])
        corpo = dados[pos + 8 : pos + 8 + n]
        if tipo == b"IHDR":
            info = struct.unpack(">IIBBBBB", corpo)
        elif tipo == b"IDAT":
            idat += corpo
        pos += 12 + n
    larg, alt, prof, tipo_cor, _, _, entrel = info
    assert prof == 8 and tipo_cor in (2, 6) and entrel == 0, (caminho, info)
    canais = 4 if tipo_cor == 6 else 3
    bruto = zlib.decompress(idat)
    linha = larg * canais
    px, ant = [], bytearray(linha)
    for y in range(alt):
        f = bruto[y * (linha + 1)]
        cur = bytearray(bruto[y * (linha + 1) + 1 : (y + 1) * (linha + 1)])
        for i in range(linha):
            a = cur[i - canais] if i >= canais else 0
            b = ant[i]
            c = ant[i - canais] if i >= canais else 0
            if f == 1:
                cur[i] = (cur[i] + a) & 255
            elif f == 2:
                cur[i] = (cur[i] + b) & 255
            elif f == 3:
                cur[i] = (cur[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        px.append([tuple(cur[x * canais : x * canais + canais]) + ((255,) if canais == 3 else ()) for x in range(larg)])
        ant = cur
    return px


def gravar_png(px):
    alt, larg = len(px), len(px[0])
    bruto = b"".join(b"\x00" + bytes(c for p in linha for c in p) for linha in px)

    def bloco(tipo, corpo):
        return struct.pack(">I", len(corpo)) + tipo + corpo + struct.pack(">I", zlib.crc32(tipo + corpo))

    return (
        b"\x89PNG\r\n\x1a\n"
        + bloco(b"IHDR", struct.pack(">IIBBBBB", larg, alt, 8, 6, 0, 0, 0))
        + bloco(b"IDAT", zlib.compress(bruto, 9))
        + bloco(b"IEND", b"")
    )


def reduzir(px, t):
    """Redução por média de área (alfa pré-multiplicado, para a borda não escurecer)."""
    n = len(px)
    s = n / t
    out = []
    for y in range(t):
        y0, y1 = int(y * s), max(int(y * s) + 1, int((y + 1) * s))
        linha = []
        for x in range(t):
            x0, x1 = int(x * s), max(int(x * s) + 1, int((x + 1) * s))
            r = g = b = a = 0
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    pr, pg, pb, pa = px[yy][xx]
                    r += pr * pa
                    g += pg * pa
                    b += pb * pa
                    a += pa
            k = (y1 - y0) * (x1 - x0)
            linha.append((r // a, g // a, b // a, a // k) if a else (0, 0, 0, 0))
        out.append(linha)
    return out


def gravar_ico(entradas):
    """ICO com entradas PNG (aceito pelo Windows desde o Vista). entradas: [(lado, bytes_png)]."""
    cab = struct.pack("<HHH", 0, 1, len(entradas))
    pos = 6 + 16 * len(entradas)
    dirs, corpos = b"", b""
    for lado, png in entradas:
        dirs += struct.pack("<BBBBHHII", lado % 256, lado % 256, 0, 0, 1, 32, len(png), pos)
        corpos += png
        pos += len(png)
    return cab + dirs + corpos


def icones(marca):
    marca = Path(marca)
    grande = ler_png(marca / "icone-512.png")
    pngs = {512: (marca / "icone-512.png").read_bytes()}
    for t in (256, 128, 64, 48, 24):
        pngs[t] = gravar_png(reduzir(grande, t))
    # 16 e 32: os favicons do Codex, renderizados direto do vetor (mais nítidos que reduzir).
    pngs[16] = (marca / "favicon-16.png").read_bytes()
    pngs[32] = (marca / "favicon-32.png").read_bytes()
    ico = gravar_ico([(t, pngs[t]) for t in (16, 24, 32, 48, 64, 128, 256)])

    destino = RAIZ / "extras-smaug" / "apps" / "desktop"
    saida = {
        "resources/icon.ico": ico,  # ícone do .exe (electron-builder)
        "resources/icon.png": pngs[512],
        "src/images/icon.ico": ico,  # bandeja do Windows
        "src/images/icon.png": pngs[256],
    }
    for t in (16, 32, 64, 128, 256, 512):
        saida[f"resources/icons/{t}x{t}.png"] = pngs[t]
    for rel, dados in saida.items():
        p = destino / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(dados)
        print("gerado:", p.relative_to(RAIZ), len(dados), "bytes")


# --- Logos (SVG embutido em TypeScript) --------------------------------------------------


def svg_limpo(caminho, sem_fundo=False, titulo="Smaug"):
    s = Path(caminho).read_text(encoding="utf-8").strip()
    for proibido in ("`", "${", "<script", "<image", "foreignObject", "href="):
        assert proibido not in s, (caminho, proibido)
    if sem_fundo:
        # O símbolo traz um quadrado Covil de fundo (para o favicon); na barra lateral não.
        s, n = re.subn(r'<path fill="#0F0D0C" d="M0 0h64v64H0z"/>', "", s, count=1)
        assert n == 1, "fundo do símbolo não encontrado"
    s = re.sub(r"(<svg\b[^>]*>)", r"\1<title>%s</title>" % titulo, s, count=1)
    return s


ARQUIVO_TS = '''import {{ svg }} from "../svg";

// Smaug: arte em marca/{origem} (gerado por ferramentas/marca_smaug.py).
{decl} = svg`
  {svg}
`;
{fim}'''


def logos(marca, codigo):
    marca, codigo = Path(marca), Path(codigo)
    base = codigo / "libs/assets/src/svg/svgs"
    logo = svg_limpo(marca / "logo.svg")
    simbolo = svg_limpo(marca / "simbolo.svg", sem_fundo=True)
    arquivos = {
        "side-nav-logo.ts": ("logo.svg", "const SideNavLogo", logo, "\nexport { SideNavLogo };\n"),
        "bitwarden-logo.icon.ts": ("logo.svg", "export const BitwardenLogo", logo, ""),
        "shield.ts": ("simbolo.svg", "const BitwardenShield", simbolo, "\nexport { BitwardenShield };\n"),
        # Tela de entrada, como no cofre web: o baú no lugar do cofre azul e os tesouros nos cantos
        # de baixo (mesmos viewBox das ilustrações originais, 501×226 e 506×297).
        "vault.icon.ts": ("icone-bau.svg", "export const VaultIcon", svg_limpo(marca / "icone-bau.svg"), ""),
        "background-left-illustration.ts": (
            "tesouro-esquerda.svg",
            "export const BackgroundLeftIllustration",
            svg_limpo(marca / "tesouro-esquerda.svg", titulo="Tesouro"),
            "",
        ),
        "background-right-illustration.ts": (
            "tesouro-direita.svg",
            "export const BackgroundRightIllustration",
            svg_limpo(marca / "tesouro-direita.svg", titulo="Tesouro"),
            "",
        ),
    }
    for nome, (origem, decl, s, fim) in arquivos.items():
        p = base / nome
        assert p.exists(), p
        p.write_text(ARQUIVO_TS.format(origem=origem, decl=decl, svg=s, fim=fim), encoding="utf-8", newline="\n")
        print("logo trocado:", p.relative_to(codigo))


if __name__ == "__main__":
    if sys.argv[1] == "icones":
        icones(sys.argv[2])
    elif sys.argv[1] == "logos":
        logos(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
