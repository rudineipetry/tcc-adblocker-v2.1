# Ética, Segurança na Coleta, Privacidade e Conformidade (`07_etica_conformidade.md`)

**Última atualização:** 21/11/2026 (Ciclo V2 / V2.1)

## 1. Segurança Operacional na Coleta de Dados

1. O crawler utiliza exclusivamente um **perfil descartável e isolado do Chromium** via Playwright, sem sessões autenticadas, sem histórico prévio, sem cookies persistentes e sem extensões instaladas.
2. **Proibição estrita de navegação em alvos de apostas:** o crawler nunca clica em anúncios, nunca segue cadeias de redirecionamento publicitário e nunca visita sites de apostas de quota fixa ou cassinos online.
3. O rótulo automático por supervisão distante inspeciona apenas os atributos `href` e `src` declarados estaticamente no DOM da página pública visitada.

## 2. Ética de Coleta Web (Politeness e Escala)

1. Somente **páginas públicas** acessíveis sem login (portais de notícias, esportes, comparadores e conteúdo aberto em língua portuguesa, Brasil e Portugal, além de arquivos públicos do *Internet Archive Wayback Machine*) são visitadas.
2. Respeito obrigatório às diretivas do arquivo **`robots.txt`** do domínio antes da coleta.
3. Limitação rigorosa de taxa de **no máximo 1 requisição por segundo por domínio**, em escala controlada consolidada no corpus V2 de **32.263 elementos candidatos** coletados em **83 domínios públicos**.

## 3. Privacidade e LGPD (Lei nº 13.709/2018)

Este trabalho trata exclusivamente de conteúdo editorial e publicitário público extraído de elementos HTML de sites institucionais ou jornalísticos. Ainda assim, em alinhamento aos princípios da Lei Geral de Proteção de Dados Pessoais (Lei nº 13.709/2018), especialmente finalidade, adequação e necessidade (minimização):

- o crawler **não coleta nem armazena** dados pessoais de usuários, cookies, endereços IP de visitantes, identificadores de sessão, conteúdos de formulários ou caixas de comentários privadas;
- são armazenados apenas o texto visível truncado (máximo 300 caracteres), atributos de acessibilidade (`aria_label`, `title`, `alt`), metadados estruturais do elemento DOM (`tag`, `class_tokens`, `id_tokens`, `rel`, `target`, `is_iframe`, `is_third_party`, dimensões `width`/`height`, `dom_depth` e `source_mode`) e metadados públicos estritamente segregados para partição, auditoria e linhas de base (`page_url`, `page_domain`, `dest_host`, `iframe_src_host` e `dest_path`, todos bloqueados na matriz de entrada do classificador `M3`), conforme especificado na Tabela A1 da monografia.

## 4. Conformidade com Políticas da Chrome Web Store e Arquitetura da Extensão

A extensão Manifest V3 implementa o princípio de **processamento 100% local**:

- **Zero chamadas de rede:** a extensão não realiza requisições HTTP/Fetch externas para envio de dados nem utiliza scripts remotos.
- **Zero telemetria:** nenhum evento de navegação, histórico de URLs ou estatística de página sai do navegador do usuário.
- **Permissões mínimas:** declara apenas `declarativeNetRequest` (bloqueio estático local) e `storage` (persistência local de modo de operação e limiar em `chrome.storage.local`), evitando permissões amplas desnecessárias.
- **Alinhamento ao Limited Use / User Data Policy:** caso evoluísse para publicação futura na Chrome Web Store (fora do escopo atual), a camada local atual não coleta nem transfere dados de usuário para terceiros. A eventual camada em nuvem descrita como trabalho futuro exigirá consentimento explícito (*opt-in*), envio exclusivo do recorte suspeito sem armazenamento e política de privacidade pública dedicada.
