# Histórico de resultados

Cada passo que muda um número do projeto entra aqui, com a data, o PR e o antes/depois. Assim dá para
ver o que vem melhorando (ou piorando) e por quê. As métricas são sempre no **teste** (as issues mais
recentes, que nenhum ajuste viu). AUC: 0,5 = acaso, 1,0 = perfeito. Brier: menor é melhor.

Ao abrir um PR que mude um resultado, acrescente uma linha na tabela e uma seção curta embaixo.

## Resumo

| Data | Passo | PR | VS Code | TypeScript | Godot | O que mudou |
|---|---|---|---|---|---|---|
| 21/11 | Fase 0: % "sem ação" (6 meses) | #3 | 68,4% | 48,0% | 38,7% | Portão (≥ 15% em 2 repositórios) passou |
| 24/11 | Baselines (AUC; temporal 70/30) | #18 | heurística 0,71 · Jev+regressão 0,81 · TF-IDF 0,86 | 0,58 · 0,58 · 0,68 | 0,60 · 0,62 · 0,75 | Jev supera a heurística, perde para o TF-IDF |
| 28/11 | Perguntas `q2` (AUC, amostra de 2.067) | #23 | q1 0,862 → q2 0,850 | 0,581 → 0,550 | 0,612 → 0,604 | Não melhora: mantida a `q1` |
| 28/11 | Configurações do calibrador (AUC) | #23 | Jev 0,809 → tudo junto 0,877 | 0,581 → 0,727 | 0,624 → 0,801 | Jev + TF-IDF + texto é o melhor; um por repositório |
| 03/12 | Calibrador `cal-1` (sem recalibração) | este | AUC 0,824 · faixa "sem ação" 91% de precisão, 52% de recall | AUC 0,529 · sem faixas | AUC 0,613 · sem faixas | Primeira versão fiel à proposta |
| 03/12 | Calibrador `cal-1` + recalibração de Platt | este | Brier 0,216 → **0,195** · faixa 92% de precisão, 50% de recall | Brier 0,255 (não aplicada) | Brier 0,223 (não aplicada) | Probabilidades mais honestas no VS Code |
| 03/12 | Calibrador ligado no job (fila de abertas) | este | "sem ação" 0 → **325** de 1.561 (21%) · revisão humana 1.561 → 1.236 | 552 em revisão humana (sem faixas) | 666 em revisão humana (sem faixas) | Primeira fila com faixas; `metrics.json` com 3 avaliações |
| 03/12 | Laya e LLM local (AUC no teste do `cal-1`) | #31 | Jev 0,826 · Laya 0,641 · TF-IDF 0,855 · qwen 14B 0,674 (amostra) | 0,565 · 0,476 · 0,658 · 0,604 | 0,613 · 0,515 · 0,699 · 0,404 (amostra) | Jev supera Laya e LLM local; TF-IDF segue à frente |
| 04/12 | LLM forte: Claude Haiku 5.5 e Sonnet 5.5 zero-shot (AUC, amostra) | #32 | Jev 0,781 · Haiku 0,790 · Sonnet **0,887** · TF-IDF 0,816 | 0,565 · 0,667 · 0,711 · 0,658 | 0,545 · 0,631 · 0,754 · 0,699 | Jev empata com o Haiku no VS Code, mas o Sonnet fica bem à frente nos 3. Custo US$ 0,07 + US$ 1,34 |
| 04/12 | Retreino do calibrador (`cal-1`) com o backfill | #34 | AUC 0,824 → 0,826 · faixa "sem ação" 92% → **94%** de precisão, recall 50% → 46% · fila: 326 → **257** "sem ação" | AUC 0,529 → 0,565 · sem faixas | AUC 0,613 → 0,613 · Brier 0,223 → 0,241 · sem faixas | Mesmo modelo, dados mais completos; corte mais exigente |
| 04/12 | Cartão de escopo + chamada B (`in_scope`) no calibrador | #35 | AUC 0,826 → **0,835** · Brier 0,195 → 0,188 · faixa "sem ação" 94% → 93% de precisão, recall 46% → **51%** (497 → 555 issues no teste) | AUC 0,565 → 0,587 · sem faixas | AUC 0,613 → 0,611 · sem faixas | Entra pelo critério; ganho prático só no VS Code. Custo: +US$ 0,68 na medição |
| 06/12 | Avaliação final: os cinco desenhos (`jev+cal-1`) | #38 | temporal 0,826 · prospectivo **0,832** (349 issues, faixa 89%) · treino em TS/Godot → teste no VS Code 0,77 | temporal 0,556 · prospectivo 0,48 (44 issues) | temporal 0,613 · prospectivo 0,56 (40 issues) | As previsões congeladas do job acertam no VS Code como no histórico; robustez e justiça abaixo |
| 06/12 | Chamada B no job: calibrador `cal-2` (`cal-1` + `in_scope`) | este | AUC 0,825 → **0,835** · Brier 0,195 → 0,188 · faixa "sem ação" 93,4% → 93,0% de precisão, recall 45,3% → **50,2%** · fila: 340 → **375** "sem ação" | AUC 0,556 → 0,580 · sem faixas | AUC 0,615 → 0,612 · sem faixas | Entra no job; 232 das 375 issues em "sem ação" passam a ter o motivo "fora do escopo" |
| 08/12 | Jev perguntado de novo (mesmo texto, `jev-1.14.0`, `q1`) | #43 | — | 522 issues, 2 rodadas · diferença média 0,007, máxima 0,07 e 0,09 (99% até 0,04) · calibrador `jev`: AUC 0,566 (respostas gravadas) e 0,579 / 0,589 (novas) | — | O Jev varia pouco com o mesmo texto; custo cerca de US$ 0,03 por rodada |
| 08/12 | Do zero (coleta, gabarito, Jev e calibrador `jev` num clone limpo) e num repositório novo (`biomejs/biome`) | #44 | — | do zero: AUC 0,584 / 0,575 (2 rodadas) · baselines TF-IDF 0,666 · Jev + regressão 0,601 / 0,585 | — | Biome: sem ação 24,6% (portão passa) · AUC 0,530 / 0,527 · TF-IDF 0,709 · heurística 0,706 · Jev + regressão 0,567 / 0,569. Fora dos três principais, o Jev quase não separa as classes |

