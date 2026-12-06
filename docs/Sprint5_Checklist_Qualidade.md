# Sprint 5 — Checklist de qualidade e entrega

Prazos: funcionalidades congeladas a 4/12 · entrega final a 11/12.

## 1. Corrigir a sobreposição na matriz de Priorização (Bug) — até 4/12
- [ ] Agrupar os pedidos por (impacto, esforço) em `frontend/src/pages/Priorizacao.jsx`
- [ ] Espalhar os pedidos da mesma célula (em círculo ou em fila), ou mostrar um contador que abre a lista
- [ ] Teste com dois pedidos de impacto 4 e esforço 2, com os dois códigos visíveis
- [ ] Verificar com os dados de exemplo que todos os códigos se leem

## 2. Refactoring do back-end — 5 e 6/12
- [ ] Passar a lógica de `pedidos/views.py` para `pedidos/services.py`
- [ ] Fazer o mesmo em `requisitos`, `backlog` e `roadmap`
- [ ] As views só recebem o pedido HTTP, chamam o serviço e respondem
- [ ] `ruff check .` e `ruff format .` sem erros
- [ ] Todos os testes do back-end passam
- [ ] Registar no Jira o antes e o depois de 1 ou 2 exemplos

## 3. Refactoring do front-end — 5 e 6/12
- [ ] Juntar `fetch`, cabeçalhos e erros numa só função em `api.js`
- [ ] As páginas usam `useDados` / `usePedidos` e deixam de chamar `fetch`
- [ ] Separar `components.jsx` em ficheiros em `src/componentes/`
- [ ] Tirar partes de `UserStories.jsx` e `DetalhePedido.jsx` para componentes
- [ ] `npm run lint` sem avisos
- [ ] `npm test` passa

## 4. Testes E2E com Playwright — 5 e 6/12
- [ ] `npm i -D @playwright/test` e `npx playwright install` em `frontend/`
- [ ] Criar `frontend/playwright.config.js` (`baseURL: http://localhost:5173`)
- [ ] Juntar o script `"e2e": "playwright test"` ao `package.json`
- [ ] Percurso 1: o cliente entra, submete um pedido e vota
- [ ] Percurso 2: o gestor faz a triagem, aprova e prioriza na matriz
- [ ] Percurso 3: gerar uma User Story com IA, acrescentar critérios e pô-la num Sprint
- [ ] Percurso 4: associar o pedido a uma Release e publicá-la; o cliente vê a notificação
- [ ] Percurso 5: comentário com @menção e notificação ao mencionado (depende do S5-05)
- [ ] Correr sem chave de IA (adaptador falso) e com os dados de exemplo
- [ ] Esperas por elementos e nunca por tempos fixos
- [ ] `npm run e2e` passa 3 vezes seguidas numa base limpa

## 5. Job E2E na CI — 7/12
- [ ] Job `e2e` no workflow em `.github/workflows/`
- [ ] `docker compose up -d --build` e esperar que o backend responda
- [ ] `npm ci`, `npx playwright install --with-deps chromium`, `npm run e2e`
- [ ] Guardar o relatório do Playwright como artefacto quando falha
- [ ] Job verde num PR

## 6. Job de deployment na CI — 7/12
- [ ] Escolher onde fazer o deploy (Render, Railway, Fly.io ou servidor da UBI)
- [ ] Workflow que corre só num push para a `main`, depois dos testes
- [ ] Construir as imagens do backend e do frontend e publicá-las em `ghcr.io`
- [ ] Deploy automático no ambiente escolhido
- [ ] Segredos nos GitHub Secrets (chave de IA, segredo do webhook, base de dados)
- [ ] A aplicação abre no URL público depois de um merge

## 7. Release v1.0.0 com notas — 8/12
- [ ] `version` = `1.0.0` em `frontend/package.json` e em `backend/pyproject.toml`
- [ ] Tag `v1.0.0` na `main` depois do congelamento
- [ ] Release no GitHub com notas: o que entrou nos Sprints 3, 4 e 5, como correr e limitações conhecidas

## 8. Atualizar os diagramas — 8/12
- [ ] Classes (EDS-13): `Tag`, `VersaoPedido`, `Comentario`, `TransicaoEstado`, ligação ao GitHub, dependências da `UserStory`
- [ ] ER (EDS-14): as mesmas tabelas e relações
- [ ] C4 (EDS-11): o GitHub como sistema externo (webhook); workspace e métricas
- [ ] Estados: story bloqueada/em risco; pedido fundido passa a Rejeitado
- [ ] Casos de uso (EDS-12): comentar e mencionar, fundir duplicados, ver o workspace, ver as métricas
- [ ] Confirmar que os nomes nos diagramas são iguais aos do código

## 9. README final e `.env.example` — 8/12
- [ ] README: funcionalidades por sprint
- [ ] README: como correr (Docker, testes, testes E2E)
- [ ] README: contas de demonstração
- [ ] README: arquitetura em resumo e ligação para a Release `v1.0.0`
- [ ] `.env.example`: `GITHUB_WEBHOOK_SECRET=` e as variáveis do deployment, sem valores reais
- [ ] Testar: clonar numa pasta nova, seguir o README e a aplicação funciona
