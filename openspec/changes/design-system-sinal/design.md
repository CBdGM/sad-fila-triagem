## Context

O site é estático, publicado pelo job no GitHub Pages ao lado de `queue.json` (5.688 itens, ~3,2 MB em 06/12) e `metrics.json`. Situação real dos dados, que guia o desenho: "Atenção primeiro" está vazia em todos os repositórios (nenhum calibrador atinge 90% de precisão para "com ação"); 2.643 itens não têm P (repositórios sem calibrador); 299 estão em "provavelmente sem ação", só no VS Code, e 195 deles têm severidade alta ou crítica segundo o Jev.

## Goals / Non-Goals

**Goals:** um vocabulário visual único para os conceitos da fila; a página da fila usável no dia a dia (busca, filtros, detalhe com o motivo); documentação viva; zero passo de build no job.

**Non-Goals:** mudar contratos, o calibrador ou a ordem da fila; páginas por issue; ações sobre o GitHub (o site é só leitura); a regra de segurança para severidade alta em "sem ação" (decisão do grupo; o site só sinaliza o caso).

## Decisions

- **Referências.** 21st.dev (neutro quase preto, componentes no estilo shadcn, holofote nos cartões, atalhos à vista), Lusion (um azul cobalto como assinatura, branco-lavanda no tema claro, pílulas com ponto, rótulos em caixa alta, marcas "+" nos cantos) e Aura (malha fina de fundo, títulos com espaçamento negativo, revelação com desfoque, busca como barra de comando). O 3D da Lusion virou o espectro de P: um campo de pontos que carrega dado.
- **Cores com papel fixo.** Cobalto = marca e "revisão humana" (o humano no circuito); laranja = só "atenção primeiro"; cinza = "provavelmente sem ação" (ruído). Severidade em vermelho → laranja → âmbar → cinza. Cor nunca sozinha: faixa e severidade sempre escritas, severidade também em barras de altura crescente.
- **Três camadas de token.** Primitivos (`--sinal-*`), semânticos (mudam com o tema) e domínio (`--band-*`, `--sev-*`, `--fresh-*`). Componentes usam as duas últimas. O tema claro existe em `prefers-color-scheme` e em `[data-theme="light"]`; um teste garante que os dois blocos são iguais.
- **Incerteza visível.** Sem P, a régua fica tracejada e o valor é "—", com uma frase dizendo por quê. Faixa vazia ganha estado próprio explicando o critério dos 90%.
- **Severidade alta em "sem ação".** Item com aviso e filtro dedicado ("Severidade alta em ‘sem ação’"), sem mudar a faixa: a regra ainda é decisão do grupo.
- **Sem build.** Módulos ES servidos pelo Pages; os componentes são funções que devolvem HTML (todo texto de dado passa por escape). O `publisher` só copia a pasta, com biblioteca padrão.
- **Desempenho.** Filtro em memória com espera de 120 ms na busca; 50 itens por vez com "Mostrar mais" (sem rolagem infinita, para métricas e rodapé continuarem alcançáveis). O espectro é um `canvas` com pontos determinísticos por número da issue.
- **Filtros na URL** (`?faixa=&repo=&sev=&q=&risco=1`), para um link levar à mesma vista.
- **Fontes auto-hospedadas** (Geist e Geist Mono, OFL, só os subconjuntos latino e latino estendido): nada de outro domínio.

## Risks / Trade-offs

- `queue.json` cresce com a fila (3,2 MB hoje). → Compactado pelo Pages (gzip); se passar de ~10 MB, dividir por repositório num change de contrato.
- Componentes como strings de HTML em vez de framework. → Simples para o tamanho do site; o escape é centralizado em `esc` e o teste confere o vocabulário.
- O espectro não mostra os cortes de cada calibrador (não estão no `queue.json`). → Fica para quando o contrato trouxer os cortes por repositório.