## 03/12 — Calibrador ligado no job

A montagem da fila aplica os artefatos de `calibrators/` (só biblioteca padrão; o job não instala numpy nem
scikit-learn). Rodada com os dados reais do branch `data` de 03/12, 5.239 abertas com previsão:

| | Antes (todas em revisão humana) | Depois |
|---|---|---|
| VS Code (1.561 abertas) | 1.561 revisão humana | 325 "provavelmente sem ação" · 1.236 revisão humana · 0 atenção |
| TypeScript (552) e Godot (666) | revisão humana, sem P | revisão humana, **com P** (ordenadas do menor P para o maior) |
| 4 secundários (2.460) | revisão humana | igual (sem calibrador) |
| `metrics.json → evaluations` | vazio | 3 avaliações (`jev+cal-1`, teste temporal do artefato) |
| `queue.json` | 2,30 MB | 2,99 MB (contribuições por item) |

**O que esperar:** no teste, a faixa "sem ação" do VS Code acertou 92%; nas 325 abertas, umas 26 devem
precisar de ação. **Pontos para o grupo decidir:** 182 das 325 têm severidade `high` ou `critical` segundo o
Jev (proposta: nunca pôr essas em "sem ação"); 320 das 325 têm motivo `needs_info` e, quando nenhuma resposta
do Jev passa de 50%, a evidência mostra a porcentagem baixa (ex.: "36% de chance de faltar informação").
Nenhuma escolha foi ajustada olhando a fila.

**Regra da severidade (medida, não aplicada):** no teste do VS Code, as `high`/`critical` da faixa "sem ação"
acertam 89% (176 de 197) e as `low`/`medium`, 94% (327 de 348). Tirando as `high`/`critical` da faixa, os erros
caem de 42 para 21 e a precisão sobe de 92% para 94%, mas o recall cai de 50% para 32%. Medido depois de ver o
teste; fica para o grupo decidir.

