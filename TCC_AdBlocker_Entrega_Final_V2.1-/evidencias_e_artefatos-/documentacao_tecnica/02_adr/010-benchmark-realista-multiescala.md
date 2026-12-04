# ADR-010: Benchmark Realista Multi-Escala, Tarefas Longas e Revisão da Hipótese H3

- **Estado:** Aceito (Ciclo V2)
- **Data:** 20/11/2026
- **Decisores:** Equipe de pesquisa e engenharia de software do TCC

## Contexto

O benchmark preliminar da primeira versão (`browser_bench.py`) mediu `20` páginas sintéticas pequenas com apenas 3 repetições e quantidades desiguais de elementos entre Estratégias A e B, reportando sobrecarga mediana de `64,61 ms` e aceitação direta da hipótese H3. Essa simplificação mascarava o custo acumulado de extrair e vetorizar centenas de links em portais editoriais reais densos.

## Decisão

Construir e executar `src/bench/realistic_bench_v2.py` (`results/v2/bench_realistic.json`) com `n = 30` repetições pareadas iguais entre linha de base sem extensão, Estratégia A e Estratégia B sobre:
- Páginas locais **reconstruídas com elementos reais do corpus** (explicitamente rotuladas como simulações controladas, não páginas reais ao vivo) nas escalas `100`, `300`, `800` e `1.300` candidatos, mais rajada dinâmica de `200` nós via `MutationObserver`;
- Cinco portais públicos reais permitidos por `robots.txt` (`ge.globo.com`, `uol.com.br`, `gazetaesportiva.com`, `terra.com.br`, `lance.com.br`, `6` execuções cada = `30` pareadas).

Registrar obrigatoriamente tempo total de varredura, latência `p50`/`p95` por elemento, contagem e duração de *long tasks* (`> 50 ms`) via `PerformanceObserver`, e sobrecarga de página em mediana, `p95` e IIQ absolutos e relativos.

## Consequências

- **Positivas:** evidenciou empiricamente o comportamento real da extensão MV3 em escala: Estratégia A mantém `p95 <= 3,20 ms` (offline) e `3,70 ms` (portais reais) por elemento, porém gera `10` a `80` *long tasks* locais em escalas reconstruídas e ultrapassa o limite mediano de `200 ms` por página em todas as escalas (`318,5 ms` a `2.900,8 ms` offline; `1.505,7 ms` nos portais); Estratégia B zera quase todas as *long tasks* locais em páginas estáticas (`0/1/0/0`), mas eleva a latência `p95` por elemento sob contenção em portais ao vivo (`13,53 ms`) e a sobrecarga mediana (`2.054,2 ms`).
- **Negativas / Ações decorrentes:** impõe classificar H3 no texto como parcialmente aceita / refutada quanto ao custo acumulado por página e recomenda pré-filtragem lexical rápida antes da vetorização completa em trabalhos futuros.
