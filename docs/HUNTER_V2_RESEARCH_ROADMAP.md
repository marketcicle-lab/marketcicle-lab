# Hunter V2 — Roteiro das esteiras de pesquisa

## Regra de partida

A primeira referência é a Marketcicle Adaptive V170-R0143, auditada na R0145. O roteiro explora somente comportamentos identificados na auditoria. Uma regra marcada como ausente ou dependente de desenvolvimento não pode ser tratada como input nativo.

O objetivo é entender quais configurações e perfis existentes têm melhor resultado fora da amostra, e não criar uma estratégia nova por inferência.

## Fase 0 — Preservação

- Congelar fonte e EX5 oficiais por SHA-256.
- Preservar snapshots e evidências da auditoria.
- Criar cópia de pesquisa identificada.
- Registrar ativo, timeframe, depósito, broker, build e modelo de ticks.
- Não iniciar campanhas enquanto a origem dos arquivos não estiver confirmada.

## Fase 1 — Núcleo de compatibilidade e telemetria

- Copiar a lógica V170-R0143 com alterações mínimas de instrumentação.
- Registrar canal, perfil selecionado, gatilho, filtros, preço/tick de entrada, volume, SL, TP, reversão, bloqueios diários e motivo de saída.
- Criar comparação com telemetria ligada e desligada.
- Não adicionar gestão, filtro ou gatilho nesta fase.

## Fase 2 — Gate de equivalência

Comparar a EA original e a cópia instrumentada com mesmos ticks, período e inputs. A comparação deve cobrir geometria do canal, perfil, sinais, filtros, tick/preço de entrada, volume, SL/TP, reversão, stop diário e motivo de encerramento.

Zero diferenças operacionais inexplicadas. Se houver divergência, interromper e corrigir antes de pesquisar desempenho.

## Fase 3 — Infraestrutura das campanhas

- Orquestrador local, workers isolados e fila de candidatos.
- SQLite/WAL e identificação de cada run.
- Coleta do HTML do Tester, Journal, deals e eventos estruturados.
- Reconciliação automática e bloqueio em caso de falha.
- Limite inicial de quatro workers W0–W3, com escala dinâmica até cerca de 70% dos recursos.

## Fase 4 — Pesquisa nativa da V170

Executar campanhas isoladas, mantendo todas as dimensões não estudadas fixas.

### 4.1 Perfis e motores de canal

Perfis identificados na auditoria:
- `C1500`
- `C2000B25`
- `A_BODY25`
- `N4`

Os motores B e ALL existem no código, mas não são selecionados por esses perfis; não devem ser considerados estratégias ativas sem uma configuração explicitamente válida.

### 4.2 Gatilhos de entrada

Comparar separadamente:
- COND1: primeiro toque e avanço configurado.
- COND2: fechamento rompendo a borda.
- COND3: toque intrabar da borda.

Registrar quantidade de sinais, bloqueios e entradas efetivas por direção, perfil, ativo, timeframe e mês.

### 4.3 Smart Filters, KNN e VSA

- Medir cada filtro individualmente e em combinações controladas.
- Comparar ligado/desligado sem alterar a regra-base.
- Preservar janela, features, K e limiares nativos do KNN durante a reprodução da V170.
- Tratar visualização VSA e classificação VSA como conceitos distintos.
- Registrar sinais aprovados e vetados, não apenas operações executadas.

### 4.4 Stops e alvo único

A auditoria identificou alvo único por múltiplo da largura do canal. Testar separadamente 1,0x, 1,5x, 2,0x e 3,0x, mantendo explícito que cada candidato possui um único alvo, e não múltiplas parciais.

Variáveis nativas de stop e offset devem respeitar os limites reais do código. Não interpretar múltiplos de alvo como múltiplos de risco.

### 4.5 Reversão, risco, intervalo e sessão

- Comparar os modos de confirmação de reversão existentes.
- Comparar somente variantes de risco efetivamente suportadas.
- Medir intervalo mínimo entre canais, cooldown e limite por sessão.
- Medir as janelas de sessão realmente implementadas.
- Separar resultados por perfil e direção.

Não atribuir efeito a inputs legados que a auditoria classificou como ineficazes.

## Fase 5 — Observatório de breakeven e reentrada

Esteira OBSERVATION, sem alterar o ranking V170_COMPAT:

1. Reconstituir cronologicamente a evolução dos ticks após a entrada.
2. Medir MFE/MAE e a trajetória até o stop ou alvo.
3. Calcular o resultado contrafactual de uma saída no zero, incluindo custos.
4. Comparar com a operação original.
5. Observar eventual novo gatilho oposto dentro do mesmo canal ainda válido.
6. Medir o resultado contrafactual da reentrada sem reutilizar informação futura.

Nenhuma conclusão desta fase altera a EA oficial. Uma regra aprovada para implementação passa à fase EXPERIMENTAL em campanha separada.

## Fase 6 — EXTRA e combinações

EXTRA é uma combinação de parâmetros e comportamentos existentes, não um novo motor. Usar busca controlada, limites documentados e identificação imutável de cada candidato. Evitar explosão combinatória antes de conhecer o efeito individual das dimensões.

## Fase 7 — Desenvolvimento experimental autorizado

A auditoria R0145 identificou itens que exigem desenvolvimento, não simples ajuste de inputs. Exemplos:
- segundo toque;
- avanço de 150 pontos após segundo toque;
- entrada direcional em nova vela HIGH dentro do canal;
- múltiplas realizações parciais;
- reversão com dois alvos mantendo o risco;
- reversão com um alvo e risco dobrado;
- stop diário configurável além do comportamento fixo existente.

Cada hipótese exige autorização, código isolado, teste de regressão, comparação com baseline e identificação EXPERIMENTAL. Não implementar essas regras no núcleo V170_COMPAT.

## Fase 8 — OOS e Walk-forward

- Separar cronologicamente treino, validação e OOS.
- Nunca reutilizar dados futuros na seleção ou aprendizado.
- Tratar 2026 como período independente quando assim definido pela campanha.
- Não selecionar candidato por resultado in-sample.
- Repetir os melhores candidatos em período OOS/WF-OOS com todos os dados de evidência.
- Verificar estabilidade por mês, ativo e direção.

## Ranking e decisão

Critérios mínimos de elegibilidade:
- acerto diário superior a 50%;
- drawdown diário máximo de até 3%;
- drawdown máximo de equity de até 6%;
- reconciliação aprovada;
- ticks reais com cobertura integral;
- teste OOS ou Walk-forward OOS.

O Recovery Factor é a métrica principal de risco/retorno, proveniente do relatório do MT5. Lucro líquido, Profit Factor, drawdowns, acerto diário, quantidade de operações e estabilidade mensal são complementares.

O ranking não substitui a revisão humana. Nenhum candidato é aprovado ou publicado apenas por ocupar a primeira posição.

## Métrica diária e capital

- Acerto diário = dias positivos / dias com pelo menos uma operação encerrada.
- O depósito inicial por ativo é US$ 10.000, em USD.
- A curva de capital deve ser contínua ao longo do período.
- Não reiniciar capital artificialmente na virada de cada mês.
- Resultados mensais devem reconciliar com o resultado total do período.
