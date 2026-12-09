# Avaritia x360 — port para ConsoleCraft

Projeto de conversão do Avaritia Forge 1.16.5 para ConsoleCraft Mod Loader.

## Estado real

- [x] JAR de origem fixado e validado por SHA-256.
- [x] Baseline ConsoleCraft: 21 itens, 5 blocos e 15 receitas convencionais geradas.
- [x] Catálogo fiel das 15 receitas Extreme Crafting sem dependências externas.
- [x] Workflow GitHub Actions gera o pacote `avaritia-consolecraft-0.2.0.zip`.
- [x] Teste do ZIP e validação dos JSONs no CI.
- [ ] Suporte 9x9 implementado no motor do ConsoleCraft.
- [ ] Neutronium Compressor funcional.
- [ ] Habilidades Infinity e projétil Endest Pearl implementados.
- [ ] Teste de jogabilidade da versão 0.2.0 no Xbox 360.

## Pacote 0.2.0

O pacote mantém o mod nativo em `mod.json` e inclui:
- `experimental/extreme_recipes.json`: 15 receitas originais, com padrões e ingredientes preservados;
- `PORT-REPORT.json`: contagens e limitações conhecidas;
- texturas e receitas convencionais.

**Importante:** o ConsoleCraft fase 1 documenta apenas receitas convencionais 3x3 e de fornalha. O catálogo Extreme fica separado e marcado como `DATA_ONLY_NOT_REGISTERED`; não é uma bancada funcional e não deve ser confundido com receitas já carregadas no jogo. O motor precisa de suporte a grade 9x9, tela, consumo de itens e entrega do resultado. O compressor e as habilidades também exigem código nativo.

## Build

GitHub → Actions → **Analyze Avaritia JAR**. O workflow baixa o JAR de origem, verifica o SHA-256 e gera o artefato `avaritia-consolecraft-0.2.0`.

## Fonte

Release: https://github.com/davizim140/avaritiax360/releases/tag/Teste

Arquivo: `Avaritia-1.16.5-4.0.5-universal.jar`

SHA-256: `600738683adf602fffcdbc213fbacc1d1a02db2800191d63803bd29fb3b5cada`
