# Marketcicle Lab — Hunter V2 Data Contract

## Objetivo

Esta pasta é o ponto público de recepção dos resultados **aprovados** do Hunter V2. O MT5 e o Hunter executam localmente; o GitHub Pages apenas apresenta o JSON publicado.

## Arquivos

- `data/hunter-v2/publication.json`: publicação pública atual.
- `schema/hunter-v2-publication.schema.json`: contrato JSON Schema 2020-12.
- `hunter-v2.html`: página de consulta do Hunter V2.
- `tools/validate_hunter_v2_publication.py`: validador local/CI.
- `.github/workflows/validate-hunter-v2-publication.yml`: valida pull requests e alterações do contrato.

## Estados

- `awaiting_approved_results`: estrutura preparada; nenhum resultado publicado.
- `published`: contém somente candidatos com aprovação humana.

Não publicar resultados de estudo observacional, contrafactuais, candidatos pendentes ou reprovados.

## Requisitos para cada resultado público

1. Aprovação humana identificada.
2. Partição temporal OOS ou Walk-forward OOS.
3. MT5 Strategy Tester com `Every tick based on real ticks`.
4. Cobertura de ticks reais de 100%.
5. Capital inicial de US$ 10.000 e moeda USD.
6. Reconciliação aprovada entre relatório do Tester e negócios.
7. Taxa de acerto diária superior a 50%.
8. Drawdown diário máximo de até 3%.
9. Drawdown máximo de equity de até 6%.
10. Hashes da EA, configuração, relatório e negócios.

O contrato identifica a baseline operacional V170-R0143 pela fonte SHA-256
`3c9f7e370cc8e0af66e0e7acd387be59ad81bc0ef234f5fd6c509d9e989d198d`
e pelo EX5 SHA-256
`c7d08f383125c5b5679d7c74c9e26571056ae39c2b34b962e63eda86811bfbe0`.

## Métricas

- `daily_win_rate_pct`: dias positivos / dias com pelo menos uma operação encerrada.
- `max_daily_drawdown_pct`: maior drawdown intradiário apurado a partir da série de equity.
- `max_equity_drawdown_pct`: drawdown máximo da curva de equity.
- `recovery_factor`: valor obtido do relatório MT5; não estimar quando ausente.
- `monthly_results`: lucro líquido mensal e dias positivos/operados. O capital não é reiniciado no início do mês.

## Publicação

O Publisher local deverá:

1. Selecionar apenas resultados aprovados.
2. Remover caminhos locais, contas, credenciais, logs e dados sensíveis.
3. Gerar o JSON e validar com o schema.
4. Criar uma branch de publicação e abrir Pull Request.
5. Aguardar revisão humana antes do merge em `main`.

O fluxo não publica automaticamente a partir de um backtest concluído. O workflow de GitHub Actions valida apenas a estrutura e os critérios de publicação; ele não executa backtests nem calcula desempenho.

## Compatibilidade com o painel existente

O contrato Hunter V2 é separado do legado:
- Não substituir `data/backtests.json`.
- Não substituir `data/official_ea_summary.json`.
- Não alterar os schemas legados.
- A página inicial ganha apenas um link para `hunter-v2.html`.

O JSON inicial contém uma lista vazia intencional. Não há métricas fictícias ou dados de demonstração.
