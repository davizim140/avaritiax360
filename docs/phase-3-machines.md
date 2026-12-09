# Fase 3 — especificação nativa das máquinas

Este documento transforma a análise do JAR em requisitos implementáveis para o ConsoleCraft. **Não é código de máquina executável**: a API de blocos interativos, inventário, tick e persistência do ConsoleCraft não foi fornecida. Portanto, nenhum nome de callback ou método do motor é presumido.

## 1. Neutron Collector

### Evidência encontrada
- Avaritia 4.0.5 possui a classe `CollectorTile`.
- O coletor referencia `neutron_pile` e uma velocidade de coleta configurável.
- A velocidade padrão foi confirmada como 1; o limite original é `7111 / speed` chamadas de `work()`.
- O bloco tem associação própria a tile/entity e menu/tela no Forge original.

### Comportamento que o port deve reproduzir
1. Cada bloco colocado mantém estado próprio, separado de outros coletores.
2. O progresso avança apenas quando o mundo está ativo e a máquina está carregada.
3. A velocidade deve ser configurável; não fixar um número sem recuperar o valor padrão do código original.
4. Ao completar um ciclo, adicionar exatamente uma unidade de `avaritia:neutron_pile` ao inventário de saída.
5. Se a saída estiver cheia, pausar o progresso sem apagar itens nem duplicar produção.
6. Salvar progresso e inventário ao descarregar/recarregar o mundo.
7. Quebrar a máquina deve tratar os itens armazenados de forma consistente com os blocos-container do jogo.

### Estado mínimo persistente proposto
```json
{
  "machine": "avaritia:neutron_collector",
  "progress": 0,
  "progress_max": "SOURCE_DEFAULT_REQUIRED",
  "output": [],
  "schema": 1
}
```

O marcador `SOURCE_DEFAULT_REQUIRED` é intencional: o valor numérico original ainda precisa ser confirmado no bytecode/código, não adivinhado.

## 2. Neutronium Compressor

### Evidência encontrada
- Avaritia 4.0.5 possui `CompressorTile` e um sistema próprio `CompressorRecipe`.
- O bloco possui menu/tela dedicados.
- No handler principal, o slot 1 é a entrada consumida e o slot 0 é usado como saída do resultado.
- O estado `cost`, `input` (item retido) e `ejecting` é salvo em NBT pelo tile. Não tratar o campo de interface `progress` como um temporizador persistente sem evidência adicional.
- Não é correto tratar o compressor como uma fornalha: o tipo de receita e as regras de processamento são próprios.

### Comportamento que o port deve reproduzir
1. Ler ingredientes do inventário de entrada.
2. Encontrar uma receita do tipo compressor registrada para a versão do mod.
3. Verificar se o inventário de saída comporta o resultado antes de consumir ingredientes.
4. Processar usando progresso persistente.
5. Consumir ingredientes uma única vez, somente quando o processamento concluir com saída garantida.
6. Pausar se não houver receita, se faltar ingrediente ou se a saída estiver cheia.
7. Preservar entrada, saída e progresso após salvar/recarregar.
8. Não converter receitas Extreme Crafting em receitas de compressor.

### Estado mínimo persistente proposto
```json
{
  "machine": "avaritia:neutronium_compressor",
  "cost": 0,
  "progress": 0,
  "recipe_id": null,
  "retained_input": null,
  "ejecting": false,
  "input_slot": [],
  "output_slot": [],
  "schema": 2
}
```

## 3. Requisitos comuns de segurança

- Operações de inventário devem ser atômicas: ou consome e entrega o resultado, ou não altera os ingredientes.
- Limitar quantidades por slot e validar IDs desconhecidos.
- Impedir duplicação ao salvar durante o último tick do processamento.
- Não compartilhar estado entre duas máquinas colocadas em coordenadas diferentes.
- Se a API do loader não oferecer persistência por bloco, não simular persistência em memória e anunciar como funcional.

## 4. O que falta para transformar a especificação em código

| Dependência do ConsoleCraft | Por que é necessária |
|---|---|
| Registro de blocos interativos | Detectar colocação, quebra e interação |
| Inventário por bloco/slot | Guardar entrada e saída |
| Tick ou atualização por bloco | Consumir unidades e tentar concluir receitas |
| Persistência NBT/JSON equivalente | Manter progresso e itens após reiniciar |
| UI/container ou menu nativo | Exibir e permitir mover itens |
| API de registro de receitas customizadas | Registrar as receitas específicas do compressor |

Sem documentação ou exemplos dessas APIs, escrever chamadas concretas seria inventar uma interface e produzir código que não compila.

## 5. Testes de aceitação no Xbox 360

### Collector
- [ ] Colocar dois coletores e confirmar progresso independente.
- [ ] Aguardar um ciclo e confirmar uma unidade de neutron pile.
- [ ] Encher a saída e confirmar pausa sem perda/duplicação.
- [ ] Salvar, sair e voltar; confirmar que progresso e saída persistem.

### Compressor
- [ ] Inserir uma combinação válida retirada das receitas originais do compressor.
- [ ] Confirmar que o resultado aparece quando o custo exigido é acumulado, sem presumir um tempo mínimo de fabricação.
- [ ] Encher a saída e confirmar que ingredientes não são consumidos.
- [ ] Salvar com custo parcial e confirmar restauração de `cost`, item retido e modo de ejeção sem duplicação.

## Estado desta fase
**ESPECIFICAÇÃO DOCUMENTADA — NÃO IMPLEMENTADA NO MOTOR.** A próxima implementação depende de uma referência real da API do ConsoleCraft (documentação, exemplo de mod com bloco interativo ou logs que mostrem os eventos disponíveis). O pacote 0.2.0 permanece sem máquinas funcionais.
