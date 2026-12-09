# Reconstrução das telas originais

Fonte: bytecode e recursos do JAR Avaritia 1.16.5, extraídos no GitHub Actions.

## Texturas originais recuperadas

A classe base `BaseContainerScreen.baseLoc(nome)` monta o recurso como
`avaritia:textures/gui/<nome>.png`.

| Tela | Arquivo recuperado | Dimensão real do PNG | Área da tela |
|---|---|---:|---:|
| CompressorScreen | `compressor_gui.png` | 256×256 | 176×166 |
| CollectorScreen | `collector_gui.png` | 176×166 | 176×166 |
| ExtremeTableScreen | `extreme_gui.png` | 256×256 | 238×256 |

Os três arquivos foram extraídos do JAR original para `output/gui-assets/assets/avaritia/textures/gui/`. O artefato de CI preserva os PNGs originais, sem redesenhá-los. Os tamanhos acima foram lidos dos cabeçalhos PNG; no compressor e na Extreme Table, a área de tela é menor que a textura de origem.

## O que a tela desenha

- Compressor: fundo com entrada, ícone de processamento, saída, inventário do jogador e espaços para dados de custo/progresso. A tela consulta custo atual no índice 0 e custo requerido no índice 2 do array sincronizado. O custo aparece como `atual / requerido`.
- Collector: fundo com um slot central de saída e inventário do jogador.
- Extreme Crafting: fundo com matriz 9×9, seta e saída, além do inventário do jogador.

A classe base desenha títulos e rótulos compartilhados. As classes individuais definem a textura e as dimensões e delegam a renderização comum.

## Caminhos no artefato

```text
gui-assets/
└── assets/avaritia/textures/gui/
    ├── collector_gui.png
    ├── compressor_gui.png
    ├── extreme_gui.png
    └── GUI-ASSET-LIST.txt
```

## Plano de adaptação para ConsoleCraft

- Reutilizar os três PNGs originais como referência visual, se o loader aceitar texturas para UI.
- Compressor e Collector usam área compacta de 176×166; Extreme Crafting usa 238×256.
- A matriz 9×9 exige 81 slots reais e cálculo/consumo correto da receita.
- Interação, slots, sincronização e persistência precisam de suporte funcional no loader; PNG sozinho não fornece essas capacidades.

## Limite atual

As texturas e classes originais foram extraídas com sucesso, mas ainda não existe confirmação de API equivalente no ConsoleCraft. Os PNGs são recursos originais de referência, não menus implementados nem testados no Xbox 360.