## 03/12 — Calibrador `cal-1`

Regressão logística por repositório sobre as 5 respostas do Jev (como na proposta). Só fechamentos dos
últimos 6 meses; partes no tempo 60/20/20 (treino / recalibração + cortes / teste). Cortes pelo limite
inferior de Wilson (95%) para 90% de precisão.

| | VS Code | TypeScript | Godot |
|---|---|---|---|
| Teste | 1.959 issues | 93 | 297 |
| AUC | 0,824 | 0,529 | 0,613 |
| Faixa "provavelmente sem ação" | 545 issues · 92% de precisão · 50% de recall | vazia | vazia |
| Faixa "atenção primeiro" | vazia | vazia | vazia |
| Cobertura (fora da revisão humana) | 28% | 0% | 0% |
| Que precisavam de ação e caíram em "sem ação" | 42 de 945 (4,4%) | 0 de 50 | 0 de 184 |
| Brier antes → depois da recalibração | 0,216 → 0,195 | 0,255 (não aplicada: 46 issues < 100) | 0,223 (não aplicada: piorava na validação) |

**Recalibração:** corrige o exagero do VS Code no meio da escala (a taxa de "sem ação" caiu de 68% no treino
para 55% no teste). Quando o calibrador dizia 85%, só 66% fechavam sem ação; com a recalibração, 77%. O mínimo
de 100 issues para aplicá-la foi escolhido depois de ver uma régua de 46 issues piorar o TypeScript no teste
(0,255 → 0,293); registrado por transparência.

**Por que TypeScript e Godot ficam sem faixas:** as respostas do Jev quase não separam aceitas de recusadas
(AUC 0,53 e 0,61). No TypeScript a recusa é decisão de projeto; no Godot muitas são duplicatas ou arquivadas
sem motivo. Melhorias com mais efeito medido: TF-IDF no calibrador (não previsto na proposta) e as chamadas
B e C (Fase 4).

## 03/12 — Laya e LLM local

Comparação pedida pela proposta, no mesmo teste do calibrador `cal-1` (6 meses, 60/20/20), já com as 401 issues
do backfill (por isso o teste tem 2.021 / 94 / 307 issues em vez de 1.959 / 93 / 297, e o Jev muda um pouco).
Relatório: [baselines-locais-2026-12-03.md](baselines-locais-2026-12-03.md).

| AUC no teste | VS Code | TypeScript | Godot |
|---|---|---|---|
| Jev + regressão | **0,826** | 0,565 | 0,613 |
| Laya + regressão (mesmas 5 perguntas) | 0,641 | 0,476 | 0,515 |
| TF-IDF + regressão | 0,855 | 0,658 | 0,699 |
| Amostra (200 / 94 / 200 issues): Jev · LLM local `qwen2.5-coder:14b` zero-shot | 0,781 · 0,674 | 0,565 · 0,604 | 0,545 · 0,404 |

**Leitura:** o Jev ganha do Laya nos 3 repositórios e do LLM local no VS Code e no Godot; no TypeScript o LLM
local fica um pouco acima (0,604 contra 0,565), mas com só 94 issues os intervalos se sobrepõem por completo.
No Godot o LLM local fica abaixo do acaso (0,404). O TF-IDF continua o melhor em AUC.

**Limitações e escolhas (declaradas):**
- O `qwen2.5-coder:14b` foi escolhido depois de um teste rápido com 2 issues; o `glm-4.7-flash` foi descartado
  por levar 75 a 258 s por issue. Nenhum dos dois é o "LLM forte" da proposta; isso continua em aberto.
- O LLM local responde quase sempre os mesmos valores: 0,3 em 59% das issues e 0,2 em 24%. Isso limita a AUC
  dele. Nenhuma resposta inválida (494 de 494 em JSON válido).
- Amostra de 200 issues por repositório (semente 42) por causa do tempo: 6,4 s por issue no LLM local contra
  0,47 s no Laya.
- O Laya lê só os primeiros 512 tokens de cada issue; o Jev lê o texto inteiro.

