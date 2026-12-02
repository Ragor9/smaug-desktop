# Smaug (app de desktop) — orientação para agentes

Fonte da verdade para qualquer agente (Claude, Codex) que trabalhe neste repositório.

## O que é

App de desktop do Smaug: código oficial do Bitwarden (baixado na compilação) com patches de
interface. O visual estilo 1Password é do João (`Jhonzw/bitwarden-1password-style`); o crédito a
ele fica no topo do README.

## Regras

- Escrever em **português do Brasil**, explicando em linguagem simples.
- **Repositório público.** Nenhum segredo, nenhum dado pessoal, nenhum endereço de servidor real:
  o servidor padrão entra só na compilação, pelo **segredo** `SMAUG_SERVIDOR` (mascarado nos
  logs; variável ou entrada aparecem no log).
- **Só interface.** Não mexer em criptografia, login, sincronização, autopreenchimento nem nas
  chamadas de rede do Bitwarden. Nenhuma chamada de rede nova, nenhuma dependência nova
  (`package-lock.json` oficial intocado), nenhum `innerHTML` com conteúdo do cofre. Única
  exceção: o `0007` fixa o servidor padrão pela API oficial `setEnvironment`, o mesmo que a tela
  de escolher servidor faz.
- O código oficial **não** é copiado para cá: mudanças entram como patch numerado em `patches/`
  (aplicados em ordem de nome) e arquivos binários em `extras/` e `extras-smaug/`, no caminho do
  código oficial.
- `0001`, `0002` e `extras/` são do João: não editar.
- `0003`, `0004`, `0008`, `0009` e `extras-smaug/` são **gerados** pelos scripts de `ferramentas/` a
  partir de `marca/`: mudar o script ou a arte e gerar de novo, em vez de editar o patch à mão.
  O `0009` sai de `ferramentas/icones_smaug.py` (arte final em `marca/icones/`): rodar sobre o
  código oficial com `0001` a `0008` e os extras aplicados, e o `git diff` vira o patch. Os SVG que
  trocam arquivos do João (`nas.svg`, `pfsense.svg`) vão por `extras-smaug/`, que o workflow
  copia por último.
- Ao trocar a versão do Bitwarden: atualizar `BITWARDEN_TAG` **e** `BITWARDEN_COMMIT` no workflow
  e conferir que todos os patches aplicam em ordem.
- Actions presas por commit (SHA), não por tag.
- Commit e push ao concluir trabalho material. Nunca `--force`.
