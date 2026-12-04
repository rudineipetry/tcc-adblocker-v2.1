# Arquitetura do Sistema (`03_arquitetura.md`)

**Última atualização:** 21/11/2026 (Ciclo V2 / V2.1)  
**Estado:** Finalizado (extensão Chrome MV3 empacotada em `extension/dist`, Estratégia A embarcada e Estratégia B sob demanda via `fetch`, modelo `M3` exclusivamente de texto visível e acessibilidade com `11` regras DNR)  
**Escopo:** Arquitetura de execução local (MV3), pipeline offline de dados e treino por famílias disjuntas, fluxo de desenvolvimento e visão conceitual de trabalho futuro em nuvem.

## 1. Arquitetura em Execução no Navegador (Camada Local MV3)

A extensão opera localmente no navegador do usuário, sem chamadas externas e sem telemetria. A camada de rede estática (`declarativeNetRequest`, 11 regras compactando 5.385 domínios, excluindo `main_frame`) atua antes do carregamento de subrecursos cujo domínio consta na lista configurada, enquanto o content script analisa elementos candidatos no DOM que não foram bloqueados na rede usando o modelo linear textual `M3` (`feature_mode = "M3"`, sem `class`/`id` e com exclusão deliberada de atributos de URL como escolha de desenho) embutido no bundle (Estratégia A) ou consultado sob demanda no *service worker* via `fetch` de `model.json` (Estratégia B). Embora `features.js` inspecione localmente `href`/`data-href`/`src` para apurar `is_third_party`, esses endereços não alimentam o vetorizador de `M3`.

![Arquitetura da camada local MV3](../tcc/geradas/fig_01_arquitetura_local.png)

```mermaid
flowchart LR
    U[Página Web Carregada no Chrome] --> DNR{Camada 1: declarativeNetRequest\nRegras estáticas de domínios}
    DNR -- Recurso corresponde à lista --> B1[Requisição de rede bloqueada\nantes do download]
    DNR -- Recurso ou link não bloqueado --> DOM[DOM renderizado e mutações\nMutationObserver com debounce]
    DOM --> EXT[Extração de Candidatos\na, iframe, contêineres com link\nApenas texto visível e atributos locais]
    EXT --> FEAT[Pré-processamento JS\nlowercase + NFKD + char_wb 3..5\nTF-IDF L2 exclusivamente textual]
    FEAT --> CLF[Classificador Linear\nRegressão Logística em model.json]
    CLF --> DEC{Probabilidade >= Limiar\nconfigurado em chrome.storage?}
    DEC -- Sim, Modo Ocultar --> HIDE[Oculta ou colapsa elemento no DOM]
    DEC -- Sim, Modo Observação --> MARK[Marca elemento com borda/atributo\npara auditoria e benchmark]
    DEC -- Não --> PASS[Mantém elemento intacto]
```

## 2. Pipeline Offline de Dados, Rotulagem e Treinamento

![Pipeline offline de dados, rotulagem e treino](../tcc/geradas/fig_02_pipeline_dados_treino.png)

```mermaid
flowchart TD
    S[data/seeds.csv\nSites públicos PT-BR] --> CR[Crawler Playwright\nPerfil descartável, 1 req/s, robots.txt]
    CR --> RAW[data/raw/*.jsonl.gz\nSnapshots + manifest SHA-256]
    RAW --> SPLIT[Partição por Famílias\n76 famílias: 59 dev / 17 pool]
    SPLIT --> DEV[Famílias de Desenvolvimento]
    SPLIT --> GOLD_S[Pool de Referência]

    DEV --> WLABEL[Supervisão Fraca e Quase Duplicatas\n25.844 itens em dev]
    WLABEL --> AUDIT[Amostra Ruído N=100\nPreparada, não executada]
    DEV --> CV[CV Aninhada por Família\n24 dobras LOFO + 5 internas]
    CV --> TRAIN[Treino Final M3 C=10,0 limiar 0,999978]
    TRAIN --> PKL[models/model.pkl]
    TRAIN --> JSON[models/model.json + SHA-256]
    JSON --> PAR[Teste de Paridade Python x JS\n157 vetores, diff < 1e-6]

    GOLD_S --> SAMP[Amostragem Estratificada c/ pi\n300 elementos: gold_v2_sample_blind.csv]
    SAMP --> HUM[Dupla Rotulagem Cega + Adjudicação\nR1 autor. / R2 autor -> gold_consensus.csv]
    HUM --> GOLD[Conjunto Consensual Travado\neval_v2.lock]
    JSON --> EVAL[Avaliação Única B1..B5\nscripts/run.py eval_v2]
    GOLD --> EVAL
    EVAL --> RES[results/v2/*.json, *.csv, figuras]
```

## 3. Fluxo de Desenvolvimento e Integração Contínua

```mermaid
flowchart LR
    DEV_CODE[Alteração em src/ ou extension/] --> LINT[ruff check + format]
    LINT --> PYTEST[pytest: regras, vazamento, splits, métricas]
    PYTEST --> JEST[vitest: features e classificador JS]
    JEST --> PARITY[make parity: Python vs JS < 1e-6]
    PARITY --> BUILD[esbuild: empacota extension/dist]
    BUILD --> E2E[Playwright E2E: MV3 em fixtures locais]
```

## 4. Camada Multimodal em Nuvem (Bloco Tracejado: Apenas Trabalho Futuro)

Conforme delimitação de escopo (`docs/01_escopo.md`), a versão implementada neste TCC **não envia dados para servidores externos**. O diagrama abaixo ilustra exclusivamente o desenho conceitual avaliado no Capítulo 5 como trabalho futuro: ativação opcional (*opt-in*), envio restrito a elementos na faixa ambígua (rejeição de Chow), intermediação obrigatória por backend próprio (para não expor chaves de API na extensão) e ausência de armazenamento persistente.

![Camada multimodal em nuvem como trabalho futuro](../tcc/geradas/fig_03_camada_nuvem_futuro.png)

```mermaid
flowchart LR
    CLF_LOCAL[Classificador Local\nRegressão Logística] --> ZONE{Faixa de Decisão\nRegra de Rejeição}
    ZONE -- Alta confiança positiva --> ACT[Bloqueia / Oculta localmente]
    ZONE -- Alta confiança negativa --> KEEP[Libera localmente]
    ZONE -. Faixa ambígua + Opt-in explícito .-> GW[Backend Próprio Intermediário\nSem chaves de API na extensão\nZero armazenamento]
    GW -. Recorte textual ou captura do elemento .-> VLM[Modelo Multimodal em Nuvem]
    VLM -. Veredito binário .-> ACT
    style GW stroke-dasharray: 5 5
    style VLM stroke-dasharray: 5 5
```