## 04/12 — LLM forte: Claude Haiku 5.5 e Sonnet 5.5

Fecha a comparação da proposta. Mesma amostra do LLM local (200 / 94 / 200 issues do teste do `cal-1`), mesmo
pedido e mesmo corte de texto; zero-shot, sem raciocínio estendido, resposta em JSON pelo formato estruturado
da API. Relatório: [llm-forte-2026-12-04.md](llm-forte-2026-12-04.md).

| AUC na amostra | VS Code | TypeScript | Godot |
|---|---|---|---|
| Jev + regressão | 0,781 (0,718–0,841) | 0,565 | 0,545 |
| TF-IDF + regressão | 0,816 | 0,658 | 0,699 |
| LLM local `qwen2.5-coder:14b` | 0,674 | 0,604 | 0,404 |
| Claude Haiku 5.5 | 0,790 | 0,667 | 0,631 |
| Claude Sonnet 5.5 | **0,887** (0,840–0,929) | **0,711** | **0,754** |

**Dados:** todos usam as mesmas issues e o mesmo gabarito (`gab-1`), com o corte do `cal-1`.

| Conjunto | VS Code | TypeScript | Godot | Quem usa |
|---|---|---|---|---|
| Treino | 6.065 | 281 | 923 | Jev, Laya e TF-IDF aprendem com ele; os LLMs não treinam |
| Teste completo | 2.021 | 94 | 307 | Jev, Laya e TF-IDF |
| Amostra do teste (semente 42) | 200 | 94 | 200 | **todos**, inclusive os LLMs; é a base da comparação |

A amostra é a mesma lista de issues para todos e nenhuma ficou de fora (nenhuma resposta inválida). Esses números
não se comparam direto com os de 24/11 (outro corte: todo o histórico, 70/30) nem com os do `cal-1` de 03/12
(antes das 401 issues do backfill: teste com 1.959 / 93 / 297).

**O que cada avaliador recebe:** o texto de base é o mesmo para todos (o `input_text` limpo enviado ao Jev).
Os três LLMs (qwen, Haiku, Sonnet) recebem exatamente o mesmo pedido e o mesmo texto (cortado em 12.000
caracteres, o que atinge menos de 0,5% das issues), sem treino. Já Jev, Laya e TF-IDF usam o texto de outro jeito,
como a proposta prevê: o Jev responde 5 perguntas e uma regressão aprende com o histórico do repositório; o Laya
faz as mesmas 5 perguntas, mas lê só os primeiros 512 tokens; o TF-IDF conta palavras e também aprende. Então,
entre os LLMs a comparação é direta; entre o Jev e os LLMs a pergunta é diferente de propósito. Diferenças de
configuração: o qwen roda com temperatura 0; o Claude 5.5 não aceita mudar a temperatura. Raciocínio estendido
desligado nos três. Tabela completa no relatório, seção "O que cada avaliador recebe".

**Portão da Fase 1 ("Jev + calibrador perto do LLM forte"):** depende de qual LLM é o "forte". Contra o Haiku,
passa no VS Code (0,781 contra 0,790). Contra o Sonnet, **não passa**: o Sonnet fica 0,11 acima no VS Code (os
intervalos quase não se tocam) e 0,15–0,21 acima no TypeScript e no Godot. O Sonnet é o único avaliador que
supera o TF-IDF nos 3 repositórios, e tem o melhor Brier no VS Code (0,157 contra 0,228 do Jev), sem treino.

**Como ler (proposta de 04/12, para o grupo confirmar):** os dois ficam como comparação, sem escolher um como
"o" LLM forte. O **Haiku** é a referência de LLM barato: o Jev empata com ele no VS Code e custa um terço. O
**Sonnet** é o teto do que um LLM atual consegue: mostra quanto o Jev ainda fica atrás (0,11 no VS Code) e quanto
custaria chegar lá (56× o custo do Jev, ~US$ 18/mês). Na proposta o LLM forte é só comparação, então a fila não
muda. Motivos para não trocar o Jev pelo Sonnet: custo, o risco de ele já ter visto essas issues no treino e a
falta do motivo legível que a fila mostra. No relatório final, o portão fica descrito com os dois resultados: o Jev
fica perto de um LLM barato e abaixo de um LLM forte.

