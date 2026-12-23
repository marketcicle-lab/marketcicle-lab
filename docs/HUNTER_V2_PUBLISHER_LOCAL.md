# Hunter V2 Publisher local

## Objetivo

O Publisher é um utilitário Python executado no computador local do Marketcicle. Ele recebe uma exportação controlada da fila Hunter/Reconciliador, verifica as evidências locais e constrói o manifesto público de resultados aprovados. O GitHub recebe apenas `data/hunter-v2/publication.json` por meio de uma branch e Pull Request em rascunho.

O código do utilitário é distribuído como pacote local separado. Ele não é parte do GitHub Pages e não roda no navegador.

## Fluxo

1. Ler uma fila JSON exportada pelo Hunter/Reconciliador.
2. Ignorar registros que não estejam em `APPROVED`.
3. Para cada registro aprovado, exigir timeframe efetivo M5, aprovação humana, OOS/WF-OOS, capital USD 10.000, modelo de ticks reais com cobertura 100% e limites mínimos do contrato.
4. Recalcular SHA-256 da fonte/EX5 da variante, configuração, relatório do Tester, deals, manifesto de ticks, eventos, reconciliação, compatibilidade e neutralidade da instrumentação.
5. Validar os relatórios JSON padronizados e reconciliar as métricas reportadas com a reconciliação.
6. Resolver o candidato interno pela shortlist `source_run_ids`, validar configuração/EA contra os hashes e publicar apenas o alias M5 em `candidate_id`. Nunca publicar o identificador interno do candidato.
7. Reconstruir o resultado por uma allowlist de campos públicos. Campos desconhecidos são removidos; caminhos locais, contas, credenciais, logs e evidências brutas nunca são copiados.
7. Validar o JSON contra `schema/hunter-v2-publication.schema.json`.
8. Ler o manifesto atual da `main`, preservar resultados publicados e bloquear IDs duplicados com conteúdo diferente.
9. Criar uma branch `hunter-v2/publish-*`, alterar somente `data/hunter-v2/publication.json` e abrir um Pull Request em rascunho.
10. Aguardar CI e revisão humana. O Publisher não faz merge.

## Dois comandos

- `prepare`: valida, sanitiza e gera o JSON e a auditoria local; não usa a rede nem acessa GitHub.
- `publish`: repete as verificações, consulta o manifesto atual, usa token de ambiente e abre o PR.

A auditoria `publisher-audit.local.json` contém somente IDs/reason codes e campos locais excluídos. É arquivo de diagnóstico e não deve ser enviado ao repositório.

## Critérios obrigatórios

- Estado local `APPROVED` e `approval_method=HUMAN`.
- `timeframe=M5` (qualquer outro timeframe é rejeitado).
- Partição `OOS` ou `WALK_FORWARD_OOS`.
- Depósito de 10.000 USD.
- `Every tick based on real ticks` e cobertura real de 100%.
- Acerto diário >50%, DD diário <=3% e DD máximo de equity <=6%.
- Reconciliação `PASS`.
- Hashes recalculados e correspondentes aos arquivos locais.
- Relatório de compatibilidade aprovado sem diferenças operacionais inexplicadas.
- Relatório de neutralidade aprovado sem diferenças de decisão com/sem instrumentação.
- Para `EXPERIMENTAL_APPROVED`, autorização humana específica da experiência, guardada na fila local.

Estudos `OBSERVATION`, contrafactuais, in-sample e candidatos pendentes/reprovados não são publicados.

## Interface de entrada

A fila local tem a forma:

- `candidates[]`: lista de candidatos.
- `status`: status interno; somente `APPROVED` é elegível.
- `record`: resumo que corresponde ao registro Hunter V2.
- `artifact_paths`: caminhos locais para os 10 arquivos exigidos. Devem ficar dentro da raiz informada ao Publisher e nunca são copiados para o JSON público.
- `experiment_authorization`: aprovação humana extra, obrigatória para variante experimental.

Os quatro arquivos JSON de gate têm contrato próprio: `tick_manifest`, `reconciliation_report`, `compatibility_report` e `instrumentation_neutrality_report`. O pacote local contém exemplos de estrutura e testes. Métricas e hashes devem ser emitidos pelo Hunter/Reconciliador real.

## Credencial GitHub

Definir `MARKETCICLE_GITHUB_TOKEN` em variável de ambiente durante a execução. Usar permissões mínimas de Contents e Pull Requests no repositório `marketcicle-lab/marketcicle-lab`. Não gravar o token em arquivo, código, JSON, logs, argumentos de linha de comando ou commits.

## Estado de integração

O Publisher está preparado para o contrato de fila JSON descrito acima. A leitura direta do banco SQLite do Hunter não está habilitada: o esquema físico e as consultas de produção ainda precisam ser confirmados. O exportador local do Hunter/Reconciliador deverá gerar a fila JSON nesse formato. Até essa integração existir, não assumir que o Publisher descobre campanhas ou aprova candidatos sozinho.
