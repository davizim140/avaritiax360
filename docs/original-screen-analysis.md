# Reconstrução das telas originais

Fonte: bytecode das classes do JAR Avaritia 1.16.5, extraído no workflow #32 (commit `9251fe2`).

## Identificadores e dimensões

A classe base `BaseContainerScreen.baseLoc(nome)` monta o recurso como
`avaritia:textures/gui/<nome>.png`.

| Tela | Recurso | Dimensão da tela |
|---|---|---:|
| CompressorScreen | `compressor_gui.png` | 176×166 |
| CollectorScreen | `collector_gui.png` | 176×166 |
| ExtremeTableScreen | `extreme_gui.png` | 238×256 |

A classe base mantém uma textura estática compartilhada e desenha títulos e rótulos. A tela do compressor também consulta os dados sincronizados do container: custo atual no índice 0 e custo requerido no índice 2. O valor é apresentado como `atual / requerido`, com rótulos de entrada, saída e progresso. O percentual exibido é texto de UI; não deve ser confundido com um cronômetro de produção.

As telas individuais delegam a renderização principal à classe base; elas definem a textura e as dimensões. Isso indica que a maior parte da interface é compartilhada e dirigida pelo tipo de container.

## O que a extração automatizada precisa entregar

O script de análise deve:
- extrair as classes `BaseContainerScreen`, `CompressorScreen`, `CollectorScreen` e `ExtremeTableScreen`;
- procurar texturas em qualquer caminho do JAR que contenha `textures/gui/`, não apenas em um prefixo fixo;
- preservar a lista de caminhos originais e os PNGs no artefato da CI.

Se o JAR não tiver os três PNGs nos caminhos esperados, a lista de extração mostrará isso; não vamos criar substitutos e chamá-los de texturas originais.

## Plano de adaptação para ConsoleCraft

- Compressor e Collector: telas compactas de 176×166, com inventário do jogador e elementos específicos da máquina.
- Extreme Crafting: tela alta de 238×256, necessária para acomodar a matriz 9×9 e a saída.
- O desenho pode ser reproduzido com sprites/atlas se o loader oferecer renderização de tela. Interação, slots, sincronização e persistência precisam de suporte funcional no loader; PNG sozinho não fornece essas capacidades.

## Limite atual

Esta análise reconstrói recursos e parâmetros da implementação Forge original. Ainda não existe confirmação de API equivalente no ConsoleCraft, portanto nenhuma dessas telas está implementada ou testada no Xbox 360.
