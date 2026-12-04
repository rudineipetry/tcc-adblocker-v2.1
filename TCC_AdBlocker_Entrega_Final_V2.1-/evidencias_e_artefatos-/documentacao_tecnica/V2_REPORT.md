# V2_REPORT - Relatório Consolidado dos Ciclos V2 e V2.1 (Saneamento Científico e Entrega Final)

**Projeto:** AdBlocker Inteligente: estudo exploratório de classificador textual local para links e chamadas promocionais de apostas em extensão para o Google Chrome (UCDB, 2026)  
**Repositório de trabalho V2.1:** `tcc-adblocker-v2.1` (preservando `tcc-adblocker-v2` intacto)  
**Pasta de entrega consolidada V2.1:** `TCC_AdBlocker_Entrega_Final_V2.1` (preservando `TCC_AdBlocker_Entrega_Final_V2` intacto)  
**Diretórios V1 preservados em modo somente leitura:** `tcc-adblocker` e `TCC_AdBlocker_Entrega_Final`

---

## 1. Síntese Executiva do Estado Final V2.1

O ciclo V2 executou a dupla rotulagem humana cega (`R1`: `labels_r1.csv` = Rudinei, autor; `R2`: `labels_r2.csv` = João, autor), o cálculo inter-anotadores ($\kappa = 0,4747$, `PABAK = 0,5133`), a adjudicação dos `73` itens divergentes (`gold_consensus.csv`), a avaliação única protegida por trava (`data/labels/eval_v2.lock`, `results/v2/eval_gold_v2.json`), mantendo intocados o modelo congelado (`M3`, `C = 10,0`, limiar `0,999978`), `gold_consensus.csv` e os vereditos oficiais `H1`, `H2` e `H3`. A revisão **V2.1** corrige problemas de integridade científica, autoria da rotulagem, enquadramento do limiar congelado e consistência bibliográfica e editorial em `TCC_V2.1.docx` (Entrega A), adiciona análises pós-hoc exploratórias em `POSTHOC_RESULTS.md` e `TCC_V2.1_Banca.docx` (Entrega B), e consolida `TCC_AdBlocker_Entrega_Final_V2.1` com `V2_DELIVERY_MANIFEST.sha256`.

---

## 2. Comparativo Direto V1 versus V2/V2.1 (Evidências Medidas em `results/v2/`)

