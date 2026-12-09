# Layouts reais dos containers do Avaritia 1.16.5

Fonte: bytecode do JAR original `Avaritia-1.16.5-4.0.5-universal.jar`, SHA-256
`600738683adf602fffcdbc213fbacc1d1a02db2800191d63803bd29fb3b5cada`.
As classes foram extraídas e disassembladas no GitHub Actions. Este documento descreve
o comportamento do Forge original; não significa que o ConsoleCraft já tenha APIs equivalentes.

## Resumo dos slots

| Menu | Slots da máquina | Slots do jogador | Total |
|---|---:|---:|---:|
| Compressor | 2 reais + 2 slots visuais | 36 | 38 registrados |
| Collector | 1 real | 36 | 37 registrados |
| Extreme Table | 81 entradas + 1 saída | 36 | 118 registrados |

## Neutronium Compressor

Classe: `CompressorContainer`, herda de `BaseContainer`.

- Slot 0: inventário da máquina, posição visual (117, 35), recebe o item de entrada.
- Slot 1: inventário da máquina, posição visual (39, 35), saída. A classe interna personalizada controla a extração.
- Slots 2–37: inventário do jogador, iniciado em (8, 84), com 27 slots principais e 9 da hotbar.
- FakeSlot em (13, 35): mostra o item retido pela máquina; é somente visual e não é um slot de inventário real.
- FakeSlot em (147, 35): mostra informação dinâmica da máquina por Supplier; também não armazena itens.
- Os dados sincronizados são fornecidos por `IIntArray`.

Importante: a tela não pode implementar a receita sozinha. O tile continua responsável por consumir entradas, acumular custo, gerar saída e manter o item retido. O botão/ação de ejeção precisa validar e alterar o estado no servidor.

## Neutron Collector

Classe: `CollectorContainer`, herda de `BaseContainer`.

- Slot 0: saída da máquina, posição visual (80, 35).
- Slots 1–36: inventário do jogador, iniciado em (8, 84).
- O container sincroniza `IIntArray` com a interface.
- Não há slot de entrada no menu. A produção é executada pelo tile independentemente de o menu estar aberto.

## Extreme Crafting Table

Classe: `ExtremeTableContainer`, herda de `BaseContainer`.

- Cria uma matriz `CraftingInventory(9, 9)`: 81 entradas.
- As entradas são posicionadas em uma grade com origem (12, 8) e passo de 18 pixels em cada eixo.
- Slot de resultado: posição (210, 80).
- Inventário do jogador: 36 slots, origem (39, 174).
- Ao mudar a matriz, o container consulta o RecipeManager para o tipo de receita da Extreme Table e atualiza o inventário de resultado.
- O slot de resultado é especial; não aceita inserção normal.
- O container original possui lógica de transferência rápida (shift-click), que deve ser reproduzida sem duplicar itens.

A matriz de 81 posições é criada no próprio container, enquanto o tile guarda o inventário persistente de 81 posições e o resultado atual. Isso é uma distinção importante para a adaptação.

## Implicações para o port

1. Implementar primeiro o Compressor: dois slots reais, dois elementos visuais e inventário do jogador.
2. O Collector é mais simples: um slot de saída e dados sincronizados.
3. A Extreme Table é a mais complexa: 81 slots, cálculo de receita 9×9, saída especial e consumo correto dos ingredientes.
4. Não representar FakeSlot como slot de item real. Isso poderia permitir inserir/duplicar itens.
5. Reproduzir a regra de distância/validade do container: o original fecha/invalida quando o bloco não corresponde mais ou o jogador está além de 8 blocos (distância ao centro ao quadrado > 64).
6. A transferência rápida deve mover itens entre inventário e slots da máquina com limites e validação do servidor.

## Limite atual

O JAR original confirma a geometria e a lógica dos containers, mas não revela as APIs do ConsoleCraft. Sem API documentada ou código do loader, não é seguro escrever chamadas fictícias para abrir uma tela no Xbox 360. O pacote atual permanece um catálogo/conversão de dados; ainda não é uma implementação jogável de máquinas.
