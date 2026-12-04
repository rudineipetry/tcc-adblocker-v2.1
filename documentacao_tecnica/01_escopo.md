# Definição de Escopo, Objetivos e Hipóteses (`01_escopo.md`)

**Estado:** Atualizado para o ciclo V2 / V2.1 (`PREREG_V2.md` e revisão documental V2.1)  
**Data:** 21/11/2026

## 1. Identificação do Trabalho

- **Instituição:** Universidade Católica Dom Bosco (UCDB), Curso de Engenharia de Computação, Campo Grande, MS.
- **Autores:** João Lucas Dantas de Paula; Rudinei Petry Maggioni.
- **Orientador:** Edvaldo Francisco Freitas Lima.
- **Título original:** "AdBlocker Inteligente: Segurança Digital contra Anúncios Prejudiciais na Internet".
- **Título oficial do TCC (V2.1):** "AdBlocker Inteligente: estudo exploratório de classificador textual local para links e chamadas promocionais de apostas em extensão para o Google Chrome".

## 2. Pergunta de Pesquisa

> Um classificador local leve, treinado sem usar o domínio de destino como atributo, detecta anúncios de apostas que as listas de domínios não cobrem, com precisão aceitável e custo computacional compatível com a navegação?

## 3. Objetivo Geral

Desenvolver e avaliar uma camada local de detecção de anúncios de apostas, composta por regras de domínio e classificador de texto leve, implementada como extensão Manifest V3 (MV3) para o navegador Google Chrome.

## 4. Objetivos Específicos

1. Definir operacionalmente "anúncio de apostas" e construir um conjunto de dados híbrido com elementos candidatos de páginas web em língua portuguesa (Brasil e Portugal), agrupando variantes em famílias disjuntas de domínios (`OE1`).
2. Treinar um classificador leve (TF-IDF de n-gramas de caracteres + regressão logística) sob validação cruzada aninhada por família sem `class`/`id` (`M3`) e com exclusão deliberada do domínio de destino e tokens de URL como escolha de desenho (`OE2`).
3. Avaliar o classificador congelado frente a lista de domínios, regex e regras de URL (`B1..B5`) sobre amostra estratificada cega com probabilidade de inclusão conhecida (`N = 300`), rotulada pelos autores (`R1`) e (`R2`) com adjudicação consensual (`OE3`).
4. Medir a detecção incremental sobre a lista de domínios, a taxa de falsos positivos, a dependência lexical de marcas e a latência de execução no navegador em escalas realistas e portais ao vivo (`OE4`).
5. Implementar o protótipo funcional em extensão Chrome Manifest V3 com operação local e sem telemetria (`OE5`).

*(Nota de alinhamento ao Capítulo 1 e Capítulo 5 da monografia: a arquitetura conceitual da camada multimodal em nuvem *opt-in* permanece fora dos objetivos específicos `OE1` a `OE5`, figurando exclusivamente na Seção 5.4 de Trabalhos Futuros.)*

## 5. Hipóteses Protocoladas por Hash (`PREREG_V2.md`)

As hipóteses abaixo foram congeladas localmente no repositório em `PREREG_V2.md` antes dos experimentos V2:

- **H1 (Precisão):** o classificador atinge limite inferior de Wilson 95% `>= 0,90` na precisão do conjunto de referência humano quando operado no limiar congelado (inconclusiva se estimativa pontual `>= 0,90` com limite inferior `< 0,90` ou ausência de disparos `0/0`).
- **H2 (Detecção incremental):** o classificador obtém limite inferior de Clopper-Pearson 95% `> 0` sobre positivos perdidos pela lista `B1` (baseline nominal fraco em links `<a>` *first-party*).
- **H3 (Custo computacional):** a inferência local apresenta latência p95 < 10 ms por elemento candidato avaliado e impõe sobrecarga mediana de carregamento de página inferior a 200 ms (critérios conjuntamente incompatíveis acima de poucas dezenas de elementos sob varredura exaustiva).

*Nota de integridade científica:* uma hipótese refutada pelas medições experimentais, quando devidamente investigada e documentada, constitui resultado científico válido e será relatada integralmente.

## 6. Delimitação (Dentro vs. Fora do Escopo)

| Dimensão | Dentro do Escopo (Versão Atual do TCC) | Fora do Escopo (Apenas Trabalhos Futuros) |
| :--- | :--- | :--- |
| Plataforma | Google Chrome, arquitetura Manifest V3 (MV3) | Outros navegadores (Firefox, Safari, Edge mobile), publicação pública na Chrome Web Store |
| Idioma e recorte | Páginas web públicas em língua portuguesa (PT-BR e ampliação lusófona/histórica via Plano B no `ADR-005`) | Outros idiomas ou redes sociais fechadas autenticadas |
| Modalidade de entrada | Texto visível e atributos estruturais do DOM (`a`, `iframe`, contêineres) | Análise visual de imagem, vídeo, SVG complexo ou `<canvas>` |
| Categoria alvo | Anúncios de apostas online / apostas de quota fixa | Malware, phishing genérico, golpes financeiros diversos, anúncios comerciais comuns |
| Arquitetura de IA | TF-IDF de caracteres (`char_wb`, 3 a 5) + Regressão Logística 100% local (`M3`, sem `class`/`id` e com exclusão deliberada de URL como escolha de desenho) | Deep learning local (CNNs/Transformers) e camada em nuvem multimodal ("modo ultra", apenas bloco tracejado em Trabalhos Futuros) |
| Operação e métricas | Avaliação offline em snapshots e latência medida no navegador em páginas de teste/amostra | Painel estatístico histórico, evasão de scripts anti-adblock, avaliação longitudinal com usuários finais |

## 7. Independência frente ao Contexto Regulatório

Na data de consulta **18/11/2026**, a Medida Provisória nº 1.394/2026 (editada em 25/09/2026 e prorrogada por 60 dias pelo Congresso Nacional) proíbe a exploração, oferta, intermediação e publicidade de apostas de quota fixa no Brasil, encontrando-se sob contestação judicial no Supremo Tribunal Federal (STF).

Por decisão de projeto (ADR-004), este trabalho **não depende da manutenção ou conversão em lei da MP 1.394/2026**. A categoria-alvo é definida por critérios de conteúdo promocional e mecânica de apostas (com base conceitual na Lei nº 14.790/2023 e no Anexo X do CONAR), permitindo que a abordagem técnica permaneça válida tanto em cenário de proibição vigente quanto em cenário de eventual retorno à publicidade regulada ou de operação de plataformas clandestinas.
