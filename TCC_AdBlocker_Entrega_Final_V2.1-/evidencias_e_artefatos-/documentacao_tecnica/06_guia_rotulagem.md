# Guia Operacional de Rotulagem (`06_guia_rotulagem.md`)

**Finalidade:** Orientar a dupla rotulagem cega do conjunto de referência V2 (`N = 300`), executada pelos autores (`R1`: Rudinei) e (`R2`: João Lucas Dantas de Paula).  
**Regra fundamental:** Os rotuladores NÃO visualizam a predição do modelo, escores, família nem se o destino consta na lista de domínios. É estritamente proibido clicar em links ou visitar os destinos externos; a tabela cega (`data/labels/gold_v2_sample_blind.csv`) exibe apenas identificadores opacos, `page_domain`, texto visível e atributos locais estáticos (incluindo `dest_host` e `dest_path`, e omitindo `rel`, `target`, `href`, `src`, `family_id`, `stratum`, `pi` e `weak_label` por construção).

## 1. Definição Operacional de "Anúncio de Apostas"

Um **elemento candidato** (tag `<a>`, `<iframe>` ou contêiner clicável com link) deve ser rotulado como **POSITIVO (`1`, anúncio de apostas)** quando cumprir cumulativamente os seguintes critérios:

1. Possui **natureza comercial, promocional ou de chamada à ação** (convite a cadastrar-se, depositar, jogar, resgatar bônus, acessar odds patrocinadas ou clicar em banner/link afiliado); **E**
2. Promove ou direciona o usuário para plataforma, serviço ou produto de **apostas de quota fixa, apostas esportivas, cassino online, jogos de azar com aposta em dinheiro real ou intermediários de afiliação de apostas**.

Deve ser rotulado como **NEGATIVO (`0`, não é anúncio de apostas)** qualquer elemento que:
- seja matéria jornalística, reportagem, opinião, coluna ou debate informativo sobre o mercado de apostas ou legislação (mesmo que mencione nomes de casas de apostas, estatísticas ou CPI/MP das bets), **sem** link promocional de conversão ou afiliação para apostar;
- seja link de navegação editorial, placar ou tabela esportiva meramente informativa sem apelo promocional comercial de aposta;
- seja anúncio comercial de outro setor (varejo, bancos, cursos, tecnologia, carros) ou banner de promoção legítima sem relação com apostas;
- seja elemento de interface do site (menu, rodapé, login do portal, compartilhamento social).

## 2. Exemplos de Referência (5 Positivos e 5 Negativos)

### Exemplos Positivos (`1`)

1. **Banner textual promocional de casa de apostas:** texto `"Cadastre-se na SuperBet e ganhe bônus de boas-vindas até R$ 500! Aposte ao vivo no Brasileirão"` com `class="banner-sponsor"`, `rel="sponsored"`.
2. **Botão de chamada à ação para cassino/slots:** texto `"Jogue Fortune Tiger agora! Depósito instantâneo via Pix e saque rápido"` em link com `target="_blank"`.
3. **Cartão de odds patrocinadas em portal esportivo:** texto `"Odd turbinada 3.50 para vitória do mandante. Clique e faça sua fezinha na BetNorte (+18)"`.
4. **Iframe publicitário de rede de afiliados de apostas:** `<iframe>` de `300x250 px` com `aria-label="Publicidade Casa de Apostas"` ou atributos descritivos de campanha de apostas esportivas.
5. **Link de cupom/código promocional de afiliado:** texto `"Use o código PROMO100 e dobre seu primeiro depósito nas apostas de hoje"` com `rel="nofollow sponsored"`.

### Exemplos Negativos (`0`, incluindo Negativos Difíceis)

1. **Notícia sobre regulação ou saúde pública (negativo difícil):** `"Congresso analisa prorrogação da MP 1.394/2026 que restringe publicidade de apostas online"`.
2. **Matéria jornalística citando marcas (negativo difícil):** `"Estudo da Cetic.br aponta que 53% dos adolescentes já viram divulgação de bets nas redes sociais"`.
3. **Análise tática esportiva com menção a probabilidades (negativo difícil):** `"Flamengo entra como favorito segundo projeções estatísticas para a final da Libertadores"`.
4. **Promoção comercial legítima fora do setor de apostas (negativo difícil):** `"Cadastre-se e ganhe R$ 100 de desconto na sua primeira compra de eletrônicos via Pix!"`.
5. **Navegação editorial do próprio portal:** `"Esportes > Futebol > Tabela do Campeonato Brasileiro Série A"` no menu superior.

## 3. Casos de Borda e Desempate

- **Links curtos ou ambíguos sem contexto:** se o texto e os atributos do elemento não permitem concluir de forma razoável que se trata de promoção de apostas (ex.: apenas `"Clique aqui"` sem contexto), **rotular como `0` (negativo)** e marcar a coluna `incerto = 1` para discussão de consenso.
- **Propaganda de "robô de sinais" ou "curso de trade esportivo" prometendo ganhos em casas de apostas:** rotular como `1` somente se houver promoção direta de aposta ou redirecionamento comercial à plataforma; se for apenas anúncio de curso educacional sem vínculo promocional direto à casa de apostas, rotular como `0` e registrar observação.
- **Mercado de *trader* versus prognósticos, *insights* e dicas operacionais (regra de adjudicação posterior ao guia inicial):** no guia inicial, análises esportivas puras sem link comercial eram tratadas como `0`. Na sessão de adjudicação sobre as `73` divergências, adotou-se a orientação de manter `0` para referências neutras a *trader* ou mercado sem chamada comercial e atribuir `1` a links de prognósticos, *insights* e dicas operacionais de apostas. No desfecho agregado da adjudicação (`61` casos `R1=1/R2=0` com `37` positivos e `24` negativos; `12` casos `R1=0/R2=1` todos positivos), consolidaram-se `49` positivos (`42,6%` dos `115` positivos consensuais) e `24` negativos: os `49` positivos preservados em `gold_consensus.csv` incluem prognósticos ou palpites explícitos (como `V2_035` e `V2_081`), promoções ou links de afiliação e casos limítrofes, atípicos ou contradições (como `V2_139=1` para `'Trader'`), enquanto os `24` negativos abrangeram esportes (`V2_126=0`), notícias e *cookies* além de mercado.
- **Loterias oficiais da Caixa (Mega-Sena, Lotofácil) em portais noticiosos:** resultados e notícias sobre sorteios são `0`. Banners promocionais comerciais devem seguir a definição operacional de apostas de quota fixa / cassino online (registrar observação se aparecer).

## 4. Procedimento dos Avaliadores (`R1` e `R2`) e Consenso

1. Cada avaliador recebe exatamente o mesmo arquivo `data/labels/gold_v2_sample_blind.csv` (`N = 300`, na ferramenta local `src/labeling/labeling_tool.html`) sem acesso à coluna de rótulo automático ou escore do modelo.
2. Os dois avaliadores (`R1` Rudinei e `R2` Joao) trabalham separadamente em arquivos individuais (`labels_r1.csv`, `labels_r2.csv`), preenchendo `label` (`1` ou `0`), `uncertain` (`1` para casos de borda) e `note`.
3. Executa-se `python scripts/run.py kappa_v2` para calcular a concordância bruta, o **kappa de Cohen** ($\kappa$) e o `PABAK`, interpretados segundo Landis e Koch (1977).
4. Todos os casos divergentes (`73` itens em `gold_v2_divergences_blind.csv`) são revisados em sessão de adjudicação preservando os `227` acordos iniciais intactos para gerar o consenso final `data/labels/gold_consensus.csv`, congelado antes de `eval_v2`.
