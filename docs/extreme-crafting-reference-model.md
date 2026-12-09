# Extreme Crafting — modelo de referência 9×9

## Escopo

`tools/extreme_crafting_reference_model.py` implementa um matcher offline para testar as regras de uma receita shaped em uma grade 9×9. Não registra receitas no ConsoleCraft, não abre interface e não consome itens em jogo.

## Regras modeladas

- Grade deve ter exatamente 9 linhas e 9 colunas.
- Padrões compactos são preservados; durante o matching, linhas são preenchidas à direita até a largura máxima.
- O padrão pode ocupar qualquer posição válida dentro da grade 9×9.
- O matcher aceita orientação original e espelhamento horizontal.
- Espaços vazios dentro do padrão precisam corresponder a slots vazios.
- Todos os slots fora da área ocupada pelo padrão também precisam estar vazios.
- Ingredientes podem ser ID de item, lista de IDs alternativos ou tag expandida pelo chamador.
- Símbolos sem entrada correspondente em `key`, grade inválida e padrões fora de 1–9 células/linhas são rejeitados.

## Por que é separado do runtime

O catálogo de 15 receitas continua em `experimental/extreme_recipes.json` com estado `DATA_ONLY_NOT_REGISTERED`. Este matcher permite validar a semântica de alinhamento e ingredientes em testes Python, mas a implementação jogável ainda precisa de API nativa para 81 slots, inventário persistente, consumo/entrega atômicos, registro de receitas e tela.

## Testes

`tests/test_extreme_crafting_reference_model.py` cobre alinhamento nos cantos e no centro, espelhamento, tags, alternativas, espaços vazios, itens excedentes e entradas inválidas.