**Cuidado:** não dá para garantir que o Sonnet e o Haiku não viram essas issues (out–dez/2026) no treino; se
viram, a vantagem pode estar inflada. O Jev e o TF-IDF não têm esse risco no desenho do teste.

**Custo e tempo por avaliador** (todos medidos; ~225 issues novas por dia nos 7 repositórios do job):

| Avaliador | Por issue | × Jev | Por mês | Tempo por issue |
|---|---|---|---|---|
| Jev (5 perguntas) + regressão | US$ 0,000049 | 1× | US$ 0,33 | 0,21 s (18.923 chamadas) |
| Claude Haiku 5.5 | US$ 0,000136 | 3× | US$ 0,92 | 1,11 s (494 issues) |
| Claude Sonnet 5.5 | US$ 0,0027 | 56× | US$ 18,33 | 1,51 s (494 issues) |
| qwen 14B no Mac | sem custo de API | — | — | 6,39 s |
| Laya no Mac | sem custo de API | — | — | 0,47 s |
| TF-IDF + regressão no Mac | sem custo de API | — | — | 0,14 ms (treino: 49 s uma vez no VS Code) |

Custo do Jev = tokens reais de cada chamada × US$ 0,042 por milhão (preço da proposta); do Claude, tokens
reais × preço de tabela. Os locais não cabem no job do GitHub Actions (sem GPU; o qwen levaria ~24 min por dia
num Mac). 988 de 988 respostas do Claude válidas, nenhuma recusa.

**Escolhas (declaradas):** primeiro o Haiku, por custo; o Sonnet foi rodado depois de ver o resultado do Haiku,
a pedido, para ter números reais em vez de estimativas. O Opus não foi rodado (~US$ 2,70). Raciocínio estendido
desligado nos dois; com ele, poderiam ir melhor e custar mais.

## 04/12 — Retreino do calibrador com o backfill

Mesmo `cal-1` (mesmas variáveis, mesmo corte 60/20/20, mesma regra de Wilson para 90%), treinado de novo com o
branch `data` de 03/12, que já tem as 401 issues do backfill (cobertura de 6 meses: VS Code 96,7% → 99,95%,
TypeScript 98,2% → 99,6%, Godot 96,5% → 100%). Relatório: [calibrador-2026-12-04.md](calibrador-2026-12-04.md).

| | VS Code | TypeScript | Godot |
|---|---|---|---|
| Treino / teste | 5.877 / 1.959 → 6.065 / 2.021 | 277 / 93 → 281 / 94 | 893 / 297 → 923 / 307 |
| AUC no teste | 0,824 → 0,826 | 0,529 → 0,565 | 0,613 → 0,613 |
| Brier no teste | 0,195 → 0,195 | 0,255 → 0,247 | 0,223 → **0,241** (pior) |
| Corte da faixa "sem ação" | P ≥ 0,839 → P ≥ 0,857 | sem faixa | sem faixa |
| Faixa "sem ação" no teste | 92,3% de precisão · 49,6% de recall → **93,6%** · 45,7% | vazia | vazia |
| Cobertura (fora da revisão humana) | 27,8% → 24,6% | 0% | 0% |
| Fila de abertas (mesmos dados de 03/12) | 326 → **257** "sem ação" (−69) | 0 → 0 | 0 → 0 |

**Leitura:** o modelo quase não muda (AUC igual no VS Code). Com mais issues, o corte de Wilson fica um pouco mais
exigente: a faixa "sem ação" acerta mais (94%) e pega menos issues (69 a menos na fila). TypeScript e Godot
continuam sem faixas. **O que piorou:** o Brier do Godot (0,223 → 0,241), sem efeito na fila porque o Godot não
tem faixas.

**Cuidado ao comparar:** o teste de antes e o de depois não são as mesmas issues (as partes 60/20/20 andam com as
novas issues), então as diferenças pequenas de AUC podem ser só a troca do conjunto. A fila foi comparada com os
mesmos dados (abertas de 03/12), só trocando os artefatos.

