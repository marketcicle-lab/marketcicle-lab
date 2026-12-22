# Hunter V2 — resultados históricos

## Escopo publicado

A seção `hunter-v2-historico.html` apresenta os **11 resultados tecnicamente válidos** da campanha histórica de 75 candidatos. O conjunto é parcial: 23 tentativas foram tecnicamente inválidas e 41 não foram concluídas devido à incompatibilidade do cache de ticks no ambiente MT5.

Classificações preservadas dos 11 resultados válidos:
- `DESEMPENHO_HISTORICO_CONSISTENTE`: 1
- `DESEMPENHO_HISTORICO_INSTAVEL`: 2
- `REPROVACAO_PELOS_LIMITES_ATUAIS`: 8

Essas classificações são avaliações históricas. Não significam aprovação operacional nem aprovação OOS.

## Cobertura

- Ativo: XAUUSD
- Timeframe: M15
- Corretora: HantecMarketsMU-MT5
- MT5 build: 6410
- Janela efetiva: 2022-02-01 a 2026-12-18
- Cobertura disponível: 59 meses, 202202 a 202612
- Qualidade reportada nos 11 relatórios válidos: 99% de ticks reais (291.043.041 ticks; 115.470 barras)

A janela **não corresponde a cinco anos completos**. Não havia cache de ticks reais para 2021-12-21 a 2022-01-31, e o dia parcial 2026-12-21 foi excluído. 2022 e 2026 aparecem como anos parciais nos resultados anuais.

## Resultado mensal e anual

`data/hunter-v2/historical-results.json` contém os totais por candidato, 406 linhas mensais e 37 linhas anuais. O validador confere:
- totais mensais contra os totais de cada candidato;
- totais anuais contra os meses correspondentes;
- operações e lucro/prejuízo bruto anuais;
- dias positivos e taxa de acerto diária;
- unicidade de candidatos, meses e anos;
- hashes e estado de reconciliação.

Os meses sem linha no CSV de origem não são convertidos em lucro zero. Profit Factor anual é obtido do lucro e perda brutos do respectivo ano; não é média dos PFs mensais.

## Evidências e limites da exportação

O ZIP de revisão foi verificado: SHA-256 `42d40fe33a2156fe731e82f91a59349fe4b82e0480037d92357ab5891a8e12a0`. Os 65 arquivos do `INDEX.csv` conferiram; 56 arquivos presentes no ZIP também corresponderam ao `HASHES_SHA256.txt` da campanha. O SQLite passou em `PRAGMA integrity_check`.

Os hashes de `inputs.json`, relatório do Tester, deals, eventos, métricas, resultado, `tester.ini` e manifesto de cobertura são publicados como referências de integridade. Os arquivos brutos de deals, ticks, banco e relatórios completos permanecem privados. O pacote de revisão não contém hashes MQ5/EX5; esses campos ficam nulos e não são substituídos pelos hashes da baseline.

O campo `reconciliation_status=PASS` reflete os campos de reconciliação armazenados no SQLite da campanha (diferença líquida zero e contagem de operações correspondente). Não implica que os CSVs privados de deals ou os ticks tenham sido publicados.

## Separação das esteiras

- `data/hunter-v2/historical-results.json`: somente resultados históricos classificados como `HISTORICAL_NOT_OOS`.
- `hunter-v2.html` e `data/hunter-v2/publication.json`: permanecem exclusivamente na esteira OOS/WALK_FORWARD_OOS com aprovação humana.
- O Publisher OOS não lê nem escreve no manifesto histórico.

A página histórica não cria aprovações, não altera a baseline V170-R0143 e não altera bancos locais, parâmetros congelados ou gates OOS.