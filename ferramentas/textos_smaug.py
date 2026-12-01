"""Troca "Bitwarden" por "Smaug" nos textos do app em português (gera o patch 0008).

Uso: python ferramentas/textos_smaug.py <pasta do código do Bitwarden>

Só os valores "message" de apps/desktop/src/locales/pt_BR/messages.json; chaves e descrições
ficam. Ficam com "Bitwarden" os trechos que falam da empresa ou de outro app dela (suporte,
app de celular, Bitwarden Authenticator, novidades por e-mail): ali o nome é o deles de verdade.
"""

import re
import sys
from pathlib import Path

ARQUIVO = "apps/desktop/src/locales/pt_BR/messages.json"

# Trechos que continuam dizendo Bitwarden (a empresa ou outro app dela).
MANTER = [
    "Suporte ao Cliente do Bitwarden",
    "Suporte do Bitwarden",
    "Bitwarden Authenticator",
    "aplicativo móvel do Bitwarden",
    "atualizações do Bitwarden",
    "Bitwarden Inc",
]


def trocar_mensagem(texto):
    marcas = {}
    for i, trecho in enumerate(MANTER):
        marca = f"@@MANTER{i}@@"
        if trecho in texto:
            texto = texto.replace(trecho, marca)
            marcas[marca] = trecho
    texto = texto.replace("Bitwarden", "Smaug")
    for marca, trecho in marcas.items():
        texto = texto.replace(marca, trecho)
    return texto


def main():
    p = Path(sys.argv[1]) / ARQUIVO
    with open(p, encoding="utf-8", newline="") as f:
        antes = f.read()
    depois = re.sub(
        r'("message":\s*")((?:[^"\\]|\\.)*)(")',
        lambda m: m.group(1) + trocar_mensagem(m.group(2)) + m.group(3),
        antes,
    )
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(depois)
    print("trocas:", antes.count("Bitwarden") - depois.count("Bitwarden"))


if __name__ == "__main__":
    main()
