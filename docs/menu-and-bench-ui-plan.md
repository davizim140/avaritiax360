# Estratégia de menus e bancadas — Avaritia ConsoleCraft

## Objetivo

Definir como serão apresentados e operados a Extreme Crafting Table, o Neutronium Compressor e o Neutron Collector no Xbox 360. Este documento é um plano de implementação, não afirma que os menus já existam.

## O que sabemos sobre o ConsoleCraft

A documentação disponível descreve conversão de dados e registro de blocos/itens simples. Não documenta APIs para abrir telas personalizadas ao interagir com blocos, criar slots por bloco, transferir itens, atualizar indicadores em tempo real ou salvar estado de blocos-container no mundo.

Também não temos o código-fonte do ConsoleCraft nem um mod de exemplo com bloco interativo. Portanto, não vamos inventar chamadas nem empacotar uma imagem como se fosse um menu funcional.

**Descoberta no JAR original:** Avaritia registra três menus reais (`extreme_table_menu`, `collector_menu`, `compressor_menu`) usando `BaseContainer`. `ModTypes` instancia `ExtremeTableContainer`, `CollectorContainer` e `CompressorContainer`, e envia a posição do bloco pelo pacote de abertura. `BaseBlock` verifica se o tile implementa `INamedContainerProvider` e, no lado servidor, chama `NetworkHooks.openGui`. Isso confirma como o mod Forge original abre os menus; ainda não prova que o ConsoleCraft ofereça equivalentes.

## Menus planejados

### 1. Extreme Crafting Table

**Container original confirmado:** `ExtremeTableContainer`, registrado como `extreme_table_menu`.

Layout pretendido: grade de crafting 9×9, saída, inventário do jogador e, se possível, preview da receita. A bancada precisa validar a grade completa e consumir ingredientes somente quando o resultado puder ser entregue. Uma receita JSON não cria uma grade 9×9 nem abre uma tela. Sem grade customizada no loader, a bancada não pode ser reproduzida fielmente apenas com receitas convencionais.

### 2. Neutronium Compressor

**Container original confirmado:** `CompressorContainer`, registrado como `compressor_menu`.

Layout pretendido: slot de entrada, slot de saída, indicador de custo acumulado/custo necessário, item retido, controle de ejeção e inventário do jogador. O menu será somente visualização e controle. A lógica real permanece no bloco: consumir unidades, acumular custo, validar saída, produzir e salvar estado. O campo progress original não deve ser tratado como temporizador de fabricação.

### 3. Neutron Collector

**Container original confirmado:** `CollectorContainer`, registrado como `collector_menu`.

Layout pretendido: slot de saída, barra de coleta e velocidade configurada. A coleta deve continuar no mundo com a tela fechada, respeitando o ciclo confirmado de 7.111 chamadas de work() na velocidade padrão 1.

## Arquitetura de implementação

Separar em quatro partes:
1. Registro do bloco: identifica a máquina e abre o menu ao interagir.
2. Estado da máquina: entrada, saída, custo/progresso e opções persistentes por coordenada.
3. Controlador do menu: lê o estado e recebe ações válidas (mover item, ejetar, fechar).
4. Renderização: desenha grade, slots, ícones, textos e barras.

Toda ação de slot deve ser validada pelo estado do mundo; a tela não pode conceder itens nem concluir receitas por conta própria.

## Caminho de entrega por capacidade do loader

- Nível A — UI e containers nativos: implementar menus completos quando houver API real de interação, slots, atualização e persistência.
- Nível B — receitas convencionais: usar somente receitas registráveis e executáveis pela interface vanilla existente. Isso não substitui a grade 9×9 nem os menus de máquinas.
- Nível C — catálogo visual: se só houver suporte a texturas/modelos/receitas estáticas, entregar ícones e documentação visual, identificados como catálogo; não anunciar máquinas ou menus jogáveis.

## Dependências para começar o código

Precisamos localizar exemplos reais de: evento de interação com bloco; registro de tela/menu; slots e inventários; transferência entre inventário do jogador e container; atualização cliente/servidor; persistência por bloco.

Quando essas APIs forem conhecidas, usar os três containers originais como referência comportamental e implementar primeiro o Compressor (dois slots), depois Collector e por último a bancada 9×9. Essa ordem reduz os recursos simultâneos necessários para validar a integração.

## Estado atual

**Menus planejados; nenhuma tela customizada implementada.** O pacote 0.2.0 continua sendo catálogo/conversão de dados, não uma implementação jogável de máquinas. Não criar botões falsos nem declarar suporte a menus sem teste real no loader e no Xbox 360.
