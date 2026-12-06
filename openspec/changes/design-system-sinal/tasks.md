# Tasks

- [x] 1.1 Tokens (`site/assets/css/tokens.css`): primitivos, semânticos e de domínio; temas escuro e claro; movimento reduzido
- [x] 1.2 Base (`base.css`): tipografia, malha de fundo, layout, revelação ao rolar
- [x] 1.3 Componentes (`components.css` + funções em `assets/js/ui.js`): faixa, severidade, motivo, frescor, régua de P, contribuições, número, repositório, métrica, item da fila, avisos, vazio, carregando
- [x] 2.1 Página da fila (`site/index.html`, `assets/js/fila.js`, `assets/js/spectrum.js`): contadores, espectro, repositórios, busca e filtros na URL, detalhe, métricas
- [x] 2.2 Documentação viva (`site/design-system.html`, `assets/js/ds.js`) e guia `docs/design-system.md`
- [x] 3.1 `publisher`: copiar `site/` para a saída (`--site-dir`), depois da validação; página mínima sem a pasta
- [x] 3.2 Testes (`tests/publisher/test_site.py`): cópia, referências locais, nada de outro domínio, vocabulário igual ao contrato, temas iguais
- [x] 3.3 Conferência visual com os dados reais do branch `data` (escuro, claro e celular)
- [ ] 4.1 Revisão do time (Front) e ajuste de nomes e cores
- [ ] 4.2 Arquivar o change depois do merge

## Workflow follow-up

- Decidir a regra de segurança para severidade alta em "sem ação" (hoje 195 de 299 itens da faixa); o site só sinaliza.
- Se o `queue.json` passar de ~10 MB, change de contrato para dividir a fila por repositório.
