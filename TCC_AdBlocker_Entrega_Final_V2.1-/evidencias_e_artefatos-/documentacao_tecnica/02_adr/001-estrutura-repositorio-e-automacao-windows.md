# ADR-001: Estrutura do Repositório, Automação Multiplataforma e Exportação DOCX

- **Estado:** Aceito (Fase 1)
- **Data:** 18/11/2026
- **Decisores:** Equipe técnica do projeto (sujeito à validação dos autores no Portão G1)

## Contexto

O projeto exige organização rigorosa separando documentação, pesquisa bibliográfica, redação do TCC, dados, código Python, extensão Manifest V3 e testes automatizados. Durante o diagnóstico de ambiente na estação Windows de desenvolvimento (`18/11/2026`), constatou-se que Python `3.12`, `uv`, Node `v24`, `npm` e `git` estão disponíveis, porém GNU `make` e `pandoc` não estão instalados nativamente no PATH do Windows. Adicionalmente, os autores solicitaram versões em formato `.docx` para edição e revisão no Google Drive.

## Decisão

1. Adotar exatamente a árvore de diretórios `tcc-adblocker/` especificada no plano técnico do TCC.
2. Manter o `Makefile` completo na raiz para compatibilidade com Linux, macOS e Git Bash, e fornecer o script equivalente `scripts/run.py` em Python puro para execução idêntica no PowerShell/CMD do Windows.
3. Implementar o gerador `src/tcc_build/export_docx.py` utilizando `python-docx` para produzir arquivos `.docx` formatados dentro de `tcc/build/` (volume completo do TCC, capítulos individuais e espelhos de `docs/`) sem dependência obrigatória de binário externo do `pandoc`, preservando a compatibilidade caso `pandoc` seja usado posteriormente.

## Consequências

- **Positivas:** execução reproduzível de `setup`, `test`, `lint` e `tcc` em máquina Windows limpa sem exigir privilégios administrativos para instalar ferramentas externas; arquivos `.docx` prontos para upload imediato no Google Drive.
- **Negativas / Riscos:** pequenas diferenças visuais entre estilos gerados por `python-docx` e um modelo institucional Word da UCDB deverão ser ajustadas manualmente no Word/Google Docs após o recebimento do template oficial (item bloqueante do Portão G0).
