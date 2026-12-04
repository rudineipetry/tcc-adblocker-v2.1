# Adblocker Inteligente: Classificador Textual Local para Links e Chamadas Promocionais de Apostas em Chrome MV3

Repositório oficial do Trabalho de Conclusão de Curso (TCC) apresentado ao curso de graduação da **Universidade Católica Dom Bosco (UCDB)**.

* **Autores:** João Lucas e Rudinei
* **Orientador:** Prof. Edvaldo Francisco Freitas Lima
* **Ano:** 2026

---

## Sobre o Projeto

Este projeto investiga a detecção local de links e chamadas promocionais de apostas de quota fixa e cassinos online (*bets*) em páginas web em língua portuguesa (Brasil e Portugal), operando **100% no navegador do usuário** sob a arquitetura **Google Chrome Manifest V3**, sem envio de histórico de navegação ou conteúdo de páginas para servidores externos (em conformidade com a LGPD).

### Arquitetura em Duas Camadas
1. **Camada 1 — Bloqueio Declarativo de Rede (`declarativeNetRequest`):** Compacta **5.385 domínios** conhecidos de apostas em **11 regras estáticas** aplicadas a subrecursos (`sub_frame`, `script`, `image`, `xmlhttprequest`, `ping` e `other`), preservando a navegação editorial principal (`main_frame`).
2. **Camada 2 — Classificação Textual Local no DOM (`Content Script`):** Analisa elementos candidatos (`<a>`, `<iframe>` e contêineres clicáveis) e mutações dinâmicas (`MutationObserver`) utilizando vetorização **TF-IDF de n-gramas de caracteres (3–5)** combinada com **Regressão Logística**. Por escolha deliberada de desenho, o domínio e o caminho da URL de destino são ocultados do modelo, avaliando exclusivamente o texto visível e metadados de acessibilidade (`aria-label`, `title` e `alt`).

---

## Principais Resultados Experimentais (Protocolo `PREREG_V2`)

* **Prevenção de Vazamento por Famílias:** Agrupamento dos 83 domínios coletados (32.263 elementos brutos; 25.652 grupos únicos) em **76 famílias conexas indivisíveis** (59 para desenvolvimento e 17 inéditas para referência final), eliminando o vazamento entre sites irmãos de mesma marca ou layout.
* **Desenvolvimento (Validação Cruzada Aninhada):** O modelo restrito exclusivamente a texto visível e acessibilidade (**M3**) alcançou **89,33% de precisão** fora da amostra (contra 73,73% com classes CSS), registrando **0 falsos positivos** nos 14.316 links de 35 famílias puramente jornalísticas.
* **Avaliação Humana Cega (300 itens inéditos):** Na amostra estratificada avaliada às cegas pelos autores (115 positivos e 185 negativos), o classificador congelado (**B4 / M3**) obteve **PR-AUC de 0,7431** (frente à linha de base de 0,3833), demonstrando alta capacidade de ordenação. As regras determinísticas de rotas de afiliados (**B5**) atingiram **92,31% de precisão** e **F1 de 0,3404**.
* **Engenharia e Desempenho no Chromium MV3:** Redução superior a **99%** nos artefatos carregados na interface de opções e inicialização do *service worker*, paridade numérica exata entre Python e JavaScript (diferença máxima de $1,05 \times 10^{-15}$) e latência unitária por elemento de **2,90 a 3,70 ms** no percentil 95 na Estratégia A embarcada.

---

## Como Instalar e Testar a Extensão no Google Chrome

1. **Baixe o repositório:**
   * Clique no botão verde **`<> Code`** no topo desta página e selecione **`Download ZIP`**.
   * Extraia o arquivo `.zip` em uma pasta no seu computador.
2. **Abra o gerenciador de extensões do Chrome:**
   * Digite `chrome://extensions` na barra de endereços do Google Chrome e pressione **Enter**.
3. **Ative o Modo do Desenvolvedor:**
   * No canto superior direito da tela, ative a chave **Modo do desenvolvedor** (*Developer mode*).
4. **Carregue a extensão:**
   * Clique no botão **Carregar sem compactação** (*Load unpacked*) no canto superior esquerdo.
   * Selecione a pasta da extensão dentro do diretório extraído (onde está localizado o arquivo `manifest.json`).
5. **Modos de Operação:**
   * Clique no ícone da extensão na barra do navegador para alternar entre o **Modo Observação** (destaca elementos detectados com borda tracejada) e o **Modo Ocultar** (remove visualmente o elemento da página).

---

## Como Citar

```bibtex
@misc{tcc_adblocker_mv3_2026,
  author = {João Lucas and Rudinei},
  title = {Adblocker Inteligente: Estudo Exploratório de Classificador Textual Local para Links e Chamadas Promocionais de Apostas em Extensão para o Google Chrome},
  school = {Universidade Católica Dom Bosco (UCDB)},
  year = {2026},
  note = {Orientador: Prof. Edvaldo Francisco Freitas Lima}
}
