# Smaug — app de desktop

Um cofre de senhas no estilo do 1Password, com o tema do **Smaug**: o dragão que guarda o
tesouro. É o app de desktop oficial do **Bitwarden** (Windows) com mudanças **só de interface**,
para usar com um servidor próprio ([Vaultwarden](https://github.com/dani-garcia/vaultwarden)).
Projeto pessoal.

## Créditos

> **O visual estilo 1Password é trabalho do João — [Jhonzw/bitwarden-1password-style](https://github.com/Jhonzw/bitwarden-1password-style).**
> Este repositório parte do patch dele, sem alterar nada, e põe o tema do Smaug por cima. O
> layout em painéis, os cofres com ícone e cor, o seletor de novo item, os ícones por tecnologia,
> o leitor de notas e a Torre de vigia (saúde das senhas) são dele. Obrigado, João!

- Código-base: [`bitwarden/clients`](https://github.com/bitwarden/clients), tag `desktop-v2026.10.4`.
- Ícones dos cofres (vindos do João): Twemoji (CC BY 4.0), Simple Icons, Devicon e Bootstrap Icons;
  licenças em `extras/apps/desktop/src/images/cofre/`.
- Fontes da interface (vindas do João): Fraunces e Outfit, SIL Open Font License 1.1.
- Palavra "Smaug" do logo: Bitter SemiBold (SIL OFL 1.1), convertida em curvas; ver
  [`marca/README.md`](marca/README.md).

## Como é montado

O código do Bitwarden **não** fica copiado aqui. A compilação baixa a tag oficial, confere o
commit e aplica, em ordem:

| Peça | O que faz | Origem |
|---|---|---|
| `patches/0001-joao-visual-1password.patch` | o visual estilo 1Password, como o João publicou | João |
| `patches/0002-joao-retoques-fora-do-patch.patch` | dois retoques que estão na pasta `client/` dele mas não no patch | João |
| `extras/` | 24 arquivos que o patch dele não carrega (fontes, ícones, licenças) | João |
| `patches/0003-smaug-paleta.patch` | cinzas viram pedra quente, azul vira o dourado do tesouro | `ferramentas/tema_smaug.py` |
| `patches/0004-smaug-logo.patch` | logo do Smaug na barra lateral e na entrada, baú no lugar do cofre azul, tesouros nos cantos | `ferramentas/marca_smaug.py` |
| `extras-smaug/` | ícone do `.exe`, da janela e da bandeja | `ferramentas/marca_smaug.py` |
| `patches/0005-smaug-nome.patch` | o app se chama Smaug e tem identidade própria no Windows | manual |
| `patches/0006-smaug-tela-de-entrada.patch` | religa as ilustrações de fundo da entrada (os tesouros) | manual |
| `patches/0007-smaug-servidor-padrao.patch` | servidor já configurado, se a compilação receber um | manual |
| `patches/0008-smaug-textos.patch` | "Bitwarden" vira "Smaug" nos textos em português | `ferramentas/textos_smaug.py` |
| `patches/0009-smaug-icones.patch` + `extras-smaug/.../images/cofre/` | moeda do "Meu espaço", seis moedas nos cofres, baú padrão, Torre de vigia e ícones de NAS e pfSense no tema | `ferramentas/icones_smaug.py` |

Conferido: código oficial + `0001` + `0002` + `extras/` reproduz exatamente os arquivos de
código do `client/` do João (mesmo hash Git). Partir do código oficial, e não da pasta dele,
mantém o `.npmrc` oficial, que barra pacotes recém-publicados.

O que **não** muda: criptografia, login, sincronização e servidor são os do Bitwarden. Nenhuma
dependência nova (`package-lock.json` oficial). "Cofre" no app é uma **pasta** do Bitwarden com
nome, ícone e cor, não uma nova barreira de segurança.

A arte do Smaug fica em [`marca/`](marca/). Os patches `0003`, `0004`, `0008`, `0009` e o `extras-smaug/`
são gerados pelos scripts de `ferramentas/` (só Python padrão): para mudar, altere o script ou a
arte e gere de novo.

## Compilar

No GitHub: **Actions → Compilar desktop → Run workflow**. Uns 25 minutos numa máquina Windows do
GitHub; sai o artefato `Smaug-Portable-<versão>.exe` com o `.sha256`. Nada para instalar no PC.

**Servidor já configurado (opcional):** crie o **segredo** de repositório `SMAUG_SERVIDOR`
(Settings → Secrets and variables → Actions → Secrets) com o endereço, por exemplo
`https://cofre.exemplo.com`. Como segredo, ele sai mascarado nos logs. Sem ele, o app pede o
servidor na tela de entrada.

Atenção: em repositório **público**, os artefatos podem ser baixados por qualquer pessoa. Para não
publicar o endereço do seu servidor dentro do `.exe`, compile num repositório **privado** que
chama este workflow:

```yaml
# .github/workflows/compilar.yml no seu repositório privado
name: Compilar Smaug
on: workflow_dispatch
jobs:
  smaug:
    uses: Ragor9/smaug-desktop/.github/workflows/compilar-desktop.yml@main
    with:
      repositorio: Ragor9/smaug-desktop
    secrets:
      SMAUG_SERVIDOR: ${{ secrets.SMAUG_SERVIDOR }}
```

## Usar

- App **portable**: não instala. Guarde o `.exe` numa pasta só dele; os dados ficam numa pasta
  `bitwarden-appdata` criada ao lado.
- Confira o SHA-256 antes de abrir: `Get-FileHash .\Smaug.exe -Algorithm SHA256`.
- Sem assinatura digital: o Windows avisa na primeira vez ("Mais informações" → "Executar assim
  mesmo").
- Sem atualização automática: versão nova do Bitwarden = ajustar a tag e os patches e compilar de
  novo.
- Testado no Windows x64.

## Licença

GPL-3.0 ([`LICENSE`](LICENSE)), como o `bitwarden/clients` e o trabalho do João. Partes sob a
Bitwarden License (`bitwarden_license/`) não são usadas: a compilação é a `oss`.

"Bitwarden" e "1Password" são marcas dos seus donos; nenhum código ou arte do 1Password é usado.
"Smaug" é um nome da obra de J.R.R. Tolkien, usado aqui num projeto pessoal e sem fins comerciais.
Projeto sem vínculo com a Bitwarden Inc., a AgileBits ou a Middle-earth Enterprises.
