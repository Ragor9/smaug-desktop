"""Leva a família de ícones do Smaug (marca/icones/) para o app de desktop (gera o patch 0009).

Uso: python ferramentas/icones_smaug.py <pasta marca/icones> <pasta do código do Bitwarden>

A pasta do código precisa estar com 0001 a 0008 e os extras já aplicados; o diff contra esse
estado vira o patch 0009. Além do código, o script grava em extras-smaug/ os SVG finais, que o
workflow copia por último e por isso trocam os arquivos do João que têm o mesmo nome.

O que muda (só interface; nada de cofre, criptografia, login, sincronização ou rede):
- "Meu espaço": a moeda de ouro (icone-espaco.svg) no lugar do quadrado roxo com o cofre-forte;
- cofres: seis moedas no lugar das seis cores lilás/azul/turquesa da barra lateral, mantendo a
  posição (slot) de cada cofre; as 24 cores do catálogo de ícones de cofre viram a moeda de
  tom mais próximo (tabela impressa ao rodar);
- ícone padrão da lista de cofres e baú da tela de entrada: o baú fechado de frente
  (vault-icons/vault.svg e vault.icon.ts);
- Torre de vigia: chave de acesso e relógio de areia no lugar dos glifos, e o tom roxo vira tesouro;
- armazenamento (novo ícone "NAS") e firewall (pfSense) em ouro e pedra.
"""

import colorsys
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
IMAGENS = "apps/desktop/src/images/cofre"

MOEDAS = ["ouro", "brasa", "esmeralda", "rubi", "safira", "prata"]

# SVG da marca -> caminho em images/cofre/ (relativo a apps/desktop/src/images/cofre/).
COPIAS = {
    "icone-espaco.svg": "icone-espaco.svg",
    "icone-cofre-padrao.svg": "vault-icons/vault.svg",  # troca o ícone padrão do cofre (criado pelo 0001)
    "vigia-passkey.svg": "vigia-passkey.svg",
    "vigia-2fa.svg": "vigia-2fa.svg",
    "nas.svg": "nas.svg",  # troca o do João (verde-menta)
    "pfsense.svg": "pfsense.svg",  # troca o do João (azul-claro)
    **{f"moeda-{m}.svg": f"moeda-{m}.svg" for m in MOEDAS},
}

# Slots antigos, na ordem em que o app os usa, e a moeda que ficou com cada um.
# Barra lateral, cofres de organização (:nth-child 6n+1 ... 6n): lilás, azul-gelo, violeta,
# turquesa, âmbar, rosa.
SLOTS_ORGANIZACAO = ["prata", "safira", "brasa", "esmeralda", "ouro", "rubi"]
# Barra lateral, coleções (hash do id, 6 posições): lilás, turquesa, âmbar, azul, rosa, verde.
SLOTS_COLECAO = ["prata", "esmeralda", "ouro", "safira", "rubi", "brasa"]

# Âncoras de matiz (graus) para levar as 24 cores do catálogo à moeda mais próxima.
ANCORAS = {"rubi": 345, "brasa": 12, "ouro": 42, "esmeralda": 148, "safira": 210}


NL = chr(10)


def svg_conferido(caminho):
    s = Path(caminho).read_text(encoding="utf-8")
    for proibido in ("<script", "<image", "foreignObject", "href=", "<style", "javascript:", "@import"):
        assert proibido not in s, (caminho, proibido)
    assert 'viewBox="0 0 96 96"' in s, (caminho, "viewBox")
    return s


def cor_da_moeda(pasta, moeda):
    """Cor da face da moeda: o segundo <path fill=...> do SVG (o primeiro é a borda)."""
    s = svg_conferido(Path(pasta) / f"moeda-{moeda}.svg")
    return re.findall(r'<path fill="(#[0-9A-Fa-f]{6})"', s)[1].lower()


