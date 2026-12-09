# Extreme Crafting — modelo de referência 9×9

## Escopo

`tools/extreme_crafting_reference_model.py` implementa um matcher offline e um planejador de transação para uma fabricação por vez. Não registra receitas no ConsoleCraft, não abre interface e não altera inventários do jogo.

## Correspondência de receita

- Grade deve ter exatamente 9 linhas e 9 colunas.
- Padrões compactos são preservados; durante o matching, linhas são preenchidas à direita até a largura máxima.
- O padrão pode ocupar qualquer posição válida dentro da grade 9×9.
- O matcher aceita orientação original e espelhamento horizontal.
- Espaços vazios dentro do padrão e todos os slots fora da área ocupada precisam estar vazios.
- Ingredientes podem ser ID de item, lista de IDs alternativos ou tag expandida pelo chamador.
- A função `find_extreme_shaped_match` informa linha, coluna e se o padrão foi espelhado.

## Transação de fabricação de referência

`craft_extreme_shaped_once` cria uma cópia dos inventários e retorna o novo estado apenas quando toda a operação pode ser concluída:
1. Confirma grade e contagens 9×9 coerentes.
2. Encontra uma correspondência exata.
3. Confirma que o resultado cabe na pilha de saída, inclusive quando já existe uma pilha do mesmo item.
4. Consome uma unidade de cada célula ocupada pelo padrão.
5. Limpa células cuja contagem chegou a zero e acrescenta o resultado.

Se não houver receita, se a saída tiver outro item ou se houver overflow, retorna `None` e não altera os dados de entrada. A função não muta os argumentos originais.

## Transferência rápida (shift-click)

A função `quick_move_stack` modela a transferência de uma pilha entre dois conjuntos de slots: primeiro completa pilhas existentes do mesmo item e depois ocupa slots vazios, respeitando o limite por pilha. Permite transferência parcial quando o destino fica cheio, retorna `None` quando nada pode ser movido e trabalha em cópias dos arrays. O chamador só deve descontar a origem quando confirmar o plano retornado.

O helper é genérico: ainda não decide o sentido do shift-click, quais faixas representam os 81 slots da bancada ou os 36 slots do jogador, nem executa a transação no servidor do jogo.

## Roteamento da Extreme Table

`quick_move_extreme_table_stack` aplica um roteamento de referência entre os grupos de slots confirmados no container original: jogador (36) → bancada (81); bancada (81) → jogador (36); saída → jogador (36). A função valida os tamanhos dos grupos e só devolve cópias atualizadas quando há espaço. A ordem usada é determinística (mescla pilhas compatíveis antes de ocupar slots vazios), mas não é apresentada como reprodução exata do algoritmo shift-click do Forge: a documentação extraída confirma a existência da transferência rápida, não a ordem interna completa.

## Limites importantes

O modelo representa uma única fabricação e uma saída de uma pilha com capacidade configurável (64 por padrão). Ainda não integra os slots reais da bancada e do jogador, não implementa a lógica de direção/roteamento do container, sincronização multiplayer, salvamento do mundo, bloqueios concorrentes ou transação nativa no Xbox. Isso precisa ser adaptado às APIs reais do ConsoleCraft antes de ser considerado jogável.

O catálogo de 15 receitas continua em `experimental/extreme_recipes.json` com estado `DATA_ONLY_NOT_REGISTERED`. Este modelo testa semântica offline; não ativa essas receitas no loader.

## Testes

`tests/test_extreme_crafting_reference_model.py` cobre alinhamento, espelhamento, tags, alternativas, espaços vazios, itens excedentes, consumo de uma unidade por célula, merge de saída, overflow, saída incompatível, ausência de receita, não-mutação dos dados originais e transferência rápida com pilhas existentes, slots vazios, destino cheio e movimentação parcial.


## Retirada repetida do resultado (shift-craft)

`shift_craft_extreme_shaped` simula a retirada repetida do resultado para o inventário do jogador. Em cada ciclo, exige uma receita válida e espaço para entregar a pilha completa do resultado; só então consome um item de cada célula ocupada e registra a entrega. Para quando os ingredientes acabam, a próxima pilha não cabe ou o limite defensivo de ciclos é atingido. O estado inicial nunca é mutado e o retorno contém a quantidade de fabricações, a grade restante e o inventário atualizado do jogador.

Essa é uma política transacional offline. Não comprova a semântica exata do clique do Forge, nem implementa sincronização, eventos de container ou execução no ConsoleCraft/Xbox.


## Persistência da bancada 9×9

As funções `snapshot_extreme_table` e `restore_extreme_table` criam e validam um snapshot JSON com versão de esquema, dimensões fixas 9×9, IDs dos itens e contagens por slot. A restauração rejeita versões desconhecidas, dimensões incorretas, contagens negativas e divergências entre slot vazio e contagem zero. O snapshot é independente dos arrays de entrada.

Isso define um contrato de dados para futura adaptação ao salvamento do ConsoleCraft. Não grava arquivos de mundo nem implementa NBT, banco interno, callbacks de load/save ou compatibilidade com saves reais do Xbox.
