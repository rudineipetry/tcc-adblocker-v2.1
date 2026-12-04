# ADR-006: Partição por Famílias de Marca e Similaridade de Template

- **Estado:** Aceito (Ciclo V2)
- **Data:** 20/11/2026
- **Decisores:** Equipe de pesquisa e auditoria metodológica do TCC

## Contexto

A auditoria da primeira versão (`AUDITORIA_V1.md`) comprovou quatro pares de domínios irmãos cruzando treino (`dev`) e avaliação (`gold`): `sportytrader.com` e `sportytrader.pt`; `academiadasapostas.com` e `academiadasapostasbrasil.com`; `flashscore.pt` (`1.231` itens) e `flashscore.com.br` (`1.234` itens, Jaccard `0,9333` em classes CSS raras); e `g1.globo.com` e `ge.globo.com` (Jaccard `0,5102`, mesmo domínio registrável `globo.com`). No experimento diagnóstico sobre o padrão prata da V1 (`results/v2/diagnostico_irmaos.json`, apenas diagnóstico conforme `PREREG_V2.md`), remover esses quatro irmãos reduziu os acertos do classificador V1 de `11/35` (`F1 = 0,4783`) para `6/35` (`F1 = 0,2927`) em limiar fixo e `3/35` (`F1 = 0,1579`) após recalibração.

## Decisão

Substituir a partição simples por nome DNS por um particionamento indivisível em **famílias conexas**, definidas pela união de:
1. Parentesco explícito de marca ou grupo editorial (`data/splits/brand_map.csv`);
2. Similaridade estrutural de template HTML/CSS definida por índice de Jaccard `>= 0,50` entre conjuntos de tokens `class` presentes em no máximo três domínios do corpus.

Aplicando o algoritmo determinístico (`seed = 42`) em `src/train/family_split.py`, os 83 domínios do corpus V2 (`32.263` elementos após expansão Wayback) agruparam-se em 76 famílias (`59` em `dev`, com `25.844` itens e `515` positivos fracos; `17` em `reference_pool`, com `6.419` itens = `19,90%` e `311` positivos fracos = `37,65%`).

## Consequências

- **Positivas:** elimina vazamento por variantes regionais e templates compartilhados entre desenvolvimento e avaliação; estabelece a família como unidade independente para validação cruzada e intervalos *bootstrap*.
- **Negativas / Custos:** reduz o número de grupos positivos independentes (`24` famílias positivas em `dev` e `6` no pool de referência), tornando mais evidentes os limites reais de generalização e alargando intervalos de confiança entre conglomerados.
