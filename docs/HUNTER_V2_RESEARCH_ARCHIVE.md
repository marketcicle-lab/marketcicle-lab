# Hunter V2 — arquivo completo de pesquisa e fluxo até o ranking

## Fluxo oficial

1. **Execução local:** o painel local em `http://127.0.0.1:8501/` é a central de execução e acompanhamento. Ele executa campanhas no MT5 Strategy Tester; o GitHub Pages nunca executa testes.
2. **Arquivo de pesquisa:** cada tentativa real concluída ou com falha técnica é exportada para `data/hunter-v2/research-archive.json`, exibida em `hunter-v2-historico.html`. O arquivo inclui lucro, PF, operações, acerto, drawdown, resultados anuais/mensais, dados de execução e hashes. Resultados negativos, PF baixo e DD elevado permanecem visíveis.
3. **Shortlist:** na página histórica, selecionar apenas configurações tecnicamente íntegras e testadas conforme o protocolo M5 sem bloqueio global de DD. O botão exporta `hunter-v2-oos-shortlist.json`. Esse arquivo é importado pelo painel local para criar novos testes OOS com a mesma configuração e uma janela temporal independente.
4. **OOS:** executar novamente no MT5, em partição OOS ou Walk-forward OOS nova, sem reaproveitar os resultados históricos como se fossem OOS. Somente resultados com evidência completa, reconciliação e aprovação humana seguem para `data/hunter-v2/publication.json` e `hunter-v2.html`.
5. **Ranking principal:** o ranking final deve consumir exclusivamente os registros aprovados da publicação OOS (`publication.json`). A pesquisa histórica nunca deve aparecer como desempenho aprovado nem ser somada ao ranking.

## Política de pesquisa sem bloqueio global de DD

Para novas campanhas de pesquisa, desativar somente as ações de bloqueio/fechamento por drawdown global acumulado:
- não bloquear novas entradas por atingir um limite global de DD;
- não fechar posições automaticamente por um limiar de emergência global;
- conservar stops individuais, SL/TP, sizing, risco por operação, limite diário de perda e máximo de stops consecutivos conforme os valores congelados do candidato;
- manter os limiares de DD como observação: registrar primeiro alcance de 4%, 5%, 6% (ou os thresholds declarados no run), horário, pico, duração, operações posteriores e resultado após cada marco.

A elegibilidade da shortlist também exige `global_dd_behavior_proof_sha256`, que referencia o piloto/hashado que comprovou a desativação do bloqueio global e a continuidade dos stops individuais/limites diários. Esta política é aplicada somente à variante/campanha de pesquisa, em cópia identificada com hashes próprios. Não alterar baseline, EX5 original, pacotes congelados, nem campanhas já em andamento. Um piloto deve provar que o tester continua abrindo operações depois de cruzar o antigo limite global e que os stops individuais e limites diários continuam funcionando.

Cada run informa `risk_controls.global_dd_mode`:
- `DISABLED_MONITOR_ONLY`: elegível ao filtro de pesquisa sem bloqueio global, se os demais gates técnicos passarem;
- `ENABLED`: arquivado para histórico, mas não entra na shortlist desta pesquisa;
- `UNKNOWN`: arquivado, mas não elegível à shortlist até esclarecer.

Não há corte de desempenho no arquivo: lucro negativo, PF inferior a 1, baixo acerto e drawdown alto não removem ou rejeitam um resultado por si só.

## O que é armazenado

Cada run registra: ID do run/campanha, alias público do candidato M5, ativo, timeframe efetivo M5, corretora/servidor, MT5 build, modelo 4, datas, identidade EA/EX5, hash da configuração, perfil/risco, modo de DD global, controles diários/individuais, cobertura/quantidade de ticks, métricas consolidadas, marcos de DD, resultados anuais e mensais, status de reconciliação e hashes dos artefatos.

O arquivo público contém apenas metadados e métricas sanitizadas. Não publicar conta, credenciais, caminhos de PC, arquivo SET, fonte MQ5/EX5, negócios brutos, ticks brutos, Journal completo ou logs privados. Os arquivos completos permanecem no armazenamento local/privado e seus SHA-256 são publicados para rastreabilidade.

## Contrato de exportação do painel local

O painel/orquestrador local deve exportar um JSON por campanha ou lote:
`{"schema_version":1,"dataset_id":"HV2_RESEARCH_IMPORT","campaigns":[],"runs":[]}`

- Exportar todos os runs reais, sem filtro por lucro, PF, taxa de acerto ou drawdown.
- Exportar estados finais `VALIDATED`, `INVALID`, `FAILED`, `INTERRUPTED`, `PARTIAL` e, se houver, `BLOCKED`; runs `RUNNING` não são resultados finais e entram quando o estado mudar.
- Incluir `FIXTURE` em área local separada; o importador público ignora fixtures/dry-runs.
- O timeframe efetivo é obrigatoriamente M5 e o modelo é 4 — Every tick based on real ticks.
- Uma linha por run; novos runs com o mesmo candidato não sobrescrevem execuções anteriores.
- O schema completo dos campos de cada run está em `schema/hunter-v2-research-archive.schema.json`.

O importador `tools/import_hunter_v2_research_archive.py` mescla os registros sem duplicar IDs, bloqueia colisões com conteúdo diferente e publica somente um alias M5 para cada candidato. O ID interno do executor não é exposto; na passagem para OOS, o painel local resolve a configuração original pelos `source_run_ids` e confirma os hashes. O importador calcula elegibilidade técnica e atualiza os contadores; não promove resultados nem ranqueia.

Comandos:
```powershell
python tools/import_hunter_v2_research_archive.py --input C:\Marketcicle_Lab\exports\research-export.json --archive data\hunter-v2\research-archive.json
python tools/validate_hunter_v2_research_archive.py
python -m unittest discover -s tests -v
```

## Elegibilidade da shortlist OOS

Um run pode ser selecionado se:
- é REAL, não fixture e tem estado final VALIDATED/COMPLETED;
- timeframe efetivo M5 e Model 4;
- cobertura de ticks reais de 100%;
- reconciliação PASS;
- hashes da EA fonte/EX5, configuração, relatório, deals, Journal, eventos, ticks e reconciliação conferidos;
- `global_dd_mode=DISABLED_MONITOR_ONLY`.

A elegibilidade não olha lucro, PF, win rate, balance DD ou equity DD. Esses valores são critérios de análise humana, não cortes de ingestão. A página histórica exporta a shortlist com alias M5, hashes e runs de origem no contrato `schema/hunter-v2-oos-shortlist.schema.json`. A execução OOS ocorre novamente no painel local em novo período.

## Separação de páginas

- `hunter-v2-historico.html`: entrada de pesquisa completa, histórico de todos os runs e exportação de shortlist.
- `hunter-v2.html`: resultados OOS/WF-OOS aprovados.
- `index.html`: ranking principal exclusivamente com os resultados OOS aprovados. Nunca somar resultados históricos ou IS à curva OOS.
- O arquivo público e as páginas apresentam somente dados M5; resultados sem timeframe M5 confirmado não são exibidos.