| Dimensão auditada | Achado ou condição na V1 | Implementação e evidência medida na V2/V2.1 | Artefato verificável (`results/v2/`) |
| :--- | :--- | :--- | :--- |
| **Protocolo congelado por hash** | Ausente na V1 antes das mudanças | `PREREG_V2.md` congelado localmente no repositório por hash SHA-256 `3a157165...` (sem registro externo) | `prereg_v2_lock.json` |
| **Cobertura `.bet.br` em listas DNS** | Auditada apenas por igualdade exata (`0/185` atribuído a StevenBlack e HaGeZi) | Auditoria dupla exata versus sufixo (`185` SPA/MF, com `[VERIFICAR]` por WAF HTTP 403): StevenBlack `0/185` em ambos; HaGeZi (`105.262` entradas) `0/185` exata e **`185/185` (`100,0%`) por sufixo** via `\|\|bet.br^` | `blocklist_coverage_v2.json` |
| **Corpus em língua portuguesa** | `29.806` elementos em `83` domínios | Expansão Wayback 2024 e 2025 (`+13` capturas válidas, `8` com DOM somando `+2.457` candidatos) -> **`32.263` elementos** em `83` domínios (`25.652` grupos únicos de quase duplicatas = `79,51%`) | `t03_wayback_expansion.json`, `t06_weak_and_dedup.json` |
| **Partição e vazamento entre irmãos** | `4` pares de marca ou template cruzando `dev` e reserva (`flashscore` Jaccard `0,9333`; `globo` Jaccard `0,5102`) | Diagnóstico V1 mostra queda de `11/35` para `6/35` (e `3/35` recalibrado). Grafo conexo V2 gera **`76` famílias disjuntas**: `59` `dev` (`25.844` itens, `515` pos.) e `17` `reference_pool` (`6` fam. pos., `6.419` itens = `19,90%`, `311` pos. = `37,65%`), zero cruzamentos | `diagnostico_irmaos.json`, `brand_split.json` |
| **Amostra de referência e pesos $\pi_i$** | `200` itens sem ponderação e com padrão prata automático por regex/script | **`N = 300`** (`100` aleatórios + `200` triagem estrutural neutra em `K = 1.728` com zero sobreposição lexical; `gold_v2_sample_blind.csv` mantém `dest_host` e `dest_path` estáticos e omite `rel`, `target`, `href`, `src`, `family_id`, `stratum`, `pi` e `weak_label` por construção), $\pi_{\text{triagem}} = 0,13131949$, $\pi_{\text{nao\_triagem}} = 0,01557875$ ($\sum \pi_i = 300,0$), meta isolada dos rotuladores; `dev_noise_audit_sample.csv` (`100` itens) preparada e não executada (`0/100`) | `t07_sampling_manifest.json` |
| **Seleção de atributos e modelo** | `lr_text` com `class`/`id`, seleção fora de validação aninhada por família | CV aninhada (`24` dobras LOFO + `5` internas) com exclusão deliberada de URL como escolha de desenho: **`M3`** (sem `class`/`id`) vence contra rótulos fracos em `dev` com **`P = 0,8933` (`67/75`), `R = 0,1301`, `PR-AUC = 0,6013`, `0/14.316` FPs em `35` famílias negativas** (vs. `M1` `P=0,7373`, `M2` `P=0,6949`, `B2` `P=0,3267`, `B5` `P=0,6615/R=0,5806`) | `cv_nested.json` |
| **Interpretabilidade e ablação `M4`** | Ausentes | Ajuste completo `dev` (`C = 10,0`, limiar `0,999978`): `8/30` n-gramas positivos são tokens de marca; ablação `M4` sem marcas (`819` textos alterados) cai para **`P = 0,6634` (`34` FPs vs. `8`)** e `PR-AUC = 0,5269` | `t09_interpretability.json` |
| **Paridade Python x JS (`M3`)** | Verificada em `M1` (`1,39e-16`) | Reexecutada em `M3` sobre `157` vetores (`150` `dev` + `7` extremos): **`maxDiff = 1,0547118733938987e-15`**, `0` divergências | `freeze.json`, `parity_report.json` |
| **Empacotamento da extensão MV3** | Pesos duplicados em `options.js` e `service_worker.js` (`3,42 MB`) | `options.js` **`-99,76%`** (`1.085.831 -> 2.614 B` via `model_meta.json` `148 B`); `service_worker.js` **`-99,25%`** (`1.090.796 -> 8.128 B` com `fetch` sob demanda em B); pacote `-33,27%` (`2.282.107 B`) | `t13_extension_sizes.json` |
| **Benchmark em navegador (H3)** | `64,61 ms` em 20 páginas sintéticas pequenas | **`n = 30` pareado** em `100..1.300` elementos reconstruídos, rajada `200` nós e 5 portais ao vivo: Estratégia A **`p95 <= 4,04 ms`/elem.**, porém **sobrecarga mediana de página refuta H3 (`< 200 ms`) em todas as escalas** (`+318,5 ms` a `+2.900,8 ms` offline; `+1.505,7 ms` [`+377,2%`] ao vivo); Estratégia B atinge `13,53 ms`/elem. (`19,61 ms` em `ge.globo.com`) e acumula `296` *long tasks* ao vivo; incompatibilidade aritmética de H3 documentada | `bench_realistic.json` |
| **Consenso humano, `H1` / `H2` e avaliação única** | Padrão prata automático sem $\kappa$ real | Dupla rotulagem separada entre `R1` (Rudinei, autor) e `R2` (João, autor) (`kappa = 0,4747`, `PABAK = 0,5133`, `227` acordos, `73` divergências adjudicadas: `61` `R1=1/R2=0` -> `37` pos./`24` neg. e `12` `R1=0/R2=1` -> `12` pos., consolidando desfecho agregado de `49/115` [`42,6%`] positivos e `24/185` negativos, reunindo prognósticos/dicas como `V2_035` e `V2_081`, promoções/afiliados e casos limítrofes/atípicos como `V2_139=1` preservados em `gold_consensus.csv`, e negativos incluindo esportes, notícias e *cookies* além de mercado e `V2_126=0` -> `115` pos., `185` neg.) e avaliação única `eval_v2.lock`: **`B4` `0/300` disparos no limiar `0,999978`** (`Prec = indef. 0/0`, `PR-AUC = 0,7431` vs. prev. `0,3833`, pico `0,9997`), **`H1` inconclusiva** e **`H2` refutada no limiar congelado** (`0/115`); `B5` alcança **`F1 = 0,3404`** (`P=0,9231`, `R=0,2087`), `B2` **`F1 = 0,1138`** e `B1` atua como baseline nominal fraco (`0/115` em `<a>` *first-party*) | `labels_intake.json`, `kappa_v2.json`, `consensus_freeze.json`, `eval_gold_v2.json`, `error_analysis_v2.csv` |

