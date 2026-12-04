# Protocolo Experimental Preliminar V1 (`05_protocolo_experimental.md`)

**Nota de status (V2.1):** Registro histórico do protocolo preliminar V1 (`18/11/2026`), sucedido integralmente pelo protocolo congelado localmente por hash da etapa V2 em `PREREG_V2.md` (SHA-256 `3a157165b76dead20531684f83b4da3739ce3d7cf8878d5c01d0f3fc888703ea`, sem registro externo), que substituiu divisão 80/20 por famílias conexas, `GroupKFold` por CV aninhada LOFO e `~20 páginas` pelo benchmark multi-escala.  
**Data histórica V1:** 18/11/2026  
**Seed global:** `42`

## 1. Hipóteses e Critérios de Decisão

- **H1 (Precisão):** Precisão >= 0,90 no conjunto ouro para o limiar escolhido na validação cruzada.
- **H2 (Detecção incremental):** Detecção incremental > 0 sobre a lista de domínios (B1).
- **H3 (Latência e sobrecarga):** Latência p95 < 10 ms por elemento candidato e sobrecarga mediana de carregamento de página inferior a ~200 ms.

Qualquer recalibração numérica motivada pelos dados do piloto (Portão G3) será registrada em ADR antes do congelamento final e antes de qualquer contato com o conjunto ouro.

## 2. Coleta, Partição e Proteção contra Vazamento

1. **Piloto (1 hora):** ~10 sites brasileiros de notícias, esportes, entretenimento e portais gerais. Critério go/no-go (Portão G3): se a extrapolação indicar menos de ~300 positivos em 100 a 200 páginas, aciona-se o Plano B (cobertura de listas de filtros em sites brasileiros e classificador complementar).
2. **Coleta principal:** meta de >= 300 positivos, >= 3.000 negativos e >= 60 domínios públicos em português do Brasil, incluindo negativos difíceis (notícias sobre apostas, análises esportivas, promoções comerciais legítimas).
3. **Partição por domínio (`data/splits/`):** 80% dos domínios para desenvolvimento e 20% reservados para amostragem do conjunto ouro. Proibido que elementos de um mesmo domínio apareçam simultaneamente em treino e teste.
4. **Auditoria de ruído no desenvolvimento:** inspeção manual de amostra dos positivos automáticos e dos negativos automáticos com maior pontuação do modelo preliminar para estimar ruído de supervisão distante (falsos negativos por rastreadores intermediários e eventuais falsos positivos).

## 3. Validação, Congelamento e Linhas de Base (Baselines)

1. No conjunto de desenvolvimento (80% dos domínios), executa-se `GroupKFold(n_splits=5)` agrupado por domínio para selecionar `C` em `{0.1, 1.0, 10.0}` e escolher o limiar que atinge precisão >= 0,90 com maior revocação fora da amostra.
2. Antes da abertura do conjunto ouro (Portão G5), congelam-se em commit Git:
   - o modelo treinado (`models/model.pkl` e `models/model.json`) e seu hash;
   - o limiar escolhido;
   - a lista de domínios (B1);
   - o conjunto de expressões regulares por palavras-chave (B2), redigido preferencialmente por integrante da equipe que não ajustou os pesos do classificador;
   - as hipóteses H1, H2 e H3.
3. **Comparação no conjunto ouro (rótulo humano consensual):**
   - **B1:** lista de domínios isolada (correspondência em `href` / `src` declarado);
   - **B2:** regex de palavras-chave isolada;
   - **B3:** sistema híbrido (`B1 OU classificador`);
   - **B4:** classificador isolado.

## 4. Métricas e Plano Estatístico

- **Métricas principais (não utilizar acurácia como métrica principal devido ao desbalanceamento):**
  - Precisão, Revocação e F1 da classe positiva;
  - Área sob a curva Precisão-Revocação (PR-AUC), conforme Saito e Rehmsmeier (2015);
  - Taxa de Falsos Positivos (FPR) global e estratificada nos negativos difíceis;
  - Matriz de confusão completa;
  - **Detecção incremental:** `(positivos que B1 perde e o classificador detecta) / (total de positivos que B1 perde)`.
- **Métricas separadas no conjunto ouro:** reportar separadamente o estrato aleatório (prevalência natural) e o estrato enriquecido (garantia de poder estatístico nos positivos), declarando explicitamente o viés de amostragem.
- **Incerteza estatística:** intervalos de confiança de 95% calculados via bootstrap estratificado por domínio (1.000 reamostragens de domínios).
- **Sinais de alerta a investigar antes de aceitar resultados:** F1 > 0,95 suspeito em partição não agrupada; ganho incremental acompanhado de explosão de falsos positivos; positivos concentrados em poucos domínios.
- **Análise qualitativa de erros:** inspeção comentada de 10 falsos positivos e 10 falsos negativos (ou todos os disponíveis, caso haja menos de 10).
- **Desempenho computacional:** `performance.now()` por elemento (p50 e p95) em ~20 páginas locais/snapshot, tamanho de `model.json` em KB e mediana de 3 execuções do tempo de carregamento com e sem extensão.
