# POSTHOC_RESULTS - Análises Pós-Hoc Exploratórias (`V2.1`)

**Aviso metodológico (`ANÁLISE PÓS-HOC EXPLORATÓRIA`):** Todas as medições registradas neste documento têm caráter **exclusivamente pós-hoc exploratório** sobre dados já avaliados e artefatos congelados da V2 (`models/model.json` com `M3`, `C = 10,0`, limiar `0,999978`, `data/labels/gold_consensus.csv`, `data/labels/eval_v2.lock`, `results/v2/eval_gold_v2.json` e `results/v2/bench_realistic.json`). **Nenhuma análise aqui reportada seleciona hiperparâmetro, atributo ou limiar operacional, nem substitui ou altera os vereditos oficiais congelados** (`H1`: Inconclusiva; `H2`: Refutada no limiar congelado; `H3`: Parcial / Refutada no custo acumulado por página).

**Scripts reprodutíveis:** `analysis_posthoc/run_posthoc_human_and_h3.py` (itens `a` a `d`) e `analysis_posthoc/dev_m3_plus_url_cv.py` (item `e`).

---

## (a) Sensibilidade de `B2`, `B4` e `B5` sob Rótulos Alternativos

**Fontes rastreadas:** `analysis_posthoc/outputs/sensitivity_labels.json` e `analysis_posthoc/outputs/sensitivity_labels.csv`.

Reavaliaram-se `B2` (regex congelada), `B4` (`M3` congelado e cortes exploratórios `0,95` e `0,50`) e `B5` (regras de URL e `rel="sponsored"`) sob quatro definições alternativas de rótulo comparadas ao consenso oficial:

| Cenário (`N` / Positivos / Prevalência) | `B2` TP/FP / Prec. / Rev. / `F1` | `B5` TP/FP / Prec. / Rev. / `F1` | `B4` Congelado (`0,999978`) | `B4` `PR-AUC` [IC 95% família] | `B4` @ `0,95` (TP/FP / Prec. / Rev. / `F1`) | `B4` @ `0,50` (TP/FP / Prec. / Rev. / `F1`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| (i) Somente acordos `R1 == R2` (`227` / `66` / `0,2907`) | `6/1` / `0,8571` / `0,0909` / `0,1644` | `19/2` / `0,9048` / `0,2879` / `0,4368` | `0/0` (`F1 = 0,0000`) | `0,8469` [`0,5903`; `0,9393`] | `13/0` / `1,0000` / `0,1970` / `0,3291` | `24/0` / `1,0000` / `0,3636` / `0,5333` |
| (ii-a) Somente `R1` Rudinei (`300` / `127` / `0,4233`) | `6/2` / `0,7500` / `0,0472` / `0,0889` | `23/3` / `0,8846` / `0,1811` / `0,3007` | `0/0` (`F1 = 0,0000`) | `0,6881` [`0,3924`; `0,8481`] | `13/0` / `1,0000` / `0,1024` / `0,1857` | `28/3` / `0,9032` / `0,2205` / `0,3544` |
| (ii-b) Somente `R2` João (`300` / `78` / `0,2600`) | `7/1` / `0,8750` / `0,0897` / `0,1628` | `20/6` / `0,7692` / `0,2564` / `0,3846` | `0/0` (`F1 = 0,0000`) | `0,7785` [`0,5557`; `0,8611`] | `13/0` / `1,0000` / `0,1667` / `0,2857` | `27/4` / `0,8710` / `0,3462` / `0,4954` |
| (iii) Consenso original oficial (`300` / `115` / `0,3833`) | `7/1` / `0,8750` / `0,0609` / `0,1138` | `24/2` / `0,9231` / `0,2087` / `0,3404` | `0/0` (`F1 = 0,0000`) | `0,7431` [`0,3972`; `0,8662`] | `13/0` / `1,0000` / `0,1130` / `0,2031` | `30/1` / `0,9677` / `0,2609` / `0,4110` |
| (iv) `49` adjudicados tratados como `0` (`300` / `66` / `0,2200`) | `6/2` / `0,7500` / `0,0909` / `0,1622` | `19/7` / `0,7308` / `0,2879` / `0,4130` | `0/0` (`F1 = 0,0000`) | `0,7344` [`0,4851`; `0,8469`] | `13/0` / `1,0000` / `0,1970` / `0,3291` | `24/7` / `0,7742` / `0,3636` / `0,4948` |

**Leitura dos resultados de sensibilidade (bootstrap por família com `n = 1.000`):**

- **Ponderado por Horvitz-Thompson (`n = 300`, em `sensitivity_labels.json`):** em (ii-a) `R1` (`B2` H-T `F1 = 0,1682`; `B5` H-T `F1 = 0,1134`), em (ii-b) `R2` (`B2` H-T `F1 = 0,3437`; `B5` H-T `F1 = 0,1683`), em (iii) consenso oficial (`B2` H-T `F1 = 0,2448`; `B5` H-T `F1 = 0,1405`), e em (iv) `49` adjudicados como `0` (`B2` H-T `F1 = 0,3209`, prec. `0,7911`; `B5` H-T `F1 = 0,1868`, prec. `0,7308`; `B4` @ `0,50` H-T `F1 = 0,3368`).
- **Estabilidade do ponto congelado:** `B4` no limiar `0,999978` produz `0/0` em todos os cinco cenários.
- **Impacto dos `49` positivos adjudicados:** ao reverter os `49` positivos oriundos do desfecho agregado da adjudicação das `73` divergências (`37` de `61` casos `R1=1/R2=0` e `12` de `12` casos `R1=0/R2=1`, reunindo prognósticos/palpites explícitos após a regra posterior como `V2_035` e `V2_081`, promoções/afiliados e casos limítrofes, atípicos ou contradições preservados em `gold_consensus.csv`, como `V2_139=1`) para `0` (cenário iv), a precisão de `B5` cai de `0,9231` (IC família `[0,5000; 1,0000]`) para `0,7308` (IC família `[0,0000; 0,9576]`; FPs sobem de `2` para `7`), enquanto `B4` mantém `PR-AUC = 0,7344` (`[0,4851; 0,8469]`) e `1,0000` de precisão no corte `0,95`. Nos `227` itens concordantes (cenário i), `B4` atinge `PR-AUC = 0,8469` (`[0,5903; 0,9393]`) e `F1 = 0,5333` em `0,50` (`24/0`, zero falsos alarmes).

---

## (b) Curva Precisão-Revocação de `B4`, Linha do Acaso e Limiares Alternativos

**Fontes rastreadas:** `analysis_posthoc/outputs/b4_pr_and_thresholds.json`, `analysis_posthoc/outputs/b4_pr_curve.csv` e `analysis_posthoc/outputs/fig_posthoc_pr_curve.png`.

### Linhas de base do acaso (prevalência) e `PR-AUC` por estrato (`bootstrap` por família, `n = 1.000`)

- **Prevalências basais (acaso em curva PR):** amostra global `N = 300`: **`0,3833`** (`115/300`); estrato aleatório `n = 100`: **`0,4000`**; triagem estrutural neutra `n = 200`: **`0,3750`**; prevalência ponderada de Horvitz-Thompson no pool: **`0,3682`**; prevalência fraca em desenvolvimento (`515/25.844`): **`0,0199`**.
- **`PR-AUC` global (`N = 300`, `17` famílias):** **`0,7431`** (média bootstrap `0,7124`; IC 95% família `[0,3972; 0,8662]`; ganho de **`+0,3597`** sobre a linha do acaso `0,3833`).
- **`PR-AUC` no estrato aleatório (`n = 100`, `16` famílias):** **`0,7000`** (IC 95% `[0,3955; 0,8606]`; ganho **`+0,3000`** sobre `0,4000`).
- **`PR-AUC` na triagem estrutural neutra (`n = 200`, `16` famílias):** **`0,7643`** (IC 95% `[0,3805; 0,9088]`; ganho **`+0,3893`** sobre `0,3750`).

### Limiares alternativos e comparação em pontos equivalentes a `B2` e `B5` (`b4_pr_and_thresholds.json`)

| Ponto / Sistema | Limiar | TP / FP | Precisão [IC 95% família] | Revocação | F1 bruto | FPR | H-T Prec. / Rev. / `F1` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`B4` congelado oficial** | `0,999978` | `0 / 0` | `indef. (0/0)` | `0,0000` | `0,0000` | `0,0000` | `- / 0,0000 / 0,0000` |
| Equivalente orçamento `B2` (`k = 8`) | `0,988933` | `8 / 0` | `1,0000` [`1,0000`; `1,0000`] | `0,0696` | `0,1301` | `0,0000` | `1,0000 / 0,0724 / 0,1351` |
| Equivalente revocação `B2` (`7 TP`) | `0,993147` | `7 / 0` | `1,0000` [`1,0000`; `1,0000`] | `0,0609` | `0,1148` | `0,0000` | `1,0000 / 0,0693 / 0,1296` |
| Limiar `0,98` | `0,980000` | `10 / 0` | `1,0000` [`1,0000`; `1,0000`] | `0,0870` | `0,1600` | `0,0000` | `1,0000 / 0,0788 / 0,1460` |
| Limiar `0,95` | `0,950000` | `13 / 0` | `1,0000` [`1,0000`; `1,0000`] | `0,1130` | `0,2031` | `0,0000` | `1,0000 / 0,0883 / 0,1622` |
| Limiar `0,90` | `0,900000` | `15 / 1` | `0,9375` [`0,8750`; `1,0000`] | `0,1304` | `0,2290` | `0,0054` | `0,7798 / 0,0946 / 0,1688` |
| Limiar `0,80` | `0,800000` | `22 / 1` | `0,9565` [`0,9333`; `1,0000`] | `0,1913` | `0,3188` | `0,0054` | `0,8139 / 0,1168 / 0,2043` |
| Equivalente orçamento `B5` (`k = 26`) / revoc. (`>= 24 TP`) | `0,749853` | `25 / 1` | `0,9615` [`0,9412`; `1,0000`] | `0,2174` | `0,3546` | `0,0054` | `0,8254 / 0,1263 / 0,2191` |
| Limiar `0,50` | `0,500000` | `30 / 1` | `0,9677` [`0,9444`; `1,0000`] | `0,2609` | `0,4110` | `0,0054` | `0,8418 / 0,1421 / 0,2432` |
| Limiar `0,20` | `0,200000` | `41 / 2` | `0,9535` [`0,7855`; `1,0000`] | `0,3565` | `0,5190` | `0,0108` | `0,8703 / 0,2005 / 0,3260` |
| Máximo `F1` descritivo (oráculo na amostra) | `0,010981` | `63 / 11` | `0,8514` [`0,5714`; `0,9394`] | `0,5478` | `0,6667` | `0,0595` | `0,7404 / 0,4350 / 0,5480` |
| **Referência `B2` (Regex congelada)** | `-` | `7 / 1` | `0,8750` [`0,5675`; `1,0000`] | `0,0609` | `0,1138` | `0,0054` | `0,9779 / 0,1399 / 0,2448` |
| **Referência `B5` (Regras de URL)** | `-` | `24 / 2` | `0,9231` [`0,5000`; `1,0000`] | `0,2087` | `0,3404` | `0,0108` | `0,9231 / 0,0760 / 0,1405` |

*Nota sobre empate em `k = 26` / `>= 24 TP`:* Os critérios `match_B5_budget_k26` (`26.º` escore) e `match_B5_recall_24tp` (`24.º` verdadeiro positivo) coincidem exatamente em `0,7498525561` e produzem o mesmo ponto (`25 / 1`) porque dois positivos (`V2_070` `'VBet'` e `V2_183` `title='VBET'`, com `alt` vazio) recebem exatamente a mesma probabilidade `0,7498525561` no classificador `M3` (posições `25` e `26` na ordenação decrescente).
*Nota sobre `max_f1_oracle_descriptive`:* na curva PR em dupla precisão, o máximo F1 amostral ocorre no corte exato `0,010981389013545256` (`63 / 11`, `Prec = 0,8514`, `Rev = 0,5478`, `F1 = 0,6667`), corrigindo o arredondamento prévio de limiar em 8 casas decimais que omitia o item exatamente nesse escore.

---

## (c) Quantificação de Duplicatas na Amostra (`N = 300`) e Impacto nas Métricas

**Fontes rastreadas:** `analysis_posthoc/outputs/duplicates_impact.json` e `analysis_posthoc/outputs/duplicates_details.csv`.

1. **Contagens na amostra de `300` itens:**
   - `element_id` exato: `300` únicos (`0` duplicados).
   - `near_dup_group_id`: `284` grupos únicos (`16` itens redundantes distribuídos em `11` grupos com $\ge 2$ ocorrências; `3` grupos com conflito de consenso: `3a9f89d767b89169` em `infomoney.com.br` vazio, `89c774141344cd52` em `observador.pt` vazio e `67d015c63aff7814` em `gazetaesportiva.com` para `https://jogadoresanonimos.com.br/` com `V2_121=0` e `V2_223=1`).
   - Par `(page_domain, visible_text)` não vazio: `288` únicos (`12` itens redundantes em `11` grupos, com conflitos em `jogadoresanonimos.com.br` e em `('sportytrader.pt', 'Futebol - Liga Portugal')`, onde tanto `V2_163=1` quanto `V2_172=0` apontam exatamente a mesma rota `www.sportytrader.pt/prognosticos/futebol/portugal/primeira-liga-101/`, diferindo apenas em `class_tokens`, dimensões e profundidade DOM).
   - Par `(page_domain, visible_text)` incluindo vazios: `247` únicos (`53` itens redundantes em `23` grupos, majoritariamente elementos sem texto visível).
2. **Impacto nas métricas após remoção pós-hoc:**
   - **Amostra completa (`N = 300`, `115` pos., prev. `0,3833`):** $\kappa = 0,4747$ (acordo `0,7567`); `B2 F1 = 0,1138`; `B5 F1 = 0,3404` (`P=0,9231`, `R=0,2087`); `B4 PR-AUC = 0,7431` (`[0,3972; 0,8662]`); `B4` @ `0,50` `F1 = 0,4110`.
   - **Desduplicação `near_dup_group_id` primeiro item (`N = 284`, `110` pos., prev. `0,3873`):** $\kappa = 0,4563$ (`0,7465`); `B2 F1 = 0,1186`; `B5 F1 = 0,3284`; `B4 PR-AUC = 0,7537` (`[0,4163; 0,8704]`); `B4` @ `0,50` `F1 = 0,4143`. (Versão conservadora para conflitos: `109` pos., `B5 F1 = 0,3308`, `B4 PR-AUC = 0,7554`; versão inclusiva: `112` pos., `B5 F1 = 0,3235`, `B4 PR-AUC = 0,7516`).
   - **Desduplicação `(page_domain, visible_text)` não vazios (`N = 288`, `111` pos., prev. `0,3854`):** $\kappa = 0,4544$; `B2 F1 = 0,1176`; `B5 F1 = 0,3259`; `B4 PR-AUC = 0,7530` (`[0,4135; 0,8704]`).
   - **Desduplicação `(page_domain, visible_text)` incluindo vazios (`N = 247`, `102` pos., prev. `0,4130`):** $\kappa = 0,4806$ (`0,7530`); `B2 F1 = 0,1273`; `B5 F1 = 0,3360`; `B4 PR-AUC = 0,7722` (`[0,4142; 0,8855]`); `B4` @ `0,50` `F1 = 0,4275`.

---

## (d) Aritmética da Incompatibilidade dos Critérios de `H3`

**Fonte rastreada:** `analysis_posthoc/outputs/h3_arithmetic.json` (derivado diretamente de `results/v2/bench_realistic.json`).

1. **Orçamento puro $N \cdot L > 200\text{ ms}$ (sem somar custo fixo de inicialização):**
   - No teto protocolado de `H3` ($L = 10{,}0\text{ ms}$): **`N >= 21` candidatos** já totalizam `210,0 ms`.
   - Na latência `p95` da Estratégia A em `terra.com.br` ($L = 4{,}04\text{ ms}$): **`N >= 50` candidatos** (`202,0 ms`).
   - Na latência `p95` agregada da Estratégia A nos 5 portais ao vivo ($L = 3{,}70\text{ ms}$): **`N >= 55` candidatos** (`203,5 ms`).
   - Na latência `p95` da Estratégia A em `100` elem. ($L = 3{,}20\text{ ms}$) e `1.300` elem. ($L = 2{,}90\text{ ms}$): **`N >= 63`** (`201,6 ms`) e **`N >= 69`** (`200,1 ms`).
   - Na média por elemento da Estratégia A nos 5 portais ao vivo ($L = 2{,}4478\text{ ms}$) e em `100` elem. ($L = 2{,}2882\text{ ms}$): **`N >= 82`** (`200,72 ms`) e **`N >= 88`** (`201,36 ms`).
   - Na latência `p95` da Estratégia B nos 5 portais ao vivo ($L = 13{,}53\text{ ms}$): **`N >= 15` candidatos** (`202,95 ms`).
2. **Escala empírica observada (regressão linear OLS sobre medianas de `100`, `300`, `800` e `1.300` elementos):**
   - **Sobrecarga mediana de página na Estratégia A:** $\text{OH}_A(N) = 106{,}20 + 2{,}1497 N\text{ ms}$, cruzando `200 ms` em `43,6` candidatos -> **`N >= 44` candidatos**.
   - **Tempo total de varredura inicial na Estratégia A:** $\text{Scan}_A(N) = 86{,}00 + 2{,}1291 N\text{ ms}$, cruzando `200 ms` em `53,5` candidatos -> **`N >= 54` candidatos**.
   - **Sobrecarga mediana na Estratégia B:** $\text{OH}_B(N) = 101{,}31 + 2{,}5773 N\text{ ms}$, cruzando `200 ms` em `38,3` candidatos -> **`N >= 39` candidatos**.
   - **Densidade real dos cinco portais ao vivo:** `lance.com.br` (`172`, média `171,8` em `6` execuções), `uol.com.br` (`313`, média `313,0`), `gazetaesportiva.com` (`331`, média `331,2`), `terra.com.br` (`439`, média `438,8`) e `ge.globo.com` (`460`, média `460,3`), todos de `3,9x` a `10,5x` acima do limite empírico de `N = 44`.

---

## (e) Experimento Opcional em `dev`: `M3` + Features de URL (`dest_path`, `rel`)

**Status:** **Concluído em execução paralela (exclusivamente em `dev`, `N = 25.844` em `59` famílias, zero contato com `reference_pool`).**  
**Script e saída rastreada:** `analysis_posthoc/dev_m3_plus_url_cv.py` -> `analysis_posthoc/outputs/dev_m3_plus_url_cv.json` (tempo total `1.121,24 s` com `6` trabalhadores em paralelo nas `24` dobras LOFO externas; linha de base `M3_baseline` lida diretamente de `results/v2/cv_nested.json` para evitar recomputação redundante).

| Modelo (somente `dev`, `weak_label`) | TP / FP | Precisão OOF [IC 95% família] | Revocação OOF | F1 OOF | PR-AUC | FPs 35 fam. neg. (`14.316`) | Fam. pos. disparadas (`24`) | Limiar mediano |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `M3_baseline` (`results/v2/cv_nested.json`) | `67 / 8` | `0,8933` [`0,3333`; `1,0000`] | `0,1301` | `0,2271` | `0,6013` | `0` | `7` | `0,999970` |
| `M3_plus_url_concat` (`M3` + `dest_path` + `rel` em TF-IDF único) | `104 / 25` | `0,8062` [`0,6069`; `0,9500`] | `0,2019` | `0,3230` | `0,7499` | `6` (`4` `fam_legalbet.pt`, `1` `fam_canaltech.com.br`, `1` `fam_futebol365.pt`) | `12` | `0,992529` |
| `M3_plus_url_blocks` (`ColumnTransformer` em blocos + bandeiras B5) | `188 / 30` | `0,8624` [`0,6713`; `0,9639`] | `0,3650` | `0,5130` | `0,8233` | `1` (`fam_futebol365.pt`) | `14` | `0,963426` |

**Leitura metodológica e ressalva de circularidade parcial:** adicionar atributos locais de URL (`dest_path`, `rel` e indicadores de rota de afiliação/patrocínio em blocos separados) elevou o `F1` OOF em `dev` de `0,2271` para `0,5130` e a `PR-AUC` de `0,6013` para `0,8233`, além de reduzir a saturação extrema do limiar (`C = 0,1` escolhido em `15/24` dobras; limiar mediano `0,963426`). Contudo, **`286/515` (`55,5%`)** dos positivos fracos de `dev` (`lf_affiliate_cloak`, além de `192` via `lf_promotional_bet_cta` e `37` via `lf_b1_domain`; a contagem `344` correspondia ao corpus total incluindo `58` itens no pool de referência) foram gerados justamente inspecionando rotas de `dest_path` e `rel="sponsored"`, motivo pelo qual esse ganho combina detecção real de afiliados camuflados com **recuperação parcial da própria regra de rotulagem fraca**. Adicionalmente, nenhuma das variantes textuais com URL atingiu a meta protocolada de precisão agregada `>= 0,90` em `dev`, surgiram falsos positivos em famílias editoriais negativas (`6` na concatenação e `1` em blocos, contra `0` em `M3`), e nenhuma variante superou o `F1 = 0,6184` da linha de base `B5` em `dev`. Este experimento permanece estritamente exploratório, sem alterar `models/model.json` nem acessar `reference_pool`.
