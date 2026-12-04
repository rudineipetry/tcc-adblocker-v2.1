# Auditoria Técnica e Textual da V1 (`AUDITORIA_V1.md`)

**Data:** 20/11/2026  
**Escopo auditado:** `tcc-adblocker` (V1) e `TCC_AdBlocker_Entrega_Final` (V1), inspecionados na cópia de trabalho V2 antes de qualquer experimento.

---

## (a) Números do texto sem arquivo correspondente em `results/`

A verificação cruzada de todos os valores numéricos em `tcc/capitulos/*.md` e `relatorios/*.md` contra os artefatos `results/*.json` e `results/*.csv` da V1 identificou os seguintes números sem registro direto em arquivo salvo em `results/`:

1. **`0,9089`** (`tcc/capitulos/04_resultados.md`, linha 94): probabilidade atribuída pelo classificador B4 ao item `075f41fda9c77470` (`iframe` exclusivo de B1). O arquivo `results/eval_gold.json` não persiste escores individuais e `results/error_analysis.csv` exporta apenas os 10 primeiros falsos negativos na ordem da amostra; logo, `0,9089` foi calculado externamente sem arquivo de respaldo em `results/`.
2. **`830`, `331`, `0,1309`, `0,1741`, `0,3002`, `0,2790`** (`relatorio_03_treinamento_ablacoes_e_anti_leakage.md`, Seção 5): métricas da regex B2 preliminar e revisada no subconjunto `dev` (22.497 itens). Embora reproduzíveis via script sobre `dev` (`tp=142, fp=331, fn=403, prec=0.3002, f1=0.2790`), nenhum arquivo em `results/` registra esses valores.
3. **`0,037%`** (`relatorio_04_extensao_mv3_paridade_e_latencia.md`, linha 11): razão calculada (`11 / 30.000`) sem campo explícito em `results/`.
4. **Valores de referência externa/documentação** (não derivados de `results/`, porém dependentes de citação primária): `30.000` regras estáticas/dinâmicas, `5.000` dinâmicas não seguras, `1.000` regex, `2 KB`, Chrome 101/121, `53%`/`63%` (TIC Kids Online Brasil 2025), `924` sítios e `116` páginas (Lukić; Papadopoulos, 2025; Lukić, 2024), `96,76%`, `4,55%`, `19,07%` (PERCIVAL) e `9%` (Iqbal et al., 2017).

*Observação:* Valores da curva de rejeição de Chow (`0,9854`, `99,38%`, `0,9875`, `96,97%`, `0,9937`) constam em `results/cv_summary.json` (respectivamente `accuracy_on_decided` e `coverage` para `m = 0,0`, `0,05` e `0,40`), e as probabilidades da Tabela 7 constam em `results/error_analysis.csv`.

---

## (b) Pares de domínios da mesma marca ou template entre `dev` e `gold` (`data/splits/domain_split.json`)

Na partição V1 (`66` domínios em `dev_domains` e `17` em `gold_domains`, total `83` domínios em `data/raw/crawl.jsonl.gz`), confirmaram-se vazamentos graves por pares da mesma marca e/ou mesmo template HTML/CSS entre treino (`dev`) e teste (`gold`):

| Domínio em `dev` (V1) | Elementos (`dev`) | Domínio em `gold` (V1) | Elementos (`gold`) | Tipo de parentesco confirmado | Similaridade Jaccard (classes raras `df <= 3`) |
| :--- | :---: | :--- | :---: | :--- | :---: |
| **`sportytrader.com`** | 225 | **`sportytrader.pt`** | 343 | Mesma marca e grupo editorial (`SportyTrader`, PT-BR vs. PT-PT) | `0,000` (classes utilitárias compartilhadas, mas mesma marca explícita) |
| **`academiadasapostas.com`** | 333 | **`academiadasapostasbrasil.com`** | 452 | Mesma marca e plataforma (`Academia das Apostas`, PT vs. BR) | **`0,433`** (`52` classes raras idênticas em `120` da união) |
| **`flashscore.pt`** | 1.231 | **`flashscore.com.br`** | 1.234 | Mesma marca e exatamente o mesmo template frontend (`Flashscore`) | **`0,933`** (`56` classes raras idênticas em `60` da união) |
| **`g1.globo.com`** | 759 | **`ge.globo.com`** | 644 | Mesmo grupo e infraestrutura de portal (`Globo`, mesmo domínio registrável `globo.com`) | **`0,510`** (`25` classes raras idênticas em `49` da união) |

