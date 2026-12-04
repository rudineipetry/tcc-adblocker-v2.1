# Diagnóstico Inicial do Projeto e Consolidação Histórica (`00_diagnostico.md`)

**Nota de status (V2.1):** Registro histórico da Fase 0 / etapa preliminar V1 (`18 a 20/11/2026`), sucedido pelos protocolos e correções das etapas V2 (`AUDITORIA_V1.md`, `PREREG_V2.md`) e V2.1 (`FINDINGS.md`, `CHANGELOG.md`).  
**Data do diagnóstico inicial:** 18/11/2026  
**Última atualização histórica V1:** 20/11/2026 (consolidado antes do ciclo V2/V2.1)  
**Responsável técnico:** Engenharia e redação assistida

## 1. Inventário do Material Recebido

Na inspeção inicial do diretório de trabalho (`D:\Documentos\GU\Antigravity\Pessoal\João`), verificou-se que **a pasta encontrava-se totalmente vazia**. Não foram localizados:

- arquivo de rascunho anterior do TCC (`.docx`, `.pdf` ou `.md`);
- figuras ou fluxogramas exportados;
- código-fonte prévio de extensão ou scripts Python;
- datasets coletados, planilhas de rótulos ou arquivos de modelo (`.pkl`).

Consequentemente, nenhum artefato legado foi reutilizado: toda a infraestrutura de coleta, rotulagem, treinamento, extensão Chrome MV3, diagramas e monografia foi desenvolvida do zero de forma auditável nas Fases 1 a 11, evitando o carregamento ou a distribuição de modelos `pickle` de origem não auditada.

## 2. Mapeamento e Resolução dos Defeitos Conhecidos do Rascunho Anterior

Embora o arquivo original não estivesse presente no repositório, o briefing técnico do projeto listou dez defeitos estruturais e metodológicos no rascunho dos autores. A tabela abaixo registra cada problema identificado no diagnóstico inicial, a confirmação técnica obtida e a solução integralmente executada até 20/11/2026.

