# ADR-008: Protocolo Congelado por Hash, Validação Cruzada Aninhada e Seleção do Modo M3

- **Estado:** Aceito (Ciclo V2)
- **Data:** 20/11/2026
- **Decisores:** Equipe de pesquisa e auditoria metodológica do TCC

## Contexto

Com a separação por famílias, verificou-se o risco de atributos `class_tokens` e `id_tokens` memorizarem classes utilitárias de CSS/Tailwind ou assinaturas específicas dos sítios de desenvolvimento em prejuízo da precisão em domínios novos. Adicionalmente, era necessário formalizar antes de qualquer experimento a regra de seleção entre candidatos, as linhas de base (`B2` e `B5`) e os critérios formais das hipóteses.

## Decisão

1. Congelar `PREREG_V2.md` no repositório antes dos experimentos (SHA-256 `3a157165b76dead20531684f83b4da3739ce3d7cf8878d5c01d0f3fc888703ea`, commit `2d26ae5`).
2. Avaliar em validação cruzada aninhada exclusivamente sobre `dev` V2 (`24` dobras externas LOFO sobre famílias positivas pareadas com negativas; `StratifiedGroupKFold(5)` interno para `C` e limiar): `M1` (V1 completo), `M2` (remoção de tokens utilitários CSS/Tailwind) e `M3` (exclusivo de `visible_text`, `aria_label`, `title` e `alt`), além das linhas de base `B2` e `B5` (regras determinísticas de rota/parâmetro de afiliação e `rel=sponsored`).
3. Acatar deterministicamente o vencedor da regra protocolada em `PREREG_V2.md`: `M3` atingiu precisão OOF de `0,8933` contra rótulos fracos (`67/75`, `0` FPs nas `35` famílias negativas, revocação `0,1301`), superando `M1` (`0,7373`) e `M2` (`0,6949`), sendo treinado no `dev` V2 inteiro (`C = 10,0`, limiar `0,999978`).
4. Conduzir ablação exploratória interpretável `M4` (mascaramento de marcas de operadoras no texto): a queda de precisão para `0,6634` (`34` FPs contra `8` em `M3`) e a presença de `8/30` tokens de marca no topo positivo são relatadas explicitamente sem alterar a seleção de `M3`.

## Consequências

- **Positivas:** seleção 100% livre de vazamento do conjunto de referência e diagnóstico transparente tanto dos ganhos de precisão de `M3` sobre editoriais quanto de sua dependência de nomes explícitos de operadoras.
- **Negativas / Riscos:** a exclusão de `class` e `id` reduz a revocação agregada (`0,1301` em desenvolvimento) sobre links curtos dependentes de contexto visual ou rotas afiliadas (onde `B5` obteve `0,5806` de revocação).
