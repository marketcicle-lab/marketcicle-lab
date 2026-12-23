# Marketcicle Lab — Painel de pesquisa e validação M5

O painel público apresenta exclusivamente dados cujo timeframe efetivo está identificado como **M5**. O GitHub Pages não executa backtests; toda execução acontece localmente no MT5 Strategy Tester.

## Fluxo

1. **Execução:** painel local `http://127.0.0.1:8501/`, usando XAUUSD/M5 e Model 4 — Every tick based on real ticks.
2. **Pesquisa:** `hunter-v2-historico.html` recebe todos os resultados reais M5, sem corte por lucro, Profit Factor, acerto ou drawdown.
3. **Shortlist:** a página exporta configurações tecnicamente íntegras para novo teste OOS. O executor local resolve a configuração original pelos `source_run_ids` e confere os hashes.
4. **OOS:** `hunter-v2.html` apresenta resultados OOS/WALK_FORWARD_OOS aprovados.
5. **Ranking:** `index.html` consome exclusivamente a publicação OOS aprovada.

## Arquivos principais

- `index.html`: ranking final OOS e resumo de referência da EA M5.
- `hunter-v2-historico.html`: arquivo completo da pesquisa M5 e exportação de shortlist.
- `hunter-v2.html`: resultados OOS/WF-OOS aprovados.
- `data/hunter-v2/research-archive.json`: arquivo público de todos os runs reais M5.
- `data/hunter-v2/publication.json`: publicação OOS aprovada.
- `schema/hunter-v2-research-archive.schema.json`: contrato do arquivo completo M5.
- `schema/hunter-v2-oos-shortlist.schema.json`: contrato da shortlist de pesquisa para OOS.
- `tools/import_hunter_v2_research_archive.py`: importador de todos os resultados reais.
- `tools/validate_hunter_v2_research_archive.py`: validador do arquivo de pesquisa.
- `docs/HUNTER_V2_RESEARCH_ARCHIVE.md`: regras e integração Pesquisa → OOS → Ranking.

## Pesquisa sem bloqueio global de DD

Nas novas campanhas de pesquisa, desativar somente o bloqueio de novas entradas por DD global e o fechamento emergencial global. Manter stops individuais, SL/TP, sizing, risco por operação e controles diários. Registrar os marcos de drawdown como métricas, sem interromper o teste por DD global.

Todos os runs reais devem ser arquivados, inclusive resultados negativos e execuções inválidas/falhas. A elegibilidade para shortlist depende de M5, Model 4, cobertura real de ticks, reconciliação, hashes e prova do comportamento sem bloqueio global; não depende do lucro ou do drawdown observado.

## Segurança

O repositório é público. Não enviar fontes MQ5/EX5, arquivos SET, dados de conta, credenciais, caminhos locais, negócios brutos, ticks brutos, Journals completos ou logs privados. Os artefatos brutos permanecem no armazenamento local/privado; a publicação contém apenas métricas sanitizadas e hashes.
