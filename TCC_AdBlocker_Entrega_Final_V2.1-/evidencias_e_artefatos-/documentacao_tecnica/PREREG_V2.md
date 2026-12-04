# Pré-Registro Formal do Protocolo Experimental V2 (`PREREG_V2.md`)

**Versão:** 2.0 (Pré-experimentos da Fase 1 a 5)  
**Data de congelamento:** 20/11/2026  
**Semente global determinística:** `42`  
**Escopo:** Estudo exploratório de classificador textual local para links e chamadas promocionais de apostas em língua portuguesa (Brasil e Portugal), executado em extensão Google Chrome Manifest V3.

---

## 1. Regras de Isolamento e Integridade (R3, R4, R5)

1. Nenhuma escolha de partição, remoção de atributos, hiperparâmetro, limiar ou regra heurística consulta métricas de qualquer conjunto de referência (V1 ou V2). Todas as decisões de modelagem baseiam-se exclusivamente em validação cruzada aninhada por família dentro do conjunto de desenvolvimento V2 (`dev`).
2. O conjunto de referência V1 (`data/labels/gold_audited_auto.csv`, padrão prata auditado por script) é utilizado apenas no experimento diagnóstico de vazamento entre irmãos (`T05`), rotulado como **diagnóstico, não confirmatório**, sem influenciar nenhuma decisão de T04 a T12.
3. O conjunto de referência humano V2 (`N = 300`) será avaliado uma única vez por versão congelada de modelo, somente após consenso humano duplo cego (`labels_r1.csv`, `labels_r2.csv` e `gold_consensus.csv`), protegido por arquivo de trava (`lock`).

---

## 2. Partição por Famílias de Marca e Template (T04)

Para eliminar o vazamento entre variantes de marca/domínio observado na V1 (`sportytrader.com`/`.pt`, `academiadasapostas.com`/`brasil.com`, `flashscore.pt`/`.com.br`, `g1.globo.com`/`ge.globo.com`):

1. Constrói-se o grafo de famílias pela união de:
   - **Parentesco de marca/grupo editorial** (`data/splits/brand_map.csv`);
   - **Similaridade estrutural de template HTML/CSS**: índice de Jaccard `>= 0,50` entre conjuntos de `class_tokens` presentes em no máximo `3` domínios do corpus.
2. Os componentes conexos definem famílias indivisíveis. Nenhuma família pode cruzar `dev` e o pool de referência V2.
3. Seleção determinística (`seed = 42`) do pool de referência: famílias com `>= 10` positivos fracos são embaralhadas e adicionadas até o pool conter `>= 4` famílias positivas e entre `25%` e `40%` dos positivos fracos totais; em seguida, adicionam-se famílias exclusivamente negativas até atingir aproximadamente `20%` dos elementos totais do corpus.

---

## 3. Amostragem Estratificada com Probabilidade de Inclusão (T07)

1. A partir do pool de referência V2, extrai-se amostra cega de **`N = 300`** elementos em dois estratos disjuntos:
   - **Estrato aleatório (`n_random = 100`):** amostragem aleatória simples sem reposição sobre todo o pool de referência;
   - **Estrato de triagem neutra (`n_triage = 200`):** seleção aleatória sobre os itens restantes que satisfazem critérios neutros de contexto/posicionamento/metadados comerciais sem reutilizar léxico específico de apostas nem listas de palavras de `weak_audit.py` ou `audit_holdout.py` (ex.: presença de atributo `rel` comercial/externo como `sponsored`/`nofollow`/`noopener`, abertura em nova aba `_blank`, subdocumentos `iframe`, botões/cartões em `container` com link curto, presença de símbolo monetário/percentual ou chamadas genéricas de ação como `"ver"`, `"abrir"`, `"saiba mais"`, `"clique"`, `"acessar"`, `"conferir"`, `"garantir"`).
2. Registra-se a probabilidade de inclusão `pi` de cada item para cálculo do estimador ponderado de Horvitz-Thompson (1952) e projeção em prevalência natural.
3. O arquivo entregue aos rotuladores (`gold_v2_sample_blind.csv`) contém apenas identificador opaco, ordem embaralhada e atributos inspecionáveis do DOM, ocultando estrato, `pi`, família, escores do modelo e rótulos automáticos.

---

## 4. Configurações Candidatas e Critério de Seleção em CV Aninhada (T08, T09, T10)

Todas as candidatas compartilham o vetorizador `TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=20000, sublinear_tf=True, strip_accents="unicode", lowercase=True, norm="l2", smooth_idf=True)` e `LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)`, mantendo estritamente proibidos `dest_host`, `iframe_src_host`, `dest_path`, `dest_path_tokens`, `href`, `src`, `page_url` e `page_domain`:

- **M1 (Configuração V1 completa):** concatenação de `visible_text` (até 300 chars), `aria_label` (120), `title` (120), `alt` (120), `class_tokens` (120) e `id_tokens` (80).
- **M2 (Filtragem de tokens utilitários CSS/Tailwind/layout):** idêntica a M1, removendo de `class_tokens` e `id_tokens` padrões utilitários tipo Tailwind e tokens genéricos de layout/grade antes da vetorização (aplicada de modo idêntico em Python e JavaScript).
- **M3 (Sem `class` e `id`):** concatenação restrita a `visible_text`, `aria_label`, `title` e `alt`, omitindo integralmente `class_tokens` e `id_tokens`.