**Confirmações específicas exigidas:**
- `sportytrader.com` (`dev`, 225 itens) e `sportytrader.pt` (`gold`, 343 itens): **confirmado**.
- `academiadasapostas.com` (`dev`, 333 itens) e `academiadasapostasbrasil.com` (`gold`, 452 itens): **confirmado**.
- `flashscore.pt`: **existe de fato** no corpus (`1.231` elementos em `dev_domains`), formando par de template quase idêntico (`Jaccard = 0,933`) com `flashscore.com.br` (`1.234` elementos em `gold_domains`).
- Adicionalmente, `g1.globo.com` (`dev`, 759 itens) e `ge.globo.com` (`gold`, 644 itens) pertencem ao mesmo domínio registrável (`globo.com`) e apresentam `Jaccard = 0,510` em classes raras.

*(Observação adicional de parentesco interno: em `dev`, `apostalegal.com` e `apostalegal.pt`, `uol.com.br` e `folha.uol.com.br`, entre outros, também formam famílias que devem ser mantidas unidas na partição V2.)*

---

## (c) Ocorrências de resíduos de IA, termos proibidos, estilo, caminhos no corpo e "português do Brasil"

### 1. Resíduos de edição por IA encontrados no texto
- `02_fundamentacao.md` L29: `"(corrigindo aqui equívocos anteriores de atribuição bibliográfica que confundiam esses dois trabalhos)"`
- `02_fundamentacao.md` L40 (Tabela 1): `"Corrige atribuição bibliográfica e motiva atributos estruturais"`

### 2. Ocorrências de `"ouro"`
- `01_introducao.md`: L43 (`**conjunto ouro**`), L50 (`**conjunto ouro**`), L52 (`**conjunto ouro**`) — `3` ocorrências.
- `02_fundamentacao.md`: L71 (`**conjunto ouro**`), L73 (`**conjunto ouro**`) — `2` ocorrências.
- `03_metodologia.md`: L52 (legenda `alt` da Figura 2: `...e conjunto ouro`) — `1` ocorrência (além do próprio texto interno da imagem `fig_02_pipeline_dados_treino.png` com `"Reserva Ouro"` / `"CONJUNTO OURO"`).
- `04_resultados.md` e `05_conclusao.md`: `0` ocorrências no texto (porém presente no título interno da imagem `results/pr_curve.png`: `"Curva Precisão-Revocação no Conjunto Ouro"`).

### 3. Ocorrências de `"Portão"` / `"Portão G3/G4/G5"`
- `03_metodologia.md`: L56 (`Portão G3`, 2 vezes), L84 (`Portão G5`), L101 (`Portão G5`) — `4` ocorrências.
- `04_resultados.md`: L15 (`Portão G3`), L56 (`Portão G5`) — `2` ocorrências.
- `05_conclusao.md`: L11 (`Portão G5`) — `1` ocorrência.
- `tcc/geradas/fig_02_pipeline_dados_treino.png`: contém `"Portão G3"`, `"Portão G4"` e `"Portão G5"` nos rótulos gráficos.
- Relatórios `01`, `02`, `03`, `05`, `06`: `14` ocorrências somadas.

### 4. Travessões (`—` U+2014 e `–` U+2013)
- `tcc/capitulos/*.md`, `docs/**/*.md`, `relatorios/*.md`: `0` ocorrências de `—` (U+2014) ou `–` (U+2013) no texto.
- `tcc/referencias.bib` L288 e L296: `--` em nomes institucionais (`CONAR -- ...`, `NIC.br -- ...`), convertidos para hífen simples `-` por `abnt_bib.py`.
- `tcc/geradas/fig_03`..`06`: sem travessões longos; apenas hífens normais em legendas.

