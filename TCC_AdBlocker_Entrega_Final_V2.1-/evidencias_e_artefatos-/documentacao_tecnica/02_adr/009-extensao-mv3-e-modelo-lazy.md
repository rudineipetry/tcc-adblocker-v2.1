# ADR-009: Desacoplamento de Empacotamento na Extensão MV3 e Carregamento Sob Demanda

- **Estado:** Aceito (Ciclo V2)
- **Data:** 20/11/2026
- **Decisores:** Equipe de pesquisa e engenharia de software do TCC

## Contexto

Na versão preliminar do empacotamento (`extension/build.mjs`), o arquivo `models/model.json` (`~1 MB`) era incorporado estaticamente em três artefatos distintos: `content.js`, `service_worker.js` e `options.js`. Como consequência, abrir a página de opções exigia analisar mais de 1 MB apenas para exibir o tamanho do vocabulário e o limiar, e o *service worker* carregava o vocabulário inteiro em toda inicialização mesmo quando o usuário operava na Estratégia A. Adicionalmente, o modelo vencedor V2 (`M3`) suprimiu `class_tokens` e `id_tokens`, exigindo sincronização com `extension/src/features.js`.

## Decisão

1. Remover a importação estática de `default_model.json` de `extension/src/options.js` e `extension/src/service_worker.js`, gerando no build (`extension/build.mjs`) um metadado leve `dist/model_meta.json` (`148` bytes) e copiando `dist/model.json` (`1.027.708` bytes) apenas como recurso interno da extensão.
2. Implementar carregamento sob demanda no *service worker* via `fetch(chrome.runtime.getURL("model.json"))` disparado somente quando a Estratégia B (`CLASSIFY_BATCH`) é selecionada.
3. Propagar `feature_mode` (`"M3"`) de `models/model.json` para `extractCandidatePayload(record, featureMode)` em `extension/src/features.js` e `content.js`, preservando compatibilidade com `"M1"` em suítes unitárias anteriores e validando paridade em `157` vetores (`maxDiff = 1,05e-15`).

## Consequências

- **Positivas:** redução de `options.js` de `1.085.831` B para `2.614` B (`-99,76%`) e de `service_worker.js` de `1.090.796` B para `8.128` B (`-99,25%`), redução total de `33,27%` em `dist/`, e aprovação na suíte Vitest (`9/9`) e E2E real no Chromium.
- **Negativas / Custos:** a primeira requisição da Estratégia B em uma sessão fria do *service worker* incorre na leitura assíncrona inicial do JSON (`cacheada` em memória para lotes subsequentes).
