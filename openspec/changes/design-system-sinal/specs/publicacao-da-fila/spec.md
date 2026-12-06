## MODIFIED Requirements

### Requirement: Publicação diária no Pages

O job diário SHALL publicar `public/` (`queue.json`, `metrics.json` e o site estático de `site/`: `index.html`, `design-system.html` e `assets/`) no GitHub Pages depois de atualizar o branch `data`, num job com permissão só de Pages. O site SHALL ser copiado só depois que `queue.json` e `metrics.json` passam nos contratos, e os JSONs SHALL ser gravados depois do site. Sem a pasta `site/`, a publicação SHALL gravar a página mínima com os links para os JSONs.

#### Scenario: Execução do job
- **WHEN** o job diário termina a atualização dos dados
- **THEN** `https://cbdgm.github.io/sad-fila-triagem/queue.json` passa a servir a fila nova e `https://cbdgm.github.io/sad-fila-triagem/` mostra a fila

#### Scenario: Fila fora do contrato
- **WHEN** a fila montada não passa no `queue.schema.json`
- **THEN** nem os JSONs nem o site são gravados

#### Scenario: Sem pasta do site
- **WHEN** `--site-dir` aponta para uma pasta que não existe
- **THEN** `index.html` é a página mínima com os links para `queue.json` e `metrics.json`
