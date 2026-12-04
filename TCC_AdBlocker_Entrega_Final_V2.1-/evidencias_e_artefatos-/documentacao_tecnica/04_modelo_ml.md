# Especificação do Modelo de Aprendizado de Máquina (`04_modelo_ml.md`)

**Última atualização:** 21/11/2026 (Ciclo V2 / V2.1)  
**Estado:** Congelado em V2 e preservado intacto na V2.1 (`feature_mode = "M3"`, `C = 10,0`, `use_structural = false`, limiar congelado `0,999978`, exportado em `models/model.json`)  
**Referência de implementação:** `scikit-learn==1.7.2`

## 1. Formulação do Problema

Classificação binária de elementos candidatos extraídos do DOM (`a`, `iframe` e contêineres com link) em:
- `1` (`anúncio de apostas`): elemento que promove, direciona ou solicita engajamento em plataforma de apostas esportivas, cassino online ou loteria de apostas de quota fixa.
- `0` (`negativo`): navegação comum, publicidade de outros segmentos ou conteúdo jornalístico/informativo legítimo sobre apostas que não constitua anúncio.

## 2. Representação de Atributos (Features)

### 2.1 Entrada Textual Concatenada

Cada elemento candidato na configuração selecionada **`M3`** gera uma string normalizada composta pelo texto visível colapsado (máximo de 300 caracteres) concatenado aos tokens dos campos textuais de acessibilidade (`aria_label`, `title` e `alt`, truncados respectivamente em 120, 120 e 120 caracteres) via `src/features/modes_v2.py` e `extension/src/features.js::extractCandidatePayload`. Nas candidatas de ablação `M1` e `M2`, testaram-se também `class_tokens` (120) e `id_tokens` (80), posteriormente suprimidos em `M3` por degradarem a precisão entre famílias. Os atributos `rel` e `target` não integram a string textual concatenada e são reservados exclusivamente para triagem estrutural e linha de base `B5` (e na ablação estrutural da etapa preliminar).

Embora o extrator da extensão leia localmente `href`/`data-href`/`src` para calcular a flag estrutural `is_third_party`, caminhos e domínios de URL permanecem bloqueados no vetorizador de `M3` por escolha deliberada de desenho para generalização entre famílias de domínios.

### 2.2 Vetorizador Principal

Configuração fixada no `scikit-learn==1.7.2`:
- `TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=20000, sublinear_tf=True, strip_accents="unicode", lowercase=True, norm="l2", smooth_idf=True, use_idf=True)`

### 2.3 Atributos Estruturais Complementares (Avaliados Apenas no Ciclo Preliminar V1)

Na etapa preliminar V1, avaliou-se em ablação ("texto + estrutura", `lr_text_struct`) a concatenação ao vetor TF-IDF de 6 variáveis binárias numéricas listadas abaixo. No ciclo V2 e no modelo congelado (`M3`, `use_structural = false`), esses 6 atributos estruturais **não integram** nenhuma das configurações candidatas (`M1`, `M2` ou `M3`, todas com `structural_features = []`), permanecendo registrados apenas para rastreabilidade da implementação de extração compartilhada:
1. `is_iframe`: `1` se a tag for `iframe`, `0` caso contrário.
2. `is_third_party`: `1` se o host declarado do recurso diferir do domínio da página anfitriã, `0` caso contrário. (Flag booleana sem revelar o domínio.)
3. `is_standard_banner_size`: `1` se largura e altura renderizadas corresponderem (com tolerância de +-5 px) a formatos publicitários padrão (`300x250`, `728x90`, `320x50`, `160x600`, `970x250`, `300x600`, `320x100`), `0` caso contrário.
4. `has_sponsored_or_nofollow`: `1` se `rel` contiver `sponsored` ou `nofollow`, `0` caso contrário.
5. `opens_new_tab`: `1` se `target == "_blank"`, `0` caso contrário.
6. `has_ad_token_in_attrs`: `1` se tokens locais de `class` ou `id` contiverem marcadores estruturais genéricos (`ad`, `ads`, `banner`, `promo`, `patrocinado`, `publi`, `sponsor`, `sponsored`), `0` caso contrário.

### 2.4 Campos Estritamente Proibidos como Atributos

Para evitar vazamento do mecanismo de supervisão distante (ADR-002), os seguintes campos são exclusivos de rotulagem/partição e bloqueados por teste automatizado no extrator de atributos:
- `dest_host`
- `iframe_src_host`
- `dest_path`
- `dest_path_tokens`
- `href`
- `src`
- `page_url`
- `page_domain`

