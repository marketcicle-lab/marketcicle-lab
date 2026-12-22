# Hunter V2 — resultados históricos parciais

- Publicação: `HISTORICAL_NOT_OOS`; não é validação OOS nem aprovação de candidato.
- Escopo congelado: 75 candidatos. Exportação efetiva: 11 resultados tecnicamente válidos; 1 consistente, 2 instáveis, 8 reprovados pelos limites atuais.
- 23 tentativas inválidas (20 cobertura/identidade; 3 divergência de contagem de ticks) e 41 bloqueadas/não concluídas por incompatibilidade do cache de ticks do MT5 build 6410.
- Janela efetiva: 2022-02-01 a 2026-12-18 (`HISTORICAL_MAX_AVAILABLE`); Hantec, 59 meses, 291.043.041 ticks e 115.470 barras. A cobertura por run válida é 99%. Não são cinco anos completos: falta 2021-12-21 a 2022-01-31; o dia parcial 2026-12-21 foi excluído.
- O manifesto tem envelope JSON gzip+base64 (`payload_base64`) para reduzir o tamanho público; a página descompacta o payload antes de renderizar. O validador verifica o envelope e os dados internos. O conteúdo inclui 11 candidatos, 406 linhas mensais e 37 linhas anuais. Os totais mensais/anuais foram reconciliados com os dados dos 11 candidatos. O PF anual vem do lucro bruto/perda bruta do ano, não de uma soma de PF mensal.
- ZIP SHA-256: `42d40fe33a2156fe731e82f91a59349fe4b82e0480037d92357ab5891a8e12a0`; banco SQLite SHA-256: `98abfb94353184bcdcfc9634152f3440670855ad4e9730461f65cc87f2a0b757`; hash manifest SHA-256: `82d19af819913246717fe37f8354a88050403493bead9e3ce2fdff9fee3a8928`.
- Pacote: 56/56 hashes de origem conferidos; 65/65 entradas do `INDEX.csv` conferidas; SQLite `integrity_check=ok`; ZIP `testzip=PASS`.
- Hashes MQ5/EX5 não estavam incluídos na campanha e ficam ausentes. Deals/ticks brutos não são publicados. Hashes de evidência por run são publicados como referências de integridade, não como arquivos públicos.
- O resumo-fonte continha nota textual antiga indicando 14 resultados válidos; prevaleceram banco, exportações filtradas e relatórios que confirmam 11. Nenhum número foi inventado.
- A publicação histórica é independente de `data/hunter-v2/publication.json`, da página OOS e da baseline V170-R0143.

A página `hunter-v2-historico.html` apresenta os resultados individuais, 37 linhas anuais e 406 linhas mensais.