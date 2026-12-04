# TCC AdBlocker Inteligente - Entrega V2.1 (UCDB, 2026)

Esta pasta reúne os artefatos, relatórios, dados de consenso humano e os volumes compilados da versão **V2.1** (saneamento científico, editorial e documental preservando integralmente os dados, o modelo e os vereditos congelados da V2).

## Estado Consolidado e Artefatos Congelados

- **Corpus e partição sem vazamento:** `32.263` elementos em `83` domínios (`76` famílias disjuntas).
- **Seleção em CV aninhada por família (contra rótulos fracos em `dev`):** `M3` (texto visível e acessibilidade, sem `class`/`id` e com exclusão deliberada de URL como escolha de desenho) obteve precisão OOF `0,8933` contra rótulos fracos (`0` FPs em `35` famílias negativas; `C = 10,0`, limiar congelado `0,999978`) e paridade Python vs. JS de `1,0547e-15`. A amostra `dev_noise_audit_sample.csv` (`100` itens) foi preparada, mas não executada.
- **Dupla rotulagem cega, consenso e avaliação única (`eval_v2.lock`):** `300` itens rotulados separadamente por `R1` (Rudinei, autor) e `R2` (João Lucas Dantas de Paula, autor), com `kappa = 0,4747`, `PABAK = 0,5133`, `227` acordos e `73` divergências adjudicadas (`61` casos `R1=1/R2=0` com `37` pos. e `24` neg.; `12` casos `R1=0/R2=1` todos pos.) com desfecho agregado de `49/115` (`42,6%`) positivos e `24/185` negativos (os `49` positivos reúnem prognósticos explícitos após a regra posterior de prognósticos/insights/dicas como `V2_035` e `V2_081`, promoções/afiliados e casos limítrofes/atípicos/contradições preservados em `gold_consensus.csv` como `V2_139=1`, e os `24` negativos abrangem esportes, notícias e *cookies* além de mercado e `V2_126=0`), totalizando `115` positivos e `185` negativos (`gold_consensus.csv`). No limiar congelado `0,999978`, `B4` produziu `0/300` disparos positivos (`PR-AUC = 0,7431`, pico `0,9997`; `H1` inconclusiva e `H2` refutada no limiar congelado), enquanto `B5` alcançou `F1 = 0,3404`.
- **Engenharia MV3 e benchmark realista (`H3`):** `options.js` `-99,76%`, `service_worker.js` `-99,25%`, `p95 <= 4,04 ms`/elemento na Estratégia A e sobrecarga mediana de página acima de `200 ms`, refutando `H3` no nível de página (com incompatibilidade aritmética dos critérios acima de poucas dezenas de candidatos documentada como limitação do protocolo).

## Estrutura da Entrega V2.1

- `TCC_V2.1.docx`: Entrega A (monografia ABNT saneada sem números novos de pós-hoc, mantendo `[VERIFICAR]` apenas onde pende conferência humana)
- `entrega_b_banca/TCC_V2.1_Banca.docx`: Entrega B (versão para banca com Seção 4.8 pós-hoc exploratória)
- `FINDINGS.md`, `POSTHOC_RESULTS.md`, `CHANGELOG.md`, `PENDENCIAS_HUMANAS.md`: rastreabilidade completa da auditoria, análises pós-hoc exploratórias e pendências humanas
- `relatorios/`: relatórios 01 a 06 atualizados e sincronizados em `.md` e `.docx`
- `evidencias_e_artefatos/dados_curados/`: corpus, partição por famílias, rotulagens individuais, consenso final, trava única e ferramenta `labeling_tool.html`
- `evidencias_e_artefatos/extensao_chrome_mv3/`: pacote pronto para carregamento em `chrome://extensions`
- `evidencias_e_artefatos/modelo/`: `model.json` (`M3`, `C=10,0`, limiar `0,999978`) e `model.schema.json`
- `evidencias_e_artefatos/resultados/`: registros JSON/CSV congelados (`results/v2/` incluindo `eval_gold_v2.json`) e figuras PNG
- `evidencias_e_artefatos/analises_poshoc/`: scripts exploratórios (`a` a `e`) e saídas em JSON/CSV/PNG
- `evidencias_e_artefatos/documentacao_tecnica/`: ADRs 001 a 010, protocolo congelado por hash (`PREREG_V2.md`), auditoria V1, demonstração offline e documentação revisada
- `V2_DELIVERY_MANIFEST.sha256`: integridade verificável de todos os arquivos desta pasta