## 3. Modelos Avaliados e Seleção Final (CV Aninhada por Família V2)

- **Modelo selecionado (`M3`, `feature_mode="M3"`, sem `class`/`id`):** `LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)` escolhido na validação cruzada aninhada por família (24 dobras LOFO externas e 5 dobras internas `StratifiedGroupKFold` em `dev`, precisão OOF `0,8933` contra rótulos fracos, revocação OOF `0,1301`, `F1 = 0,2271`, `PR-AUC = 0,6013` e `0` FPs nas `35` famílias negativas). No ajuste completo sobre `dev`, selecionou-se `C = 10,0` e limiar congelado em `0,999978`.
- **Alternativas com estilo (`M1` e `M2`):** `M1` (com `class` e `id`) obteve precisão OOF `0,7373` (`F1 = 0,2749`) e `M2` (sem classes utilitárias CSS) obteve `0,6949` (`F1 = 0,2591`), ambas descartadas por vazamento/degradação entre famílias.
- **Ablação interpretativa (`M4`, mascaramento de nomes de marca):** reduziu a precisão OOF de `0,8933` (`M3`) para `0,6634` (`34` FPs vs. `8`), apenas para diagnóstico interpretativo.
- **Regra de rejeição opcional (Chow, 1970):** discutida apenas conceitualmente como frente futura em faixas de incerteza.

## 4. Esquema do Artefato `models/model.json`

O arquivo JSON exportado (validado contra `models/model.schema.json`) contém:
- `format_version`: `"1.0.0"`
- `sklearn_version`: versão exata do `scikit-learn` usada no treino
- `created_at_utc`: timestamp ISO-8601
- `seed`: `42`
- `train_data_sha256`: hash SHA-256 do arquivo/split de treino
- `model_type`: `"logistic_regression"`
- `vectorizer`:
  - `analyzer`: `"char_wb"`
  - `ngram_range`: `[3, 5]`
  - `lowercase`: `true`
  - `strip_accents`: `"unicode"`
  - `sublinear_tf`: `true`
  - `norm`: `"l2"`
  - `smooth_idf`: `true`
  - `vocabulary`: dicionário `{termo: indice_inteiro}`
  - `idf`: lista de floats na ordem dos índices
- `structural_features`: lista ordenada com nomes dos atributos estruturais (vazia se modelo apenas texto)
- `classifier`:
  - `coef`: lista de floats `[w_0, ..., w_{d-1}]`
  - `intercept`: float `b`
  - `threshold`: float congelado na validação
- `metadata`: métricas de validação cruzada, `C` escolhido, data do congelamento.

## 5. Estratégia de Paridade Matemática Python x JavaScript

A implementação JavaScript (`extension/src/classifier.js`) reproduz passo a passo o comportamento de `sklearn/feature_extraction/text.py` (`scikit-learn==1.7.2`):
1. `lowercase`: conversão para minúsculas antes da remoção de acentos.
2. `strip_accents="unicode"`: normalização `NFKD` e remoção de marcas combinantes Unicode, equivalente a `unicodedata.combining` em Python.
3. `_char_wb_ngrams`: substituição de sequências `\s\s+` por um espaço único, divisão por espaços em tokens não vazios, envolvimento de cada palavra com espaço nas bordas (`" " + w + " "`) e iteração por code points (`Array.from`) respeitando a condição exata de parada em palavras curtas (`offset == 0` após a primeira janela).
4. `sublinear_tf`: substituição da contagem `tf > 0` por `1 + Math.log(tf)`.
5. Ponderação `idf`: multiplicação pelo vetor `idf` armazenado (`ln((1 + n) / (1 + df)) + 1`).
6. Normalização L2: divisão da norma euclidiana somente sobre o bloco TF-IDF textual (antes da eventual concatenação das features estruturais escaladas/binárias, replicando exatamente o `ColumnTransformer` ou `hstack` do Python).
7. Predição: cálculo de `z = b + sum(w_i * x_i)` e `p = 1 / (1 + Math.exp(-z))` (com proteção contra overflow numérico).
8. Teste de paridade (`make parity`): diferença absoluta máxima `< 1e-6` em pelo menos 100 amostras reais e casos sintéticos extremos (acentos, maiúsculas, espaços múltiplos, palavras curtas, emojis e string vazia).