def moeda_proxima(hexa):
    r, g, b = (int(hexa[i : i + 2], 16) / 255 for i in (1, 3, 5))
    h, _, s = colorsys.rgb_to_hls(r, g, b)
    if s < 0.22:
        return "prata"
    graus = h * 360
    if 240 <= graus < 320:  # violetas não têm moeda quente: ficam na prata (cinza-pedra), os azuis na safira
        return "prata"
    return min(ANCORAS, key=lambda m: min(abs(graus - ANCORAS[m]), 360 - abs(graus - ANCORAS[m])))


def editar(codigo, rel, trocas):
    """trocas: [(antigo, novo, quantas vezes aparece)]. Preserva o fim de linha do arquivo."""
    p = Path(codigo) / rel
    texto = p.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in texto else "\n"
    for antigo, novo, vezes in trocas:
        a, n = antigo.replace("\n", eol), novo.replace("\n", eol)
        achou = texto.count(a)
        assert achou == vezes, (rel, antigo[:70], achou)
        texto = texto.replace(a, n)
    p.write_bytes(texto.encode("utf-8"))
    print("editado:", rel)


def main(pasta, codigo):
    pasta, codigo = Path(pasta), Path(codigo)
    cor = {m: cor_da_moeda(pasta, m) for m in MOEDAS}

    # --- SVG finais para extras-smaug/ ---------------------------------------------------
    for origem, destino in COPIAS.items():
        s = svg_conferido(pasta / origem)
        p = RAIZ / "extras-smaug" / IMAGENS / destino
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(s.strip().encode("utf-8") + b"\n")
        print("gerado: extras-smaug/%s/%s" % (IMAGENS, destino))

    url = lambda m: 'url("../images/cofre/moeda-%s.svg")' % m

    # --- Meu espaço: moeda no lugar do quadrado roxo --------------------------------------
    editar(codigo, "apps/desktop/src/vault/app/vault-v3/vault-filter/vault-filter.component.html", [
        ('<span class="cofre-space-avatar"><i class="bwi bwi-vault" aria-hidden="true"></i></span>',
         '<img class="cofre-space-coin" src="images/cofre/icone-espaco.svg" alt="" aria-hidden="true">', 1),
        ('<app-collection-filter [style.--cofre-vault-accent]="vaultColor(collection.node.id)" ',
         '<app-collection-filter [style.--cofre-vault-accent]="vaultColor(collection.node.id)" '
         '[attr.data-moeda]="vaultCoin(collection.node.id)" ', 1),
    ])
    editar(codigo, "apps/desktop/src/scss/cofre-desktop.scss", [
        (" .cofre-space-avatar{display:grid;place-items:center;flex-shrink:0;width:26px;height:26px;"
         "border-radius:6px;background:#6e66ad;color:white;font-size:20px;}",
         " .cofre-space-coin{display:block;flex-shrink:0;width:26px;height:26px;}", 1),
    ])

    # --- Barra lateral: moedas no lugar das bolinhas coloridas ------------------------------
    cores_colecao = ", ".join('"%s"' % cor[m] for m in SLOTS_COLECAO)
    ids_colecao = ", ".join('"%s"' % m for m in SLOTS_COLECAO)
    editar(codigo, "apps/desktop/src/vault/app/vault-v3/vault-filter/vault-filter.component.ts", [
        ('''  protected vaultColor(key: string): string {
    const colors = ["#a995e8", "#57c7c0", "#e7b56b", "#78b5e8", "#dd91ae", "#99c68e"];
    let hash = 0;
    for (const letter of key || "vault") { hash = ((hash << 5) - hash + letter.charCodeAt(0)) | 0; }
    return colors[(hash >>> 0) % colors.length];
  }
''',
         '''  // Smaug: seis moedas no lugar das seis cores; a posição de cada cofre (hash do id) não muda.
  private vaultSlot(key: string): number {
    let hash = 0;
    for (const letter of key || "vault") { hash = ((hash << 5) - hash + letter.charCodeAt(0)) | 0; }
    return (hash >>> 0) % 6;
  }

  protected vaultColor(key: string): string {
    return [@@CORES@@][this.vaultSlot(key)];
  }

  protected vaultCoin(key: string): string {
    return [@@IDS@@][this.vaultSlot(key)];
  }
'''.replace("@@CORES@@", cores_colecao).replace("@@IDS@@", ids_colecao), 1),
    ])

    antigas = {2: "#d0bf9c", 3: "#c39be1", 4: "#57c7c0", 5: "#e7b56b", 6: "#dd91ae"}  # 6n+2 ... 6n
    pos = {2: "6n+2", 3: "6n+3", 4: "6n+4", 5: "6n+5", 6: "6n"}
    alvo = "[data-testid=nav-item-container] :is(i,bit-icon):not([slot=end])"
    moedas_css = (
        " /* Smaug: a bolinha vira a moeda do cofre (o glifo some; o ícone de aviso, no fim da linha, fica). */" + NL
        + " #bit-side-nav .cofre-vault-entry %s," % alvo + NL
        + " #bit-side-nav .cofre-colored-vaults app-folder-filter [data-testid=nav-item-container] :is(i,bit-icon).bwi-folder," + NL
        + " #bit-side-nav app-collection-filter %s{font-size:0!important;color:transparent!important;border-radius:0;" % alvo
        + "background-color:transparent;background-repeat:no-repeat;background-position:center;background-size:contain;"
        + "background-image:%s;>*{visibility:hidden;}}" % url("prata") + NL
    )
    for i, m in enumerate(SLOTS_ORGANIZACAO, start=1):
        moedas_css += " #bit-side-nav .cofre-vault-entry:nth-child(%s) %s{background-image:%s;}" % (
            pos.get(i, "6n+1"), alvo, url(m)) + NL
    for m in MOEDAS:
        moedas_css += " #bit-side-nav app-collection-filter[data-moeda=%s] %s{background-image:%s;}" % (m, alvo, url(m)) + NL
    trocas = [("var(--cofre-vault-accent,#a995e8)", "var(--cofre-vault-accent,%s)" % cor["prata"], 2)]
    for i, antiga in antigas.items():
        velha = "#bit-side-nav .cofre-vault-entry:nth-child(%s){--cofre-vault-accent:%s;}" % (pos[i], antiga)
        nova = "#bit-side-nav .cofre-vault-entry:nth-child(%s){--cofre-vault-accent:%s;}" % (pos[i], cor[SLOTS_ORGANIZACAO[i - 1]])
        trocas.append((velha, nova + (NL + moedas_css.rstrip(NL) if i == 6 else ""), 1))
    editar(codigo, "apps/desktop/src/scss/cofre-navigation.scss", trocas)

    # --- Cofres: as 24 cores do catálogo viram a moeda de tom mais próximo ---------------------
    p = codigo / "libs/vault/src/services/cofre-personal-vault.service.ts"
    texto = p.read_bytes().decode("utf-8")
    tabela = []
    padrao = re.compile(r'(  \["(\w+)", "[^"]+", "[^"]+", ")(#[0-9a-f]{6})("\])')
    saida = []
    for linha in texto.split("\n"):
        m = padrao.match(linha.rstrip("\r"))
        if m:
            moeda = moeda_proxima(m.group(3))
            tabela.append((m.group(2), m.group(3), moeda))
            linha = padrao.sub(lambda k: k.group(1) + cor[moeda] + k.group(4), linha, count=1)
        saida.append(linha)
    assert len(tabela) == 24, len(tabela)
    p.write_bytes("\n".join(saida).encode("utf-8"))
    print("editado: libs/vault/src/services/cofre-personal-vault.service.ts")
    print("tabela das 24 cores do catálogo -> moeda:")
    for ident, antiga, moeda in tabela:
        print("  %-12s %s -> %s (%s)" % (ident, antiga, moeda, cor[moeda]))
    editar(codigo, "apps/desktop/src/scss/cofre-details.scss", [("--vault-color: #a998e5;", "--vault-color: %s;" % cor["ouro"], 1)])

    # --- Torre de vigia ---------------------------------------------------------------------
    editar(codigo, "apps/desktop/src/app/cofre/cofre-security.component.html", [
        ('''<i [class]="'cofre-watermark bwi ' + rule.icon" aria-hidden="true"></i
          ><strong>''',
         '''@if (rule.image) {
            <img class="cofre-watermark" [src]="rule.image" alt="" aria-hidden="true" />
          } @else {
            <i [class]="'cofre-watermark bwi ' + rule.icon" aria-hidden="true"></i>
          }
          <strong>''', 1),
    ])
    editar(codigo, "apps/desktop/src/app/cofre/cofre-security.component.ts", [
        ("    icon: string;\n    description: string;\n    tone: string;\n",
         "    icon: string;\n    image?: string;\n    description: string;\n    tone: string;\n", 1),
        ('      icon: "bwi-passkey",\n', '      icon: "bwi-passkey",\n      image: "images/cofre/vigia-passkey.svg",\n', 1),
        ('      icon: "bwi-clock",\n', '      icon: "bwi-clock",\n      image: "images/cofre/vigia-2fa.svg",\n', 1),
        ('tone: "purple",', 'tone: "treasure",', 2),
    ])
    editar(codigo, "apps/desktop/src/scss/cofre-catalog.scss", [
        ('''  .cofre-watchtower-card[data-tone="purple"] {
    background: linear-gradient(150deg, #312a26, #28221f 70%);
    .cofre-watermark {
      color: #c49fea;
    }
  }
''',
         '''  .cofre-watchtower-card[data-tone="treasure"] {
    background: linear-gradient(150deg, #312a26, #28221f 70%);
    .cofre-watermark {
      color: #d4a23a;
    }
  }
  .cofre-watchtower-card img.cofre-watermark {
    width: 56px;
    height: 56px;
    opacity: 0.22;
  }
''', 1),
    ])

    # --- Tela de entrada: o baú novo (de frente) no lugar do baú em três quartos do 0004 ------------
    bau = svg_conferido(pasta / "icone-cofre-padrao.svg")
    bau = re.sub(r"\s*\n\s*", "", bau.strip())  # uma linha só, como o logo do 0004
    bau = re.sub(r"(<svg\b[^>]*>)", lambda m: m.group(1) + "<title>Smaug</title>", bau, count=1)
    assert chr(96) not in bau and "${" not in bau
    p_bau = codigo / "libs/assets/src/svg/svgs/vault.icon.ts"
    ts = p_bau.read_bytes().decode("utf-8")
    ts_novo, n = re.subn(r"<svg\b.*</svg>", lambda m: bau, ts, count=1, flags=re.S)
    assert n == 1, "svg do baú de entrada não encontrado"
    ts_novo = ts_novo.replace("marca/icone-bau.svg (gerado por ferramentas/marca_smaug.py)",
                              "marca/icones/icone-cofre-padrao.svg (gerado por ferramentas/icones_smaug.py)", 1)
    p_bau.write_bytes(ts_novo.encode("utf-8"))
    print("editado: libs/assets/src/svg/svgs/vault.icon.ts")

    # --- Armazenamento: o NAS ganha ícone próprio (o nas.svg do João existia mas nada o usava) ----
    editar(codigo, "libs/common/src/vault/icon/cofre-item-style.ts", [
        ('  { id: "westerndigital", label: "Western Digital / WD" },\n',
         '  { id: "westerndigital", label: "Western Digital / WD" },\n  { id: "nas", label: "NAS / Armazenamento" },\n', 1),
        ('      [/\\b(wd|western digital)\\b/, "westerndigital"],\n',
         '      [/\\b(wd|western digital)\\b/, "westerndigital"],\n      [/\\b(nas|synology|qnap|truenas)\\b/, "nas"],\n', 1),
    ])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
