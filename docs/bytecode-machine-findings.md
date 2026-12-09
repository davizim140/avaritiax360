# Avaritia 1.16.5 — achados do bytecode das máquinas

Fonte analisada: `Avaritia-1.16.5-4.0.5-universal.jar`, SHA-256
`600738683adf602fffcdbc213fbacc1d1a02db2800191d63803bd29fb3b5cada`.

Este documento registra fatos observáveis no bytecode Java desassemblado com
`javap`. Eles descrevem a implementação Forge original; não provam que o
ConsoleCraft tenha APIs equivalentes nem que as máquinas já funcionem no port.

## Coletor de nêutrons — `CollectorTile`

- O resultado produzido é o item registrado como `neutron_pile`.
- O tile tem um inventário de um slot, configurado como slot de saída.
- O slot não aceita inserção externa (validador retorna `false`).
- O trabalho ocorre no lado servidor.
- Enquanto pode trabalhar, o progresso é incrementado em 1 por chamada de
  `work()`.
- O limite de produção é `PRODUCTION_TICKS`, inicializado como
  `7111 / Config.SPEED_NEUTRON_COLLECTOR.get()` usando divisão inteira.
- Ao atingir o limite, insere uma unidade de `neutron_pile`, se o slot estiver
  vazio ou contiver o mesmo item e tiver menos de 64 unidades.
- O progresso é zerado após a tentativa de produção e o tile é marcado como
  alterado.
- `canWork()` permite trabalhar quando o slot está vazio ou contém menos de
  64 unidades.

**Ainda falta confirmar:** valor padrão e limites de
`SPEED_NEUTRON_COLLECTOR` na classe de configuração; frequência efetiva no
jogo depende desse valor e da frequência com que o motor chama `work()`.

## Compressor — `CompressorTile`

- O tile usa a classe `CompressorRecipe` e o tipo de receita registrado em
  `ModTypes.compres`.
- Mantém estado de custo (`cost`), progresso (`progress`), item de entrada
  retido (`input`) e modo de ejeção (`ejecting`).
- O estado `cost`, `input` e `ejecting` é serializado em NBT com essas
  chaves e restaurado ao carregar.
- A receita é procurada no RecipeManager usando o tipo customizado e um
  inventário construído a partir do handler interno.
- A lógica consome itens de entrada para acumular custo, incrementa progresso
  quando o custo exigido pela receita foi atingido, obtém o resultado da
  receita e tenta combiná-lo com a saída.
- Quando a saída aceita o resultado, o progresso é zerado e o custo é reduzido
  pelo custo da receita; o item de entrada retido é limpo quando o custo chega
  a zero.
- A ejeção é uma etapa separada: transfere o item retido para o handler de
  saída e reduz o custo pela quantidade efetivamente transferida.

**Ainda falta confirmar:** implementação completa de `CompressorRecipe`,
regras exatas de combinação/validação do inventário, valores de custo das
receitas e comportamento visual/UI. Não assumir que uma receita do catálogo
JSON do port equivale a uma `CompressorRecipe` registrada no Forge.

## Consequência para o port ConsoleCraft

O port atual continua sendo a base de catálogo/conversão de dados. A
implementação das máquinas exige uma adaptação explícita às APIs nativas do
ConsoleCraft. Sem documentação ou exemplo dessas APIs, não é seguro inventar
callbacks, persistência, inventários ou interação de bloco. O modelo Python de
referência é apenas uma especificação/teste abstrato, não código executável no
jogo.
