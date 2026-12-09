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
- A classe `Config` define a opção `Settings / Neutron Collector Ticks / speed`
  com valor padrão **1**, mínimo **1** e máximo **2.147.483.647**.
- Portanto, na configuração padrão, o limite é 7.111 chamadas de trabalho.
  A documentação embutida no bytecode descreve 1 speed como 355,55 segundos
  (assumindo 20 ticks por segundo) e 2 como aproximadamente metade.
- Ao atingir o limite, insere uma unidade de `neutron_pile`, se o slot estiver
  vazio ou contiver o mesmo item e tiver menos de 64 unidades.
- O progresso é zerado após a tentativa de produção e o tile é marcado como
  alterado.
- `canWork()` permite trabalhar quando o slot está vazio ou contém menos de
  64 unidades.

## Compressor — `CompressorTile` e `CompressorRecipe`

- O tile usa `CompressorRecipe` e o tipo de receita customizado registrado
  como `ModTypes.compres`.
- A receita contém um único `Ingredient`, um `ItemStack` de saída, um custo
  inteiro e um sinalizador `calc`.
- A correspondência da receita testa o slot 0 do handler contra esse único
  ingrediente.
- `getCost()` retorna o custo armazenado; quando `calc=true`, passa o valor
  por `Compat.balanceCost(int)`. A fórmula confirmada no bytecode é
  `max(0, custo + modificador) * max(0, multiplicador)`. Sem mods de integração
  e com as opções adicionais em zero, os padrões são `modificador=0` e
  `multiplicador=1`, portanto o custo permanece igual ao valor da receita.
  Mods opcionais podem somar modificadores e multiplicadores; por exemplo,
  Botania soma 50 ao modificador, AE2 soma 200, Mekanism soma 501, Draconic
  Evolution soma 300 e 1 ao multiplicador. Torcherino soma 2 ao multiplicador;
  outros mods têm ajustes próprios. A configuração também soma `modifier` e
  `multiplier` definidos pelo usuário antes de aplicar o limite mínimo zero.
- O tile tem dois slots principais no handler: entrada e saída. Mantém também
  um handler de um slot usado para testar a receita com o item retido.
- Mantém estado de custo (`cost`), progresso (`progress`), item de entrada
  retido (`input`) e modo de ejeção (`ejecting`).
- O estado `cost`, `input` e `ejecting` é serializado em NBT com essas
  chaves e restaurado ao carregar.
- A receita é procurada no RecipeManager usando o tipo customizado e um
  inventário construído a partir do handler interno.
- No lado servidor, o compressor retém a identidade do item processado e
  consome unidades da entrada enquanto o custo acumulado for menor que o custo
  exigido pela receita. Cada unidade consumida acrescenta 1 ao custo e zera o
  progresso.
- Quando o custo exigido foi acumulado, o progresso aumenta em 1 por chamada
  de `work()`; o resultado da receita é combinado com o slot de saída.
- Se a combinação for aceita, o resultado é colocado/adicionado na saída, o
  progresso é zerado e o custo é reduzido pelo custo da receita. O item retido
  é limpo quando o custo chega a zero.
- Com ejeção ativada e custo restante, o tile tenta transferir o item retido
  para o handler auxiliar. O custo é reduzido pela quantidade efetivamente
  transferida; quando zera, limpa o item retido e desativa a ejeção.
- O handler customizado usa limite padrão de pilha 64, permite limites por slot,
  validação configurável e slots marcados como saída. Slots de saída bloqueiam
  inserção normal e permitem extração; slots não marcados como saída bloqueiam
  extração normal.

**Limites da análise:** o bytecode de `CompressorTile.work()` incrementa
`progress` apenas como estado publicado para a interface; não há comparação
com um tempo-alvo antes de tentar a saída. A taxa real depende da frequência
com que o motor chama `work()`. Os valores efetivos de custo de cada receita dependem dos dados de receita e,
quando `calc=true`, de `Compat.balanceCost`; a fórmula está documentada acima.
Não assumir que
um JSON comum do catálogo do port equivale a uma `CompressorRecipe` registrada
no Forge.

## Consequência para o port ConsoleCraft

O port atual continua sendo a base de catálogo/conversão de dados. A
implementação das máquinas exige uma adaptação explícita às APIs nativas do
ConsoleCraft. Sem documentação ou exemplo dessas APIs, não é seguro inventar
callbacks, persistência, inventários ou interação de bloco. O modelo Python de
referência é apenas uma especificação/teste abstrato, não código executável no
jogo.
