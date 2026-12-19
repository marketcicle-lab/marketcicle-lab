# Marketcicle — Terminal Analítico de Backtests

Dashboard público e estático para consulta dos resultados de backtests aprovados.

## Hospedagem
- Repositório público: `marketcicle-lab/marketcicle-lab`
- Branch: `main`
- Publicação esperada: GitHub Pages a partir de `/(root)`
- Sem GitHub Actions, sem workflows, sem banco de dados e sem processamento hospedado.

## Arquivos
- `index.html`: interface do terminal analítico.
- `data/backtests.json`: resultados públicos aprovados.
- `schema/backtests.schema.json`: estrutura de dados.

## Atualização
A interface carrega `data/backtests.json` em tempo de execução. Para atualizar os resultados, substitua somente o JSON após a análise e aprovação fora do GitHub.

## Segurança
Este repositório é público. Nunca enviar para cá fontes MQ5/EX5, presets SET, journals completos, dados de conta, credenciais ou resultados ainda não aprovados.