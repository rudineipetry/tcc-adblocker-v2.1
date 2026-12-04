# Dados Curados V2, Consenso Humano e Trava de Avaliação

- **Rótulos cegos individuais (`labels_r1.csv`, `labels_r2.csv`):** `300` itens rotulados por Rudinei (`R1`, autor) e João (`R2`, autor) sobre `gold_v2_sample_blind.csv` (`kappa = 0,4747`, `PABAK = 0,5133`, `227` acordos e `73` divergências).
- **Sessão de consenso (`labels_consensus_divergences.csv`, `gold_consensus.csv`):** adjudicação conjunta dos `73` itens divergentes consolidando `300` rótulos finais (`115` positivos e `185` negativos).
- **Trava única (`eval_v2.lock`):** garante avaliação única e imutável do modelo congelado `M3`.
- **Partição V2 e metadados amostrais:** `brand_map.csv` e `brand_split.json` descrevem as `76` famílias disjuntas sobre `83` domínios; `_restrito_pos_rotulagem/` guarda estratos e probabilidades de inclusão `pi` para uso no estimador de Horvitz-Thompson.