| # | Defeito reportado no briefing | Status de verificação (20/11/2026) | Ação corretiva executada |
| :--- | :--- | :--- | :--- |
| 1 | Objetivos prometem implementação, treino e avaliação, mas o texto é apenas revisão e a conclusão admite fase teórica | **Resolvido integralmente** | Redação da Metodologia como protocolo executável e implementação completa de coleta, treino, extensão MV3, benchmark e avaliação nos Capítulos 3 a 5 |
| 2 | "Anúncio nocivo" nunca é definido; literatura citada trata de bloqueio genérico e rastreamento | **Resolvido integralmente** | Substituição por definição operacional precisa de "anúncio de apostas" com critérios de inclusão, exclusão e 10 exemplos (`docs/06_guia_rotulagem.md`) |
| 3 | Python e Scikit-learn listados sem explicar execução na extensão em JavaScript | **Resolvido integralmente** | Exportação determinística para `models/model.json` e reimplementação exata do vetorizador e classificador em JS com paridade `< 1e-6` (`1,39e-16` medido) |
| 4 | Manifest V3 (MV3) não é discutido | **Resolvido integralmente** | Inclusão de subseção específica na Fundamentação (`2.2`) sobre `declarativeNetRequest`, limites de 30.000 regras estáticas e 1.000 regex, e restrições locais |
| 5 | Critério de inclusão cita 2015 a 2026, mas artigos são de 2015 a 2017; resumo alega revisão sistemática sem protocolo | **Resolvido integralmente** | Revisão bibliográfica estruturada com protocolo registrado e 31 referências verificadas (incluindo Percival 2020, AdGraph 2020, WebGraph 2022, CookieGraph 2023, Rossi & Nairn 2024, Lukić & Papadopoulos 2025) |
| 6 | Possível atribuição errada: Gugelmann et al. (2015) citado para análise estática de JavaScript | **Confirmado via verificação primária (PETS 2015) e corrigido** | Gugelmann et al. (2015) (*An Automated Approach for Complementing Ad Blockers' Blacklists*) analisa fluxos HTTP/rede, enquanto análise estática de JS por AST é de Iqbal et al. (2017) (*The Ad Wars*). Citações corrigidas em todo o texto |
| 7 | Resumo traz estatística de mercado publicitário sem fonte e nenhum resultado | **Resolvido integralmente** | Remoção de estatísticas não verificadas em fonte primária; preenchimento de todas as métricas experimentais rastreadas diretamente aos arquivos em `results/` |
| 8 | Estatística atribuída à Statista/CETIC trata de anúncios inadequados em geral, não especificamente de apostas | **Resolvido com fonte oficial** | Substituição com dado verificado da **TIC Kids Online Brasil 2025 (Cetic.br / NIC.br)**, que registrou 53% dos usuários de 11 a 17 anos expostos a divulgação de apostas na internet |
| 9 | Seções "Métodos de Síntese" e "Métodos de Caracterização" são rótulos estranhos à computação; "Resultados" repete literatura; fluxograma isolado descreve sistema inexistente | **Resolvido integralmente** | Reestruturação completa conforme ABNT NBR 14724:2024 e Engenharia de Computação, separando Metodologia executada (Capítulo 3) e Resultados reais (Capítulo 4) |
| 10 | Agradecimentos em primeira pessoa com dois autores; sites listados como referências sem tratamento; formatação inconsistente | **Resolvido integralmente** | Padronização para voz impessoal e plural nos pré-textuais, 31 referências tratadas conforme ABNT NBR 6023:2025 em `referencias.bib` e compilação única ABNT em `.docx` |

## 3. Diagnóstico de Ambiente Técnico (Verificado em 18/11/2026 e mantido em 20/11/2026)

- **Sistema operacional da estação de trabalho:** Windows.
- **Ferramentas presentes:** Python `3.12.14` (ambiente `uv`, `scikit-learn==1.7.2`), `uv 0.12.21`, Node.js `v24.20.0`, `npm`, `git`.
- **Ferramentas ausentes no sistema:** `pandoc` e GNU `make`.
- **Solução adotada (ADR-001):** `Makefile` padrão compatível com ambientes Unix/Git Bash acompanhado de `scripts/run.py` em Python puro, além do gerador nativo de `.docx` via `python-docx` (`src/tcc_build/export_docx.py`) para compilação reproduzível no Windows.

## 4. Resolução dos Itens do Portão G0 (Consolidado em 20/11/2026)

Todos os sete itens levantados no Portão G0 inicial tiveram encaminhamento formal documentado até o encerramento das Fases 1 a 11:

1. **Título e escopo:** Na etapa preliminar V1, registrados em `docs/01_escopo.md` sob o título preliminar `"AdBlocker Inteligente: classificador local leve para detecção de anúncios de apostas, complementar a listas de filtros, em extensão para o Google Chrome"` (sucedido na V2.1 pelo título oficial da monografia em `docs/01_escopo.md`), com recorte atualizado pelo Plano B em português (Brasil, Portugal e capturas históricas pré-MP nº 1.394/2026) nos `ADR-004` e `ADR-005`.
2. **Cronograma de entrega final:** Monografia e seis relatórios técnicos compilados e sincronizados em 20/11/2026 para submissão à banca examinadora.
3. **Política sobre uso de IA:** Transparência integral registrada em `docs/08_registro_uso_ia.md` e declarada nos Capítulos 3, 4 e 5, separando suporte técnico de engenharia da ratificação humana.
4. **Manual e formatação ABNT/UCDB:** Monografia estruturada segundo ABNT NBR 14724:2024, NBR 10520:2023, NBR 6023:2025, NBR 6024 e NBR 6028, gerada em volume único por `src/tcc_build/export_docx.py` com verificação automatizada da ordem OOXML em `tests/test_docx_build.py`.
5. **Ambiente reprodutível:** Execução integral padronizada e testada em Windows com Python 3.12 (`uv`), Node.js v24 (`npm`) e Chromium/Playwright por meio de `scripts/run.py`.
6. **Acesso e verificação bibliográfica:** Todas as `31` referências citadas no texto foram verificadas em fontes primárias abertas e DOIs, registradas em `research/registro_referencias.csv` e acompanhadas de `31` fichas individuais em `research/fichas/`.
7. **Equipe de rotulagem (Portão G4):** Os `200` itens da amostra cega estratificada (`data/labels/gold_sample.csv`) permanecem congelados com a ferramenta local `src/labeling/labeling_tool.html` para ratificação independente externa por dois avaliadores humanos; durante o ciclo experimental automatizado, a avaliação seguiu auditoria operacional determinística desacoplada (`data/labels/gold_audited_auto.csv`) registrada em `results/kappa_gold_status.json`, sem fabricar concordância humana artificial.

## 5. Consolidação Histórica da Etapa Preliminar V1 (20/11/2026)

Ao término das Fases 1 a 11 da versão preliminar V1, os dez defeitos iniciais do briefing haviam sido encaminhados; posteriormente, a auditoria metodológica (`AUDITORIA_V1.md`) motivou a reconstrução por famílias disjuntas em V2 (`PREREG_V2.md`) e o saneamento de integridade científica em V2.1 (`FINDINGS.md`, `TCC_V2.1.docx`).
