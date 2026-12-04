# ADR-002: Seleção do Modelo Leve (`char_wb` TF-IDF + Regressão Logística) e Prevenção de Vazamento

- **Estado:** Aceito (Fase 1; histórico preliminar V1 sucedido pelo `ADR-008` no ciclo V2/V2.1)
- **Data:** 18/11/2026
- **Decisores:** Equipe técnica do projeto
- **Nota histórica de ciclo (V1 para V2/V2.1):** Na etapa V2 (`ADR-008`), a ablação `MultinomialNB` não foi executada e o particionamento por domínio com `GroupKFold(5)` foi substituído por validação cruzada aninhada por família (24 dobras externas LOFO + 5 dobras internas `StratifiedGroupKFold`), selecionando `M3` sem `class`/`id`.

## Contexto

A proposta inicial mencionava Python, Scikit-learn e Naive Bayes, sem especificar como o modelo rodaria no navegador nem como evitar que o classificador apenas memorizasse os domínios de origem dos rótulos automáticos. Como o rótulo por supervisão distante vem da correspondência entre o domínio de destino (`href` ou `src`) e uma lista de domínios de apostas, incluir o host ou tokens da URL de destino como atributos provocaria vazamento de dados (Kaufman et al., 2012), impedindo generalização para domínios inéditos.

## Decisão

1. Definir como modelo principal `TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=20000, sublinear_tf=True, strip_accents="unicode", lowercase=True)` acoplado a `LogisticRegression(class_weight="balanced")`.
2. Manter `MultinomialNB` exclusivamente como estudo de ablação comparativa.
3. Proibir explicitamente na extração de atributos e validar por teste automatizado a ausência de: `dest_host`, `iframe_src_host`, `dest_path_tokens`, `href` e `src`.
4. Selecionar o hiperparâmetro `C` em `{0.1, 1.0, 10.0}` via `GroupKFold(n_splits=5)` agrupado por domínio da página de origem, e escolher o limiar de decisão sobre probabilidades fora de amostra visando à precisão-alvo (>= 0,90) com maior revocação possível, congelando todas as escolhas em commit antes de abrir o conjunto ouro.

## Consequências

- **Positivas:** modelo compacto (centenas de KB em JSON), inferência linear em submilissegundos no navegador, transparência de pesos por n-grama e prevenção estrutural de vazamento por domínio.
- **Negativas / Riscos:** elementos sem texto visível ou atributos textuais descritivos (banners puramente gráficos sem `alt`/`title`/`aria-label` nem texto em contêiner) não são capturados pelo modelo textual, limitação que será explicitamente medida e documentada.
