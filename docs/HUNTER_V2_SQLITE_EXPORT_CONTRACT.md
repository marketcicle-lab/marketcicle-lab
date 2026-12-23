# Hunter V2 — Contrato de integração SQLite com o Publisher

## Objetivo

O Publisher local não deve depender dos nomes físicos das tabelas internas do Hunter. O Hunter/Reconciliador expõe uma view de integração versionada; o exportador Python lê essa view em modo somente leitura e gera `publisher_queue.json`.

## View v1

Nome padrão: `v_hunter_v2_publisher_queue`.

Colunas obrigatórias:
- `contract_version`: INTEGER, valor 1.
- `candidate_id`: identificador único do candidato.
- `status`: estado autoritativo de aprovação.
- `record_json`: registro que segue o contrato público Hunter V2.
- `artifact_paths_json`: caminhos relativos aos artefatos locais de evidência.

Coluna opcional:
- `experiment_authorization_json`: aprovação humana específica para regras experimentais.

Uma linha por candidato. A view é uma interface interna local e pode conservar os identificadores técnicos originais para localizar artefatos; esses identificadores nunca são publicados diretamente. A view deve sintetizar os dados de campaigns, candidates, runs, tester reports, deals, artifacts, approvals e relatórios de gates, segundo o schema real que for auditado no Hunter.

## Regras do exportador

1. Abre SQLite por URI `mode=ro`, ativa `PRAGMA query_only=ON` e estabelece snapshot de leitura.
2. Executa `PRAGMA quick_check(1)`.
3. Inspeciona metadados da view e exige `contract_version=1`.
4. Lê o conteúdo somente de linhas `APPROVED`; estados diferentes são contados, mas seus JSONs não são carregados. O timeframe efetivo obrigatório é `M5` e o modelo do Tester é `4`.
5. Exige JSON válido, candidate_id único e correspondência entre o ID da view e o ID do registro.
6. Exige os dez artefatos locais e caminhos relativos que permaneçam dentro da raiz de evidências.
7. Reutiliza a validação completa do Publisher: aprovação humana, OOS/WF-OOS, ticks reais 100%, capital USD 10.000, métricas, hashes, reconciliação, compatibilidade e neutralidade da instrumentação.
8. Se qualquer linha `APPROVED` falhar, não gera fila parcial.
9. Escreve somente `candidates[]` em `publisher_queue.json`; auditoria técnica permanece local. Na passagem da shortlist OOS, resolve o candidato real pelo `source_run_ids`, sem expor o ID interno no arquivo público.

## Limite de implementação

O schema relacional SQLite de produção não está descrito neste contrato. Não inferir tabelas/colunas nem criar DDL às cegas. Primeiro executar a inspeção somente leitura; depois implementar a view no data layer do Hunter com os nomes e joins que a inspeção confirmar.

O Publisher não cria nem altera tabelas, views, triggers ou migrations. Se a view não existir, a exportação é bloqueada e a mensagem orienta a completar a integração no Hunter.

## Uso local

```powershell
python -m hunter_v2_publisher.sqlite_exporter inspect --db "C:\CAMINHO\hunter_v2.sqlite3"
python -m hunter_v2_publisher.sqlite_exporter export --db "C:\CAMINHO\hunter_v2.sqlite3" --evidence-root "C:\EVIDENCIAS" --output "publisher_queue.json"
python -m hunter_v2_publisher.publisher prepare --queue "publisher_queue.json" --evidence-root "C:\EVIDENCIAS"
```

A publicação no GitHub continua sendo etapa separada e abre PR em rascunho. Nunca faz merge automático.
