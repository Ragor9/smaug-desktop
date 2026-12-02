# Marca do Smaug

Um dragão vermelho dorme com a pata apoiada na tampa de um baú dourado. A asa alta marca o perfil e a cauda contorna o tesouro por baixo. O espaço entre o focinho e a ponta da cauda mantém a silhueta aberta. Dragão, baú e palavra têm caminhos vetoriais separados.

## Aplicação

- `simbolo.svg` traz o dragão em Brasa (#E0533F) e o baú em Tesouro (#D4A23A) sobre um quadrado Covil (#0F0D0C). Esse fundo preserva o contraste do favicon em abas claras e escuras.
- `logo.svg` usa Brasa no dragão e Tesouro no baú e na palavra, com fundo transparente para aplicação sobre Covil. Em superfícies claras, use `logo-claro.svg`, com vermelho #B3261E e dourado #8A5F0A.
- `simbolo-mono.svg` e `logo-mono.svg` herdam a cor de texto por meio de `currentColor` quando inseridos diretamente no HTML.

## Tipografia

A palavra Smaug usa Bitter SemiBold (peso 600), dos autores do projeto Bitter, sob a SIL Open Font License 1.1. Os contornos foram extraídos com opentype.js do arquivo `bitter-latin-600-normal.woff` distribuído por Fontsource. [Projeto e licença da fonte](https://github.com/solmatas/BitterPro)

## Exportação dos ícones

Todos os tamanhos foram renderizados diretamente de `simbolo.svg` com Sharp. Para repetir uma exportação, execute o trecho abaixo com Node.js e Sharp instalado, a partir desta pasta. O parâmetro de densidade ajusta a resolução do desenho vetorial de 64 unidades antes da rasterização.

```js
const sharp = require('sharp');

async function exportar(tamanho, arquivo) {
  await sharp('simbolo.svg', { density: 72 * tamanho / 64 })
    .flatten({ background: '#0F0D0C' })
    .png()
    .toFile(arquivo);
}
```

Os favicons PNG medem 16 e 32 px. O ICO reúne essas duas renderizações e uma terceira de 48 px como entradas PNG. O ícone Apple mede 180 px e o ícone de atalho mede 512 px. Todos têm fundo Covil opaco.

## Tesouros do rodapé

O monte esquerdo (501 × 226) reúne um cálice inclinado, um colar com pingente verde, pedras soltas e pilhas de moedas. No monte direito (506 × 297), uma coroa tombada com uma pedra vermelha se apoia entre as moedas. As duas silhuetas descem em direção ao centro da tela e têm base reta rente ao rodapé.

Os arquivos `tesouro-esquerda.svg` e `tesouro-direita.svg` têm fundo transparente e cores chapadas da paleta. A mesma arte atende aos dois temas. A prévia foi conferida com 35% de opacidade sobre Covil e sobre o fundo claro (#FAF6EF). A opacidade fica a cargo da integração.

## Baú da tela de login

O arquivo `icone-bau.svg` representa um baú medieval fechado, visto levemente de três quartos. Duas cintas de ferro acompanham a tampa abaulada, cantoneiras protegem a base e uma fechadura dourada ocupa o centro da frente. O desenho tem fundo transparente e foi conferido a 80 e 96 px sobre os fundos Covil e claro.

## Ícones da interface

A pasta `icones/` reúne a arte final da interface, no mesmo traço do baú (contorno Covil de 3 unidades, formas chapadas, `viewBox` 96 × 96, fundo transparente). Quem integra é `ferramentas/icones_smaug.py`.

- `icone-espaco.svg`: moeda de ouro com o dragão guardando o baú, no lugar do quadrado roxo de "Meu espaço". É idêntica a `moeda-ouro.svg`.
- `moeda-ouro.svg`, `moeda-brasa.svg`, `moeda-esmeralda.svg`, `moeda-rubi.svg`, `moeda-safira.svg`, `moeda-prata.svg`: as seis cores dos cofres na barra lateral (14 px).
- `icone-cofre-padrao.svg`: baú fechado visto de frente, ícone padrão da lista de cofres.
- `vigia-passkey.svg` e `vigia-2fa.svg`: marcas d'água da Torre de vigia (chave de acesso e autenticação de dois fatores).
- `nas.svg` e `pfsense.svg`: armazenamento e firewall em ouro e pedra, no lugar dos ícones verde-menta e azul-claro.
