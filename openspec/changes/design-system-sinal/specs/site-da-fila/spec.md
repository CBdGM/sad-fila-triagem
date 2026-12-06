## ADDED Requirements

### Requirement: Fila legível com o motivo

O site SHALL mostrar cada item de `queue.json` com repositório, número, título, labels, severidade, P(sem ação), faixa e, quando houver, motivo. Faixa e severidade SHALL aparecer escritas, não só por cor. O detalhe do item SHALL mostrar a evidência, as datas, a régua de P e as contribuições do calibrador.

#### Scenario: Item provavelmente sem ação
- **WHEN** um item tem `band: likely_no_action`, `p_no_action: 0.97` e `reason: needs_info`
- **THEN** a linha mostra "Provavelmente sem ação", "Falta informação" e "0,97", e o detalhe mostra a evidência e as contribuições

#### Scenario: Item sem P
- **WHEN** um item tem `p_no_action` nulo
- **THEN** a régua aparece tracejada com "—" e o detalhe explica que o repositório não tem calibrador

### Requirement: Severidade alta em "sem ação" sinalizada

Um item em `likely_no_action` com severidade `high` ou `critical` SHALL trazer um aviso no detalhe e SHALL poder ser filtrado. O site MUST NOT mudar a faixa do item.

#### Scenario: Filtro de risco
- **WHEN** a pessoa liga o filtro "Severidade alta em ‘sem ação’"
- **THEN** a lista mostra só itens `likely_no_action` com severidade `high` ou `critical`

### Requirement: Filtros compartilháveis

A busca (título, número, label) e os filtros de faixa, repositório, severidade e risco SHALL ficar na URL, e abrir a URL SHALL restaurar a mesma vista.

#### Scenario: Link com filtro
- **WHEN** alguém abre `?faixa=likely_no_action&repo=microsoft/vscode`
- **THEN** a fila mostra só os itens sem ação do VS Code

### Requirement: Faixa vazia explicada

Quando a faixa filtrada não tem itens, o site SHALL dizer por quê e o que fazer. Para "Atenção primeiro" vazia, SHALL explicar o critério de 90% de precisão para "com ação".

#### Scenario: Atenção primeiro vazia
- **WHEN** nenhum item está em `attention` e a pessoa filtra essa faixa
- **THEN** aparece o estado vazio com a explicação e um botão para a revisão humana

### Requirement: Design system único e sem domínio externo

O site SHALL usar só os tokens e componentes de `site/assets/` (Sinal), com tema escuro e claro. Fontes, estilos e scripts MUST ser servidos pelo próprio site, sem CDN nem outro domínio. O vocabulário do site (faixas, severidades, motivos, perguntas) SHALL ser o mesmo do `queue.schema.json`.

#### Scenario: Contrato ganha um valor
- **WHEN** um `enum` de `queue.schema.json` muda sem que `ui.js` mude junto
- **THEN** o teste do site falha

### Requirement: Acessível e leve

O site SHALL funcionar no teclado (`/` busca, `Esc` limpa), SHALL ter foco visível, SHALL respeitar "reduzir movimento" e SHALL renderizar a fila em blocos de 50 itens.

#### Scenario: Movimento reduzido
- **WHEN** o sistema pede movimento reduzido
- **THEN** não há animações e o espectro aparece pronto
