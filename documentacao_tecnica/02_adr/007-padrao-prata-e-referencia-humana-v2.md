# ADR-007: Separação do Padrão Prata V1, Amostragem Estratificada com Peso pi e Trava da Referência Humana V2

- **Estado:** Aceito (Ciclo V2)
- **Data:** 20/11/2026
- **Decisores:** Equipe de pesquisa e auditoria metodológica do TCC

## Contexto

Na versão inicial, o conjunto avaliado por `gold_audited_auto.csv` apoiou-se em auditoria por expressões regulares, gerando circularidade metodológica quando confrontado com um classificador textual (`padrão prata`), além de utilizar amostra enriquecida léxica sem pesos explícitos de inclusão para inferência populacional.

## Decisão

1. Restringir os rótulos automáticos da V1 ao papel exclusivamente diagnóstico de vazamento entre irmãos (`results/v2/diagnostico_irmaos.json`), declarando-os no texto como referência auditada automaticamente (padrão prata) não confirmatória.
2. Gerar amostra cega estratificada V2 (`N = 300`, `src/labeling/sample_v2.py`) exclusivamente a partir do pool de 17 famílias (`M = 6.419`): `100` itens aleatórios simples sem reposição e `200` itens sorteados no subconjunto restante elegível por critério estrutural neutro ($K = 1.728$: `is_third_party == 1`, `is_iframe == 1`, `target == '_blank'`, `rel` não patrocinado ou `tag == 'container'`), sem reutilizar vocabulário de `weak_audit.py` ou `audit_holdout.py`.
3. Registrar em arquivo segregado fora do alcance dos rotuladores (`data/splits/gold_v2_sampling_meta.csv`) a probabilidade exata de inclusão $\pi_i$ pela distribuição hipergeométrica (`0,015579` fora da triagem; `0,131319` na triagem; $\sum \pi_i = 300,0$), subsidiando o estimador de Horvitz-Thompson e projeções bayesianas em prevalência natural em `src/eval/stats.py` (Wilson 1927, Clopper-Pearson 1934, Hanley-Lippman-Hand 1983, *bootstrap* por família).
4. Bloquear a execução confirmatória (`scripts/run.py eval_v2`) com exigência de arquivos reais `labels_r1.csv`, `labels_r2.csv` e `gold_consensus.csv` e geração imediata de trava (`data/labels/eval_v2.lock`), impedindo fabricação sintética ou múltiplas consultas ao conjunto de referência.

## Consequências

- **Positivas:** elimina circularidade entre heurísticas e métricas finais, garante anonimização cega na interface `labeling_tool.html` (`id,label,uncertain,note`) e quantifica incerteza amostral e de prevalência.
- **Negativas / Custos:** a conclusão confirmatória das hipóteses H1 e H2 permanece explicitamente condicionada à execução da dupla rotulagem cega humana fora do escopo automatizável por código.
