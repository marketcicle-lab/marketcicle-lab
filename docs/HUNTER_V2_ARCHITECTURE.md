# Hunter V2 — Arquitetura e limites operacionais

## Objetivo

Construir um motor externo de pesquisa e validação para a Marketcicle Adaptive, mantendo a lógica oficial da EA original preservada. O Hunter não é uma EA de negociação ao vivo: executa somente campanhas no MetaTrader 5 Strategy Tester e organiza evidências para análise.

A referência operacional inicial é a **Marketcicle Adaptive v1.70 corrigida pela R0143 (V170-R0143)**. A auditoria R0145 identificou os comportamentos existentes; a arquitetura não deve presumir que funcionalidades ausentes já existam.

## Princípios obrigatórios

1. A fonte e o EX5 oficiais são imutáveis. Toda variante recebe identificação, pasta e hashes próprios.
2. O Hunter começa por cópia instrumentada mínima da baseline, não por reescrita da estratégia.
3. A equivalência operacional é pré-requisito para qualquer otimização.
4. O Strategy Tester do MT5, com ticks reais, é a origem dos resultados financeiros.
5. O Hunter não envia ordens para contas reais e não substitui o Tester por simulador próprio.
6. Estudos observacionais não entram no ranking de estratégias executáveis.
7. Uma variante experimental só existe após autorização explícita e permanece isolada.
8. GitHub Pages é apenas a camada pública de consulta; não executa backtests nem processa contas, ticks ou logs.

## Modos do motor

### V170_COMPAT

Reproduz a lógica operacional da V170-R0143. A telemetria registra decisões, mas não pode alterar sinais, filtros, execução, sizing ou gestão. O resultado só pode avançar após aprovação do gate de equivalência.

### OBSERVATION

Registra hipóteses contrafactuais sobre operações, por exemplo proteção no zero e reentrada. Deve usar a sequência cronológica real de ticks e não pode consultar dados futuros. Seus resultados são observacionais e ficam fora do ranking oficial.

### EXPERIMENTAL

Contém uma regra nova ou uma alteração de comportamento autorizada. Cada hipótese deve ter ID, justificativa, diferença em relação à baseline, critérios de teste e aprovação própria. Nunca pode ser misturada à campanha V170_COMPAT.

## Componentes

### 1. EA de pesquisa

- Nome de trabalho: `HunterV2_Adaptive_Engine.mq5`.
- Executa exclusivamente no Strategy Tester.
- Mantém a lógica da V170-R0143 em V170_COMPAT.
- Emite eventos estruturados para canais, sinais, filtros, entradas, sizing, stops, reversões, saídas e estado diário.
- A instrumentação deve poder ser ligada/desligada para o teste de neutralidade.
- Não substitui nem sobrescreve a EA oficial.

### 2. Orquestrador local

Responsável por criar campanhas e candidatos, gerar configurações permitidas, preparar os terminais, iniciar execuções e recolher relatórios, Journal, deals e eventos.

A execução deve ocorrer no computador local. O orquestrador não calcula lucro ou PF a partir de uma simulação própria; consolida e reconcilia a saída oficial do MT5.

### 3. Workers MT5

- Pool inicial W0–W3, com escala dinâmica.
- Cada worker utiliza terminal e diretório de dados isolados.
- No máximo um teste simultâneo por terminal.
- Limite agregado de recursos: aproximadamente 70% de CPU/GPU/memória.
- Estado persistido, Global Variables, cooldowns, arquivos e cache não podem vazar entre candidatos.

### 4. Reconciliador

Compara relatório HTML do Strategy Tester, deals, eventos e logs. Divergências bloqueiam o candidato. O reconciliador também verifica se os arquivos de evidência pertencem ao mesmo run e aos mesmos hashes de configuração e EA.

### 5. Banco local

SQLite em modo WAL é a persistência inicial. Entidades previstas:

- `campaigns`, `candidates`, `runs`
- `tester_reports`, `deals`
- `channel_events`, `signal_events`, `operation_events`
- `observations`, `artifacts`
- `approvals`, `publications`

O banco local mantém os detalhes completos. A publicação pública recebe somente um resumo aprovado e sanitizado.

### 6. Publisher e Marketcicle Lab

O Publisher seleciona candidatos aprovados, remove qualquer dado privado, gera o manifesto público, valida o contrato e abre um Pull Request. Nenhum backtest concluído é publicado automaticamente.

O GitHub Pages apresenta somente os resultados recebidos no contrato `data/hunter-v2/publication.json`.

## Manifesto de candidato

Cada candidato local deve identificar, no mínimo:

- `campaign_id` e `candidate_id`
- modo do motor e versão da EA
- SHA-256 da fonte e do EX5
- ativo, timeframe, corretora e período
- depósito/moeda e modelo de ticks
- perfil e inputs efetivos
- hash da configuração
- versão do MT5 e identificação do worker/run

Inputs que não alteram o comportamento efetivo não devem ser tratados como dimensões de otimização. A auditoria R0145, por exemplo, identificou inputs de lote legados que não controlam o sizing efetivo.

## Fluxo de dados

```text
Baseline V170-R0143 (somente leitura)
              |
              v
Cópia instrumentada mínima
              |
              v
Gate de equivalência A/B
              |
              v
Orquestrador local ---> Workers MT5 isolados
              |                    |
              |                    v
              |             Strategy Tester
              |                    |
              v                    v
       Banco SQLite <--- Relatórios / deals / eventos
              |
              v
       Reconciliador
              |
        Gate OOS/WF-OOS
              |
       Aprovação humana
              |
        Publisher local
              |
       Pull Request GitHub
              |
       Revisão e merge
              |
       GitHub Pages (leitura)
```

## Fora do escopo

- Operação em conta real ou envio de ordens ao vivo.
- Alteração silenciosa da EA oficial.
- Mistura entre Marketcicle, MCHC e projetos experimentais independentes.
- Inclusão automática de Wyckoff, SMC, indicadores ou filtros não autorizados.
- Publicação de fontes MQ5/EX5, presets, credenciais, contas, ticks, relatórios brutos ou caminhos locais.