**Protocolo de validação cruzada aninhada (exclusiva em `dev` V2):**
- **Loop externo:** Leave-One-Family-Out para cada família positiva de `dev` (pareada com partição determinística `GroupKFold` das famílias negativas de `dev`, de modo que todas as famílias positivas sejam avaliadas uma por dobra externa e todo o conjunto `dev` receba predição estritamente fora da amostra).
- **Loop interno:** dentro do treino de cada dobra externa, `GroupKFold` por família para escolher `C ∈ {0,1; 1,0; 10,0}` e o limiar operacional `t` que atinge precisão OOF interna `>= 0,90` com revocação `>= 0,05` (piso de suporte quando há `>= 20` positivos na dobra), maximizando **F1** nesse ponto factível (caso nenhuma dupla `(C, t)` atinja `0,90` na dobra interna, seleciona-se o ponto de maior precisão com revocação `>= 0,05` ou maior F1 como fallback).
- **Critério de seleção final entre `{M1, M2, M3}`:** sobre as predições OOF agregadas do loop externo da CV aninhada, seleciona-se a configuração que atingir **precisão OOF `>= 0,90` e revocação OOF `>= 0,05` com maior F1 OOF**. Se nenhuma atingir precisão `>= 0,90`, seleciona-se a de maior precisão com revocação `>= 0,05` (e F1 como desempate). Em caso de empate exato de F1 (diferença `< 1e-6`), o desempate favorece **M1**.
- **Ablação exploratória M4 (T09):** remoção de nomes explícitos de marcas de operadoras de apostas no texto da configuração vencedora, executada exclusivamente para relato interpretativo, nunca selecionável para o modelo congelado.

---

## 5. Linhas de Base Congeladas para Avaliação

- **B1 (Lista de domínios):** correspondência DNS (exata/subdomínio) de `dest_host`/`iframe_src_host` na lista consolidada (`betting_domains.csv`), proxy offline da Camada 1 DNR (a qual não bloqueia `main_frame`).
- **B2 (Regex textual):** expressão regular congelada (`DEFAULT_BETTING_KEYWORD_PATTERN`) aplicada exatamente sobre os campos textuais seguros (`visible_text`, `aria_label`, `title`, `alt`, `class_tokens`, `id_tokens`).
- **B3 (Sistema híbrido):** união lógica `B1 OU B4`.
- **B4 (Classificador ML V2):** modelo vencedor (`M1`, `M2` ou `M3`) treinado no `dev` V2 inteiro com hiperparâmetro `C` e limiar congelados em `results/v2/freeze.json`.
- **B5 (Regras determinísticas de URL/link de afiliação — novo na V2):** correspondência de padrões de rota de redirecionamento de afiliados em `dest_path` (`/go/`, `/ir/`, `/r/`, `/out/`, `/visit/`, `/visit-offer/`, `/affiliate/`, `/redirect/`, `/book/`, `tracker.aspx`, `affiliateid=`, `affid=`, `btag=`, `clickid=`), encurtadores conhecidos (`lance.top`, `timao.me`) ou atributo `rel` contendo `sponsored` (sinais não disponíveis ao classificador B4).

---

## 6. Critérios Formais de Aceitação de Hipóteses (V2)

Aplicados exclusivamente após a avaliação única sobre o conjunto de referência humano consensual V2 (`gold_consensus.csv`) e o benchmark realista V2 (`T14`):

- **H1 (Precisão sob incerteza amostral — Wilson 95%):**
  - Calculada na referência humana consensual V2 (reportando estimativa pontual, estimativa ponderada por `pi` via Horvitz-Thompson, prevalência natural projetada e intervalo de confiança de Wilson a 95%, Wilson, 1927):
  - **Aceita:** limite inferior do IC de Wilson 95% da precisão `>= 0,90`.
  - **Inconclusiva:** estimativa pontual da precisão `>= 0,90`, porém limite inferior do IC de Wilson 95% `< 0,90`.
  - **Refutada:** estimativa pontual da precisão `< 0,90`.
- **H2 (Detecção incremental sobre B1 — Clopper-Pearson 95%):**
  - Calculada sobre os positivos humanos da referência V2 não detectados por B1, com IC exato binomial de Clopper-Pearson a 95% (Clopper; Pearson, 1934):
  - **Aceita:** limite inferior do IC de Clopper-Pearson 95% da detecção incremental `> 0`.
  - **Inconclusiva:** estimativa pontual `> 0`, porém limite inferior igual a `0` por tamanho amostral insuficiente.
  - **Refutada:** estimativa pontual `<= 0`.
- **H3 (Custo computacional no Chrome MV3):**
  - Idêntica à V1 quanto aos critérios principais: latência `p95 < 10,0 ms` por elemento candidato e sobrecarga mediana de carregamento de página `< 200 ms`.
  - Medida em benchmark realista multi-escala (100, 300, 800 e 1.300 candidatos reconstruídos do corpus + rajada de 200 nós via `MutationObserver`, mínimo de 30 repetições por cenário para Estratégia A e B), relatando adicionalmente métricas exploratórias de custo total por página (tempo total da varredura inicial, contagem/duração de *long tasks* `> 50 ms`, p50, p95, IQR e valores absolutos e relativos).