---

## 3. Síntese de Riscos, Limitações e Conferências Restantes

1. **Veredito definitivo de `H1` e `H2` no limiar congelado:** devido à combinação `C = 10,0` e `class_weight="balanced"` em desenvolvimento (`limiar = 0,999978`), todos os `115` positivos reais de famílias inéditas receberam escores abaixo de `0,999978` (máximo `0,999713` em `"Bwin Bónus : 65€"`), mantendo `PR-AUC = 0,7431` na ordenação contínua. Nenhuma alteração pós-trava foi executada (Regra `R4`).
2. **Viés potencial de avaliadores próximos ao projeto (`kappa = 0,4747`):** a condução da rotulagem dupla cega pelos autores (`R1`: Rudinei) e (`R2`: João) contou com mascaramento cego completo e adjudicação documentada das `73` divergências (`49/115` positivos e `24/185` negativos como desfecho agregado, incluindo a regra posterior de prognósticos/*insights*/dicas ao lado de promoções e casos limítrofes/atípicos como `V2_139=1`, enquanto os `24` negativos incluem esportes, notícias e *cookies* além de mercado, bem como `V2_126=0`), sem independência formal frente à equipe.
3. **Refutação de `H3` no orçamento de página e incompatibilidade aritmética do protocolo:** varrer por completo páginas com `>= 100` candidatos acarreta sobrecarga mediana acima de `200 ms` e *long tasks* (`317` na Estratégia A e `296` na Estratégia B em `30` execuções ao vivo), e critérios simultâneos `p95 < 10 ms/elem.` e mediana `< 200 ms/pág.` são aritmeticamente incompatíveis acima de poucas dezenas de elementos (`21` elementos já somam `210 ms` no teto de `10 ms`).
4. **Sensibilidade lexical a marcas (`M4`) e escopo de listas:** sem acesso a `dest_path` (escolha de desenho), `M3` depende fortemente de coocorrência lexical de marcas (`0,8933` vs. `0,6634` sem marcas contra rótulos fracos) e não compete contra `B5` em links curtos de afiliação sem texto promocional; `EasyList`/`uBlock Origin` não foram executados em runtime nesta entrega.
5. **Pendências humanas documentadas (`PENDENCIAS_HUMANAS.md`):** preenchimento do sobrenome de Rudinei nos Agradecimentos, confirmação formal de `R2 = João` e da não participação de Rudinei na rotulagem, conferência direta em navegador da URL SPA/MF (`gov.br`, marcada `[VERIFICAR]` por HTTP 403 WAF) e de URLs legais, execução humana opcional de `dev_noise_audit_sample.csv` (`0/100` rotulados até aqui), revisão do orientador e atualização visual `Ctrl+A` -> `F9` no Word.

---

## 4. Comandos Exatos de Reprodução

```powershell
# Na raiz tcc-adblocker-v2.1/ (ambiente .venv e Node.js LTS)
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
npm run test:js
npm run build:ext
npm run test:e2e
.\.venv\Scripts\python.exe scripts\run.py tcc --final
.\.venv\Scripts\python.exe scripts\audit_text.py --docx tcc\build\TCC_V2.1.docx --final
.\.venv\Scripts\python.exe scripts\build_reports_v2.py
.\.venv\Scripts\python.exe scripts\assemble_delivery_v2.py
```

*(Observação: `data/labels/eval_v2.lock` bloqueia permanentemente nova execução de `eval_v2 --confirm-v2-freeze` sobre a mesma versão de `models/model.json`, garantindo conformidade irrestrita com a Regra `R4`.)*
