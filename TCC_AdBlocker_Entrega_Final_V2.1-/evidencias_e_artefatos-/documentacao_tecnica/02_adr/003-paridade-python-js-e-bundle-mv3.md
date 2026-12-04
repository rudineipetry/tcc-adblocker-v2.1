# ADR-003: Paridade Determinística Python x JavaScript e Empacotamento MV3

- **Estado:** Aceito (Fase 1; revisado no ciclo V2/V2.1 pelos `ADR-009` e `ADR-010`)
- **Data:** 18/11/2026
- **Decisores:** Equipe técnica do projeto
- **Nota histórica de ciclo (V1 para V2/V2.1):** A seção de revisão experimental abaixo (`64,61 ms` em 20 páginas sintéticas) preserva o registro histórico da Fase 9 da V1, tendo sido sucedida na V2/V2.1 pela refatoração *lazy* (`ADR-009`, paridade `1,0547e-15` em `157` vetores) e pelo benchmark realista multi-escala (`ADR-010`, refutando H3 quanto ao custo acumulado por página).

## Contexto

Modelos treinados em Python com `scikit-learn` costumam ser serializados em `.pkl`, formato inseguro para distribuição e incompatível com execução nativa em content scripts JavaScript de uma extensão Google Chrome Manifest V3 (MV3), que proíbe código remoto, `eval` e dependências pesadas fora do pacote local.

## Decisão

1. Restringir `models/model.pkl` exclusivamente à reprodução controlada do experimento em Python, nunca carregando pickles de origem externa.
2. Exportar o modelo final para `models/model.json` com metadados, parâmetros exatos do vetorizador (`vocabulary`, `idf`), coeficientes lineares, intercepto, limiar congelado e hash SHA-256 dos dados de treino.
3. Reimplementar em `extension/src/classifier.js` o pré-processamento (`lowercase` seguido de `strip_accents="unicode"` via normalização NFKD e remoção de marcas combinantes), a extração `_char_wb_ngrams` (copiada fielmente do código-fonte da versão fixada `scikit-learn==1.7.2` com manipulação por code points Unicode via `Array.from`), escala `sublinear_tf` (`1 + ln(tf)`), ponderação IDF, normalização L2 e regressão logística.
4. Exigir em integração contínua (`make parity` / `pytest`) paridade entre Python e JS com diferença máxima de probabilidade `< 1e-6` e lista exata de n-gramas em pelo menos 100 exemplos reais somados a casos sintéticos extremos.
5. Na Fase 9, comparar por medição empírica a estratégia (A) modelo embutido no bundle do content script com `esbuild` versus (B) classificação em lote via mensagens ao service worker, registrando a escolha final em revisão deste ADR.

## Consequências

- **Positivas:** operação 100% local, zero chamadas de rede, compatibilidade estrita com a política CSP do Manifest V3 e garantia matemática de que o modelo avaliado em Python é idêntico ao executado no Chrome.
- **Negativas / Riscos:** qualquer alteração de parâmetros do `TfidfVectorizer` no Python exige atualização sincronizada do exportador JSON e do motor JS, protegida pelo teste automático de paridade.


## Revisão Experimental (Fase 9 - 20/11/2026)

Após medição empírica em 20 páginas locais (3 repetições em Chromium automatizado via `src/bench/browser_bench.py`, com `models/model.json` real de 1.007,6 KB em `results/bench_latency.json`), registraram-se:
- **Estratégia A (`content_bundle`):** p50 = `2,60 ms`, p95 = `4,70 ms`, média = `2,87 ms` (n = 121 avaliações).
- **Estratégia B (`service_worker`):** p50 = `2,67 ms`, p95 = `3,78 ms`, média = `2,80 ms` (n = 31 amostras).
- **Sobrecarga mediana de carregamento:** `64,61 ms` (`87,88 ms` para `152,50 ms`, muito abaixo do limite de ~200 ms).

Decisão final: consolidar a **Estratégia A (`content_bundle`)** como padrão da extensão por já atender com folga à meta H3 (`p95 < 10 ms`) sem depender do ciclo de suspensão/despertar de *service workers* em MV3 nem incorrer em serialização IPC para lotes completos de DOM, mantendo a Estratégia B selecionável em `options.html`.