## 04/12 — Cartão de escopo + chamada B

Fase 4 da proposta: um cartão de escopo por repositório (≤ 300 palavras, aprovado pelo grupo, em
`data/<repo>/scope.md` no branch `data`) e uma chamada B ao Jev com a pergunta `in_scope` (`b1`). Medido com o
mesmo corte e procedimento do `cal-1`, comparando o calibrador com as 5 respostas da chamada A e com elas +
`in_scope`. Relatório: [escopo-2026-12-04.md](escopo-2026-12-04.md).

| | VS Code | TypeScript | Godot |
|---|---|---|---|
| AUC no teste (IC 95%) | 0,826 (0,808–0,842) → **0,835** (0,818–0,852) | 0,565 (0,444–0,678) → 0,587 (0,473–0,696) | 0,613 → 0,611 |
| Brier no teste | 0,195 → 0,188 | 0,247 → 0,240 | 0,241 → 0,241 |
| Faixa "sem ação" no teste | 497 issues · 93,6% de precisão · 45,7% de recall → **555** · 93,0% · **50,7%** | vazia → vazia | vazia → vazia |
| Peso de `in_scope` | −0,485 | −0,487 | −0,319 |

Chamada B em 12.115 issues: 16.167.216 tokens (~US$ 0,68). 1 issue teve o texto cortado para caber no limite do
Jev. No job, é uma chamada a mais por issue: o Jev passa de ~US$ 0,33 para ~US$ 0,70 por mês.

**Leitura:** o peso de `in_scope` é negativo nos três (o sinal esperado: no escopo → menos chance de fechar sem
ação), então o Jev usa o cartão. O efeito prático é no VS Code: a faixa "sem ação" pega 58 issues a mais no teste
com quase a mesma precisão. No TypeScript a AUC sobe 0,022, mas com 94 issues no teste o intervalo é largo e a
faixa segue vazia. No Godot não muda: quase todas as recusas são bugs arquivados por inatividade, não pedidos
fora do escopo. Com escopo, o Jev (0,835) continua abaixo do TF-IDF (0,855) no VS Code.

**O que piorou:** a precisão da faixa do VS Code (93,6% → 93,0%, dentro do limite de 1 ponto do critério) e a
AUC do Godot (−0,002, dentro do ruído).

**Critério (fixado no design antes de medir):** AUC sobe > 0,01 em pelo menos um repositório, não cai > 0,01 em
nenhum, e a precisão da faixa do VS Code não cai mais de 0,01. Passou (TypeScript +0,022). **Decisão:** entra; a
ligação no job é o card "[Integração] Chamadas B e C no job".

**Escolhas (declaradas):**
- Escopo antes de duplicatas, invertendo a ordem da proposta (C antes de B), porque o cartão não depende de
  índice de issues.
- Fontes dos cartões: templates de issue e páginas da wiki oficiais de cada projeto, mais notas do grupo
  escritas a partir dos rótulos do **treino** (ex.: no TypeScript, "Working as Intended" e "Design Limitation").
  A primeira versão (só README e CONTRIBUTING, metade sobre regras de PR) foi refeita antes de qualquer medição;
  só a v2 foi medida, sem olhar o teste antes.
- Medido com os rascunhos v2 antes da aprovação, a pedido do grupo, para ver se valia a pena. Aprovados depois
  sem mudar o texto (mesmos sha256 no relatório e no commit `a8986ee` do branch `data`).
- Limite de 220 palavras pedido ao modelo que redige (Claude Sonnet 5.5), com uma passada para encurtar se passar
  de 300.

## 06/12 — Avaliação final (PR #38)

Os cinco desenhos da proposta, medidos com o `cal-1` sobre as 5 respostas da chamada A. Relatório:
[avaliacao-final-2026-12-06.md](avaliacao-final-2026-12-06.md) (a tabela por tamanho de texto está no `.json`).

