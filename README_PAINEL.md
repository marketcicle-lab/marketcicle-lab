# Marketcicle — Terminal Analítico de Backtests

Dashboard público e estático para consulta dos resultados de backtests aprovados.

## Hospedagem
- Repositório público: `marketcicle-lab/marketcicle-lab`
- Branch de produção: `main`
- Publicação esperada: GitHub Pages a partir de `/(root)`
- Os backtests e a preparação dos dados são executados localmente; o GitHub Pages apenas hospeda e apresenta JSON estático.

## Painel legado
- `index.html`: terminal analítico principal.
- `data/backtests.json`: conjunto público legado.
- `data/official_ea_summary.json`: resumo histórico da EA de referência.
- `schema/backtests.schema.json`: contrato legado.

## Hunter V2
- `hunter-v2.html`: página exclusiva de resultados OOS/WALK_FORWARD_OOS aprovados do Hunter V2.
- `hunter-v2-historico.html`: área de entrada de pesquisa completa M5 (todos os runs reais, sem corte por lucro/PF/acerto/DD), além do arquivo legado M15 separado.
- `data/hunter-v2/historical-results.json`: resultados legados históricos M15 (11 registros), preservados separadamente e sem validação M5; não são consumidos pelo Publisher OOS.
- `schema/hunter-v2-historical.schema.json` e `tools/validate_hunter_v2_historical.py`: contrato e validação do conjunto histórico.
- `docs/HUNTER_V2_HISTORICAL_RESULTS.md`: regras do legado histórico M15.
- `data/hunter-v2/research-archive.json`: arquivo público de pesquisa completa M5, incluindo resultados negativos e falhas técnicas.
- `schema/hunter-v2-research-archive.schema.json`, `tools/import_hunter_v2_research_archive.py` e `tools/validate_hunter_v2_research_archive.py`: contrato, importação e validação do arquivo completo.
- `schema/hunter-v2-oos-shortlist.schema.json`: contrato da seleção exportada da pesquisa para nova campanha OOS.
- `docs/HUNTER_V2_RESEARCH_ARCHIVE.md`: fluxo Pesquisa → shortlist → novo OOS → ranking principal.
- `data/hunter-v2/publication.json`: publicação pública Hunter V2.
- `schema/hunter-v2-publication.schema.json`: contrato JSON Schema 2020-12.
- `docs/HUNTER_V2_DATA_CONTRACT.md`: regras de publicação e significado dos campos.
- `docs/HUNTER_V2_SCOPE_LOCK.md`: escopo congelado, baseline e itens que exigem autorização.
- `docs/HUNTER_V2_ARCHITECTURE.md`: componentes locais, modos do motor e fluxo de dados.
- `docs/HUNTER_V2_RESEARCH_ROADMAP.md`: sequência das esteiras nativas, observacionais e experimentais.
- `docs/HUNTER_V2_GATES_AND_STATES.md`: pré-flight, equivalência, reconciliação e estados dos candidatos.
- `tools/validate_hunter_v2_publication.py`: validação local e na CI.
- `docs/HUNTER_V2_PUBLISHER_LOCAL.md`: fluxo e segurança do Publisher local, que abre PRs com resultados aprovados.
- `docs/HUNTER_V2_SQLITE_EXPORT_CONTRACT.md`: contrato da view somente leitura que alimenta o Publisher a partir do SQLite local.
- `.github/workflows/validate-hunter-v2-publication.yml`: checagem automática em pull requests e alterações na branch principal.

## Atualização
O importador da pesquisa roda no computador local e acrescenta todos os runs reais finalizados a `data/hunter-v2/research-archive.json`, sem corte por desempenho ou drawdown. A página histórica permite baixar uma shortlist de configurações para novos testes OOS. O Publisher OOS continua separado: só resultados OOS aprovados chegam a `publication.json`, e só esses entram no ranking final.

A publicação Hunter V2 é separada do conjunto legado. Não substituir `data/backtests.json` nem `data/official_ea_summary.json` com dados Hunter.

## Segurança
Este repositório é público. Nunca enviar fontes MQ5/EX5, presets SET, journals completos, dados de conta, credenciais, caminhos locais ou resultados ainda não aprovados.
