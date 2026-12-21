# Hunter V2 — Gates de execução, reconciliação e estados

## 1. Pré-requisitos da campanha

Antes de iniciar qualquer run, validar:

- origem da EA e hashes SHA-256 aprovados;
- modo do motor e perfil permitidos para a campanha;
- ativo, timeframe, broker e intervalo de datas;
- MT5 Build e especificações atuais do símbolo;
- conta de teste DEMO e modo HEDGING, quando exigidos pela EA;
- depósito de US$ 10.000 e moeda USD;
- modelo `Every tick based on real ticks`;
- cobertura de ticks reais de 100% no período;
- terminal e diretório de dados exclusivos do worker;
- ausência de estado residual, Global Variables, cooldown ou posição herdada;
- espaço em disco e recursos abaixo do limite da campanha.

Falha em qualquer item crítico deve produzir BLOCKED, não um backtest parcial apresentado como válido.

## 2. Gate de equivalência V170_COMPAT

A cópia instrumentada somente passa quando original e Hunter recebem os mesmos dados, período e inputs e produzem decisões operacionais equivalentes.

Comparações obrigatórias:
1. geometria e atualização de canais;
2. seleção de perfil;
3. sinais e classificação de gatilhos;
4. decisões de filtros e bloqueios;
5. tick e preço de entrada;
6. volume e cálculo de risco;
7. níveis de SL e TP;
8. confirmação e execução de reversão;
9. limites e bloqueios diários;
10. motivo e momento de encerramento.

O teste de neutralidade compara telemetria ligada e desligada. Registrar contagens e hashes dos eventos comparados. Qualquer diferença sem explicação documentada reprova o gate.

A equivalência é uma condição de entrada para otimização, não uma métrica de desempenho.

## 3. Gate de integridade do backtest

Um run somente é COMPLETED quando:
- o Strategy Tester concluiu o período;
- não há lacuna de ticks reais;
- o relatório pertence ao run e à configuração registrados;
- os arquivos de deals e eventos estão completos;
- não há erro que invalide execução, símbolo ou sizing;
- todos os artefatos possuem SHA-256.

Runs com histórico parcial, erro de execução ou cobertura de ticks menor que 100% ficam bloqueados ou rejeitados. Não extrapolar resultados ausentes.

## 4. Gate de reconciliação

O reconciliador deve confrontar:
- lucro líquido, comissão, swap e resultado líquido por deal;
- quantidade de operações encerradas;
- operações consolidadas e eventuais parciais externas;
- equity/balance e drawdown;
- estatísticas diárias e mensais;
- sequência de eventos de entrada, gestão e saída.

O estado de reconciliação deve ser PASS ou FAIL. Divergência não resolvida impede REVIEW/APPROVED e publicação.

O Recovery Factor deve ser lido do relatório oficial do MT5. Não inventar nem reconstruir o valor quando o relatório não o fornecer.

## 5. Gate OOS/WF-OOS

Um candidato elegível para aprovação pública precisa:
- ter partição OOS ou WALK_FORWARD_OOS identificada;
- não utilizar informação futura no aprendizado, seleção ou cálculo;
- apresentar acerto diário > 50%;
- apresentar drawdown diário máximo <= 3%;
- apresentar drawdown máximo de equity <= 6%;
- possuir relatório/deals reconciliados;
- ter cobertura integral de ticks reais;
- preservar a curva contínua de capital e a reconciliação mensal.

Resultados in-sample, observacionais ou contrafactuais não podem ser promovidos como candidatos aprovados.

## 6. Ciclo de vida

Estados sugeridos:

| Estado | Significado |
|---|---|
| CREATED | Candidato e manifesto criados. |
| PREFLIGHT | Pré-requisitos em verificação. |
| BLOCKED | Pré-requisito ou gate crítico não atendido. |
| QUEUED | Aguardando worker livre. |
| RUNNING | Executando no Strategy Tester. |
| COMPLETED | Tester terminou; evidências coletadas. |
| FAILED | Execução falhou tecnicamente. |
| RECONCILING | Relatório, deals e eventos em conferência. |
| REVIEW | Integridade e reconciliação passaram; aguardando análise. |
| REJECTED | Candidato reprovado ou evidência inválida. |
| APPROVED | Aprovação humana registrada após todos os gates. |
| PUBLISHED | Resumo sanitizado incorporado à publicação pública. |

Transições não podem saltar diretamente de RUNNING para APPROVED/PUBLISHED. A aprovação humana deve registrar identificador, data e método.

## 7. Evidências mínimas por run

Guardar localmente:
- manifesto do candidato e hash da configuração;
- SHA-256 da fonte e EX5 usados;
- relatório HTML do MT5;
- arquivo de deals e exportação de eventos;
- Journal completo e logs técnicos;
- manifesto/cobertura do histórico de ticks;
- relatório de reconciliação;
- identificação do MT5 Build, broker, símbolo e worker;
- resultado dos gates e aprovação, quando aplicável.

A publicação do GitHub contém somente campos sumarizados e hashes de evidência. Não incluir arquivos brutos, dados de conta, credenciais, caminhos locais ou históricos de ticks.

## 8. Regra de publicação

Somente candidatos em APPROVED podem ser selecionados pelo Publisher. O Publisher:
1. gera uma cópia sanitizada do resultado;
2. valida o JSON localmente;
3. verifica os hashes e a aprovação humana;
4. abre branch e Pull Request;
5. aguarda CI e revisão humana;
6. publica somente após merge autorizado.

A CI valida estrutura e regras determinísticas do manifesto. Ela não executa MT5, não certifica resultados financeiros e não substitui a revisão das evidências.
