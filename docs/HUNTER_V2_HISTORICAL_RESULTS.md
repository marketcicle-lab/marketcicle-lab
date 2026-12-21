# Hunter V2 — resultados históricos

## Separação das esteiras

- hunter-v2-historico.html apresenta backtests históricos dos 75 candidatos.
- data/hunter-v2/historical-results.json é o manifesto público exclusivo dos resultados históricos.
- schema/hunter-v2-historical.schema.json define o contrato histórico.
- tools/validate_hunter_v2_historical.py valida o manifesto, unicidade de candidatos e reconciliação dos totais mensais.
- hunter-v2.html e data/hunter-v2/publication.json continuam sendo exclusivamente a esteira OOS/WALK_FORWARD_OOS com aprovação humana.

## Classificação

Todo registro histórico deve conter classification=HISTORICAL_NOT_OOS. A página não exige nem registra aprovação humana e não transforma desempenho histórico em elegibilidade OOS.

Os períodos efetivos, modelo de execução e cobertura de ticks devem ser informados individualmente. Não declarar cinco anos completos quando a cobertura real for menor; nesse caso usar HISTORICAL_MAX_AVAILABLE ou HISTORICAL_PARTIAL.

## Publicação

O manifesto começa vazio, com 75 candidatos esperados e zero resultados públicos. O Publisher de OOS não deve ler nem escrever neste arquivo. Resultados só entram depois de relatório do Strategy Tester, deals, configuração, manifesto de dados e hashes disponíveis e coerentes. A reconciliação é indicada separadamente como PASS, PENDING ou FAIL.

A seção histórica é informativa e não altera a baseline V170-R0143, os bancos locais, os parâmetros congelados, as aprovações humanas ou os gates OOS.
