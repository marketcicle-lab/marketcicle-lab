# Hunter V2 — Escopo congelado e decisões de governança

## Referência

- Baseline: Marketcicle Adaptive v1.70 corrigida pela R0143.
- Fonte oficial SHA-256: `3c9f7e370cc8e0af66e0e7acd387be59ad81bc0ef234f5fd6c509d9e989d198d`.
- EX5 oficial SHA-256: `c7d08f383125c5b5679d7c74c9e26571056ae39c2b34b962e63eda86811bfbe0`.
- Auditoria estrutural de referência: R0145.

## Decisões aprovadas

1. Hunter V2 é um motor externo de pesquisa, executado somente no MT5 Strategy Tester.
2. A EA original não será editada, sobrescrita nem compilada como parte das campanhas do Hunter.
3. O primeiro motor é V170_COMPAT, com reprodução operacional estrita da V170-R0143.
4. OBSERVATION é uma esteira contrafactual separada e não participa do ranking oficial.
5. EXPERIMENTAL só recebe regras novas após autorização explícita e deve ter variante isolada.
6. Backtests financeiros usam `Every tick based on real ticks`, com cobertura de 100%.
7. A aprovação depende de OOS/WF-OOS, reconciliação e revisão humana.
8. O MT5 Strategy Tester é a origem dos resultados financeiros; o Hunter organiza, coleta e confere as evidências.
9. GitHub hospeda documentação e resumos públicos aprovados. O processamento, os dados brutos e as contas permanecem locais.

## Limites de implementação

- O implementador executa somente tarefas documentadas e autorizadas.
- Não cabe ao implementador criar novas estratégias, filtros, indicadores ou regras por iniciativa própria.
- Não alterar a semântica de COND1, COND2, COND3, perfis, sizing, stops, reversões ou filtros da V170_COMPAT.
- Não transformar inputs sem efeito operacional em dimensões de otimização.
- Não misturar código MCHC, Marketcicle Adaptive ou projetos experimentais independentes.
- Não ativar execução em conta real.
- Não publicar resultados in-sample, contrafactuais, pendentes ou reprovados.

## Itens que exigem autorização separada

A auditoria R0145 classificou como desenvolvimento, e não ajuste nativo:
- segundo toque;
- avanço de 150 pontos após segundo toque;
- entrada direcional em nova vela HIGH dentro do canal;
- múltiplas saídas parciais;
- reversão com dois alvos mantendo risco;
- reversão com um alvo e risco dobrado;
- stop diário configurável além do comportamento fixo existente.

Esses itens não entram no núcleo de compatibilidade. Cada um precisa de uma hipótese, ID de experimento, autorização, variante própria e testes de regressão.

## Alteração de escopo

Qualquer mudança nestas decisões exige aprovação explícita antes de código ou campanha. Uma otimização não pode alterar silenciosamente o comportamento de referência.