| Desenho | VS Code | TypeScript | Godot |
|---|---|---|---|
| Temporal (AUC no teste) | 0,826 | 0,556 | 0,613 |
| Prospectivo (previsões `daily` congeladas) | **0,832** (0,784–0,873), 349 issues · faixa 89% de precisão | 0,484, 44 issues | 0,563, 40 issues |
| Entre repositórios (testado aqui, treino nos outros) | 0,772 (TS) · 0,765 (Godot) | 0,63 (VS Code) · 0,62 (Godot) | 0,65 (VS Code) · 0,54 (TS) |

**Leitura:**
- **Prospectivo:** no VS Code, as previsões feitas pelo job antes de a issue fechar acertam como no histórico
  (0,832 contra 0,826). A faixa ficou em 89%, um pouco abaixo dos 90%. São ~12 dias de job, que favorecem
  issues que fecham rápido. TypeScript e Godot têm poucas issues e intervalos largos.
- **Entre repositórios:** o sinal do Jev transfere razoavelmente, mas o corte não: treinado no VS Code, a faixa
  acerta 84% a 88% nos outros, abaixo da meta.
- **Robustez:** reescrever 50 issues por repositório com a DeepSeek (mesmo conteúdo, melhor escrita) mexe pouco
  na nota: deslocamento médio abaixo de 0,01 e máximo de 0,10 no VS Code, onde nenhuma issue mudou de faixa.
  No TypeScript e no Godot não há faixa, então "mudou de faixa" não se aplica. Não houve controle (perguntar de
  novo o texto original), e o teste não cobre uma issue ruim que argumenta a favor de si mesma.
- **Justiça (VS Code, por tamanho do texto):** quando um relato curto (até 50 palavras) cai em "sem ação",
  acerta 96% (93% de 50 a 150 palavras, 90% acima de 150). A faixa também pega mais das curtas que fecham sem
  ação: recall de 74%, contra 45% e 26%.

**O que piorou:** nada mudou no job. A AUC temporal do TypeScript aparece como 0,556 (antes 0,565) porque o
branch `data` ganhou desfechos novos.

## 06/12 — Chamada B no job (`cal-2`)

A chamada B (cartão de escopo + issue → `in_scope`), medida em 04/12, passa a rodar no job diário nos 3 repositórios
com cartão, e o calibrador ganha a variável `in_scope` (`cal-2`). Os dois treinos abaixo usam os mesmos dados (branch
`data` de 06/12) e o mesmo corte 60/20/20; só muda a variável. Relatório: [calibrador-2026-12-06.md](calibrador-2026-12-06.md).

| | VS Code | TypeScript | Godot |
|---|---|---|---|
| Treino / teste | 5.932 / 1.978 | 278 / 93 | 914 / 305 |
| AUC no teste (`cal-1` → `cal-2`) | 0,825 → **0,835** | 0,556 → 0,580 | 0,615 → 0,612 |
| Brier no teste | 0,195 → 0,188 | 0,248 → 0,241 | 0,241 → 0,242 |
| Faixa "sem ação" no teste | 486 issues · 93,4% de precisão · 45,3% de recall → **542** · 93,0% · **50,2%** | vazia | vazia |
| Corte da faixa | P ≥ 0,853 → P ≥ 0,844 | sem faixa | sem faixa |
| Peso de `in_scope` | −0,487 | −0,473 | −0,312 |
| Fila de abertas (mesmos dados) | 340 → **375** "sem ação" (95 entram, 60 saem) | 0 → 0 | 0 → 0 |

**Leitura:** repete a medição de 04/12 com os dados de hoje. O ganho prático é no VS Code: a faixa pega mais issues
com quase a mesma precisão. Na fila, 232 das 375 issues em "sem ação" passam a ter o motivo "fora do escopo" (muitas
sobre o Copilot, que o cartão manda para outro repositório) e 143 "falta informação".

**O que piorou:** a precisão da faixa do VS Code (93,4% → 93,0%) e a AUC e o Brier do Godot (0,615 → 0,612 e 0,241 →
0,242), dentro do ruído e sem efeito na fila do Godot, que não tem faixa.