### 5. Caminhos de arquivo no corpo dos capítulos (`01` a `05`) e pré/pós-textuais
Total de caminhos de arquivo explícitos fora do Apêndice E:
- `00_pre_textuais.md`: `2` (`L79: data/raw/`, `L82: models/model.json` na Lista de Tabelas).
- `02_fundamentacao.md`: `1` (`L3: research/protocolo_busca.md`).
- `03_metodologia.md`: `38` ocorrências (ex.: `docs/06_guia_rotulagem.md`, `extension/`, `extension/rules/ruleset_betting.json`, `src/export/build_dnr_rules.py`, `data/seeds.csv`, `docs/02_adr/005-...`, `src/labeling/...`, `data/raw/crawl.jsonl.gz`, `data/splits/domain_split.json`, `src/features/extract.py`, `models/model.pkl`, `models/model.json`, `src/eval/...`, `src/bench/browser_bench.py`, além dos links Markdown de figuras `../../tcc/geradas/...` que não devem aparecer como texto visível no corpo).
- `04_resultados.md`: `32` ocorrências (ex.: `results/blocklist_audit.json`, `data/labels/betting_domains.csv`, `results/dataset_summary.json`, `results/cv_summary.json`, `results/eval_gold.json`, `results/incremental_examples.csv`, `results/error_analysis.csv`, `results/parity_report.json`, `results/bench_latency.json`, `models/model.json`, `extension/rules/ruleset_betting.json`, além das referências de figura).
- `05_conclusao.md`: `12` ocorrências (ex.: `data/raw/crawl.jsonl.gz`, `data/labels/betting_domains.csv`, `data/labels/gold_sample.csv`, `data/labels/gold_audited_auto.csv`, `extension/dist`, `models/model.json`, `results/`, `scripts/run.py`).
- `06_apendices.md`: `22` ocorrências distribuídas pelos Apêndices A–E (devem ficar restritas ao Apêndice E conforme R7/E12).

### 6. Ocorrências de `"português do Brasil"`
- `01_introducao.md` L41 (OE1): `"...extraídos de páginas públicas em português do Brasil."`
- `02_fundamentacao.md` L55: `"Para textos curtos coletados na web em português do Brasil..."`
- `04_resultados.md` L9: `"...83 URLs públicas atuais em português do Brasil e de Portugal..."`
- `extension/manifest.json` L5 e `docs/01_escopo.md`: também mencionam `"em português do Brasil"`, embora o corpus efetivo misture PT-BR e PT-PT.

### 7. Autoelogios, construções retóricas e negrito de glossário (violando R7)
- **Autoelogio:** `integralmente` (`00` L42; `01` L31, L45, L56; `03` L32; `04` L90, L102; `05` L7, L13; `06` L58), `decisivo`/`decisivas` (`02` L61; `04` L98), `rigoroso`/`rigorosa`/`rigorosamente` (`02` L65, L87; `03` L48; `05` L44), `perfeita` (`02` L73 - tradução de Landis & Koch *almost perfect*).
- **Negrito de glossário:** `57` ocorrências nos capítulos (`**anúncio(s) de apostas**`, `**classificador**`, `**lista de domínios**`, `**elemento(s) candidato(s)**`, `**detecção incremental**`, `**conjunto ouro**`).

---

## (d) Fontes de dados e ferramentas citadas sem entrada em `tcc/referencias.bib`

1. **EasyList** (citada 4 vezes nos Capítulos 1 e 2) — sem referência bibliográfica.
2. **StevenBlack (`hosts` gambling-only)** (citada 7 vezes, base de `betting_domains.csv`) — sem referência bibliográfica.
3. **HaGeZi (`gambling medium` DNS blocklist)** (citada 5 vezes, auditoria de sobrebloqueio/cobertura) — sem referência bibliográfica.
4. **SPA/MF (Secretaria de Prêmios e Apostas do Ministério da Fazenda — Lista de empresas autorizadas `.bet.br`)** (citada 7 vezes) — sem entrada dedicada em `referencias.bib`.
5. **Internet Archive / Wayback Machine** (citada 10 vezes somando ambos os termos, fonte das 15 capturas históricas) — sem referência bibliográfica.
6. **`esbuild`** (citada 2 vezes, empacotador JS da extensão MV3) — sem referência bibliográfica.
7. **Inconsistências nas entradas existentes:**
   - `chrome2026dnr` mescla duas fontes distintas em uma única entrada (`chrome.declarativeNetRequest API and Chrome Web Store User Data Policy`) apontando apenas para a URL da API DNR.
   - `playwright2026extensions` usa `author = {{Microsoft Playwright}}` em vez de autor corporativo formal (`Microsoft Corporation`).
   - Bloqueadores comerciais citados na Seção 2.2 (`Adblock Plus`, `AdGuard`, `Stands`, `uBlock Origin` / `uBO Lite`) são mencionados via Lukić e Papadopoulos (2025), devendo ficar claro que provêm desse estudo ou receber nota/referência adequada.
