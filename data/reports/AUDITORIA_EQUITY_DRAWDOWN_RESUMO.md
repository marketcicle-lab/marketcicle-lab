# Auditoria de equity e drawdown — resumo do relatório original

Campanha: `Marketcicle_Campanha_5M_4Ativos_20261109`.

O relatório original calculou o drawdown mark-to-market por tick, precificando cada perna aberta com `OrderCalcProfit` e somando o resultado flutuante ao saldo anterior. A curva foi medida dentro de cada segmento mensal.

## Limitação importante identificada na auditoria

O campo original `MaxEquityDD` do motor estava inflado para US100 e US30 devido à inconsistência de `SYMBOL_TRADE_TICK_VALUE_PROFIT` na Hantec. Por isso, os valores originais `max_dd_reported` desses dois ativos não devem ser usados. O painel usa exclusivamente `max_dd_audited_mtm` do `BASELINE_5M.csv`, a coluna auditada de forma independente.

## Drawdown máximo auditado do baseline

| Ativo | DD máximo no período | Pior mês |
|---|---:|---|
| XAUUSD | 5,61% | 2026-03 |
| US100 | 3,20% | 2026-02 |
| US30 | 5,98% | 2026-03 |
| EURUSD | 5,48% | 2026-03 |

O pior drawdown mensal observado foi 5,98% (US30, março de 2026), equivalente a US$ 598,04 sobre capital de abertura de US$ 10.000.

## Como interpretar o DD anual exibido

A campanha reiniciou o capital em US$ 10.000 no começo de cada mês e não carregou saldo entre segmentos. Portanto, o indicador anual nesta página é o **maior DD mensal auditado dentro do intervalo disponível de 2026 (janeiro–maio)**, e não um peak-to-trough contínuo de uma conta anual sem reset.

Relatório original na Library: `AUDITORIA_EQUITY_DRAWDOWN.md`.
SHA-256 do original: `0031819aac4a5d47968037cfb34fbe44c463d2f00dba295751c77eac8bca1131`.
