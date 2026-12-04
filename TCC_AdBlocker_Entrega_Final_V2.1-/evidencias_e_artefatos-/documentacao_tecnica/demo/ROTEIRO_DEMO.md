# Roteiro de Demonstração Offline da Extensão MV3

Este roteiro conduz a demonstração ao vivo do protótipo *AdBlocker Inteligente* em ambiente totalmente local e controlado, utilizando exclusivamente conteúdo sintético (`demo_sintetica.html`) e sem requisições a domínios externos reais.

## Pré-requisitos

1. Extensão empacotada via `npm run build:ext` (diretório de saída gerado com `manifest.json`, `content.js`, `service_worker.js`, `options.html`, `options.js`, `model.json`, `model_meta.json` e `rules/ruleset_betting.json`).
2. Navegador Google Chrome ou Chromium com suporte a Manifest V3.

## Passo 1: Carregar a extensão sem compactação

1. Abrir `chrome://extensions` no navegador.
2. Ativar o **Modo do desenvolvedor** no canto superior direito.
3. Clicar em **Carregar sem compactação** e selecionar a pasta de distribuição da extensão (`extension/dist`).
4. Confirmar que o item aparece ativo e sem erros de manifesto ou *service worker*.

## Passo 2: Servir a página de demonstração em localhost

Como extensões MV3 não atuam sobre `file://` sem permissão explícita nas configurações do navegador, iniciar um servidor HTTP local mínimo na porta `8765`:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory demo
```

Acessar `http://127.0.0.1:8765/demo_sintetica.html` no Chrome/Chromium.

## Passo 3: Observar detecção vs. preservação editorial (Modo Observação)

1. Na configuração padrão (**Modo Observação**), verificar que:
   - Os elementos editoriais e negativos difíceis (`#nav-inicio`, `#hard-neg-mp`, `#editorial-rodada`, `#varejo-legitimo`) recebem `data-tcc-bet-score`, mas **não** recebem borda tracejada vermelha nem atributo `data-tcc-bet-detected="true"`.
   - Os cartões promocionais sintéticos não listados em lista DNS (`#demo-ad-direct` e `#demo-ad-card`) recebem `data-tcc-bet-detected="true"` e borda visual vermelha tracejada em tempo real.

## Passo 4: Demonstrar mutação dinâmica do DOM (`MutationObserver`)

1. Clicar no botão **Injetar anúncio dinâmico** no painel lateral da página sintética.
2. Após a janela de *debounce* (`150 ms`), confirmar que o novo elemento `#demo-ad-dynamic` é avaliado e marcado automaticamente sem recarregar a página.

## Passo 5: Alternar entre Modo Ocultar e Estratégia B (*Service Worker*)

1. Abrir a página **Opções** da extensão (botão direito no ícone -> Opções, ou via `chrome://extensions` -> Detalhes -> Opções da extensão).
2. Confirmar que o rodapé exibe os metadados lidos de `model_meta.json` (número de n-gramas, modo `M3` e limiar congelado) sem carregar o vetorizador completo na página de opções.
3. Selecionar **Modo Ocultar**, clicar em **Salvar configurações** e recarregar `http://127.0.0.1:8765/demo_sintetica.html`: os anúncios sintéticos passam a receber `display: none !important`.
4. Opcionalmente, selecionar **Estratégia B: Lotes no Service Worker**, recarregar e verificar no inspetor do *service worker* o carregamento sob demanda de `model.json` e a manutenção de decisões idênticas ao modo embutido.
