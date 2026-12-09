# Avaritia x360 — port para ConsoleCraft

Projeto de conversão do Avaritia Forge 1.16.5 para o formato nativo aceito pelo ConsoleCraft Mod Loader.

## Estado real

- [x] Repositório preparado.
- [x] Release de teste identificada: `Avaritia-1.16.5-4.0.5-universal.jar`.
- [x] Pipeline de análise criado em `.github/workflows/analyze-avaritia.yml`.
- [x] Script de inspeção e extração criado em `tools/analyze_avaritia.py`.
- [ ] Inventário real de itens/blocos/receitas extraído do JAR.
- [ ] Conteúdo convertido para `GAME:\\mods\\avaritia\\mod.json`.
- [ ] Implementações nativas para mecânicas Java (Extreme Crafting, Compressor, Singularities e Infinity).
- [ ] Teste no Xbox 360.

## Como executar a análise

Abra **Actions → Analyze Avaritia JAR → Run workflow**. O workflow baixa a release fixada, verifica o SHA-256, inspeciona o JAR e publica o artefato `avaritia-analysis` com:
- `avaritia-report.md` e `avaritia-report.json`;
- `avaritia-source-assets.zip` com JSONs, texturas e recursos extraídos.

O pipeline não instala o JAR Forge no console e não declara um port concluído. A conversão final depende do inventário extraído e da implementação das mecânicas que não podem ser representadas apenas por dados.

## Fonte de entrada

Release: https://github.com/davizim140/avaritiax360/releases/tag/Teste

Arquivo: `Avaritia-1.16.5-4.0.5-universal.jar`

SHA-256 esperado: `600738683adf602fffcdbc213fbacc1d1a02db2800191d63803bd29fb3b5cada`