**Dados:** as 12.115 respostas da chamada B do histórico vêm do cache da medição de 04/12 (mesmos cartões, hash
conferido), gravadas como linhas de backfill com a procedência real de cada chamada; não foram refeitas. As 3.177
abertas dos 3 repositórios receberam a chamada B em 06/12 (4,39 milhões de tokens, ~US$ 0,18, nenhuma falha). As
linhas que reaproveitam a chamada A não repetem o texto da issue, que fica na linha da A: sem isso, o
`predictions.jsonl` do VS Code iria de 32 para 65 MB; com isso, foi para 43 MB.

**Escolhas (declaradas):** a medição de 04/12 decidiu a entrada; o retreino de hoje só confirma com dados novos.
Quando nenhuma resposta do Jev passa de 50%, o motivo mostrado continua sendo o mais provável (como no `cal-1`), então
algumas issues aparecem como "fora do escopo" com 40% de chance estimada. A avaliação final (`evaluation/`) continua
medida com as 5 variáveis da chamada A.

## 08/12 — Jev perguntado de novo (TypeScript)

Para conferir o próprio Jev, as 525 issues fechadas do `microsoft/TypeScript` com gabarito (branch `data` de
07/12) foram perguntadas de novo pela chamada A, numa pasta sem as respostas gravadas (passo 7 de "Como reproduzir
os experimentos" no README), duas vezes. Em cada rodada, 522 responderam (3 foram apagadas ou transferidas), com
612.010 tokens em cerca de 2 minutos.

- **Variação:** nas 518 issues com o mesmo texto que a resposta gravada, as quatro probabilidades mudaram em média
  0,007 nas duas rodadas; a maior diferença foi 0,07 e 0,09, e 99% ficaram até 0,04.
- **Calibrador (`--features jev`, só TypeScript):** AUC 0,579 e 0,589 (Brier 0,245 e 0,244) com as respostas
  novas de cada rodada; 0,566 (Brier 0,246) com as gravadas. Os conjuntos diferem (treino 305 contra 278): o calibrador só usa respostas do modo
  `backfill`, e 45 dessas issues só tinham, no branch `data`, a resposta do modo `daily` (dada quando ainda
  estavam abertas). Nenhuma issue do teste caiu nas faixas, em nenhum caso.

**Escolhas (declaradas):** só o TypeScript foi perguntado de novo, por ser o menor dos três; as respostas novas não
foram para o branch `data`.

## 08/12 — Do zero e num repositório novo (Biome)

Os passos 8 e 9 de "Como reproduzir os experimentos" no README foram seguidos ao pé da letra, duas vezes, num
clone limpo, sem usar o branch `data`.

- **Do zero (`microsoft/TypeScript`, janela de 6 meses até 08/12):** 1.391 issues coletadas (891 fechadas); gabarito
  com 233 sem ação (45,7%), 277 com ação e 381 fora da conta; 510 respostas do Jev (599.645 tokens). Calibrador só
  com o Jev: AUC 0,584 e 0,575, Brier 0,243 e 0,246, sem faixas. Baselines: TF-IDF 0,666, heurística com pesos 0,660,
  Jev + regressão 0,601 e 0,585, Jev bruto 0,575. O publicado em 04/12 (mesmo modelo, outra janela) foi 0,565.
- **Repositório novo (`biomejs/biome`):** 1.014 issues (720 fechadas); 154 sem ação (24,6%), 473 com ação, 93 fora
  da conta; 627 respostas do Jev (733.815 tokens). Calibrador: AUC 0,530 e 0,527, Brier 0,202 e 0,203, sem faixas.
  Baselines: TF-IDF 0,709, heurística com pesos 0,706, Jev + regressão 0,567 e 0,569, Jev bruto 0,488 e 0,497.

**Escolhas (declaradas):** no Biome, `closing_labels` = `S-Needs repro` e `S-Needs response` → `needs_info`, e a conta
`biome-cookie` (que fecha sozinha, após 3 dias, as issues sem reprodução) não foi tratada como bot de inatividade:
essas issues contam como sem ação por falta de informação. O Biome foi escolhido por ter centenas de issues fechadas
em 6 meses, corrigir por PR e passar do portão de 15%; foi o primeiro e único repositório novo testado.

