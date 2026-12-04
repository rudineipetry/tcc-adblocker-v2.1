# ADR-004: Independência do Critério de Rotulagem frente ao Cenário Regulatório

- **Estado:** Aceito (Fase 1)
- **Data:** 18/11/2026
- **Decisores:** Equipe técnica do projeto

## Contexto

Em 18/11/2026, o cenário regulatório brasileiro para apostas de quota fixa encontra-se em transição jurídica: a Lei nº 14.790/2023 regulamentou a modalidade e impôs regras publicitárias, enquanto a Medida Provisória nº 1.394/2026 (editada em 25/09/2026 e prorrogada por 60 dias pelo Congresso Nacional) proibiu a exploração e publicidade dessas apostas, sendo objeto de Ações Diretas de Inconstitucionalidade no Supremo Tribunal Federal (STF).

## Decisão

Desvincular integralmente a definição operacional de "anúncio de apostas", a utilidade técnica do classificador e os critérios de avaliação da vigência futura ou queda da MP 1.394/2026. O problema de pesquisa é definido pelo conteúdo comercial e pela mecânica de indução à aposta presente no elemento da página, descrevendo a legislação apenas como contexto histórico datado (consulta em 18/11/2026).

## Consequências

- **Positivas:** o TCC mantém validade técnica e defensabilidade em banca independentemente de a MP 1.394/2026 ser convertida em lei, rejeitada pelo Congresso ou julgada inconstitucional pelo STF.
- **Negativas / Riscos:** caso a MP reduza drasticamente o volume de anúncios abertos em portais brasileiros durante a coleta piloto (Portão G3), será acionado o Plano B documentado (análise de cobertura de listas de filtros em sites brasileiros e classificador complementar).
