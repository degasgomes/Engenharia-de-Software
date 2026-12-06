# Handoff — FeatureFlow (Sprint 5, reta final)

Atualizado a 6/12/2026. Resume o que foi feito, em que estado está e o que falta até à entrega de 11/12.

## 1. Resumo

- **O Sprint 5 está implementado num PR aberto.** O PR #3 (`feature/sprint-5`, do Afonso, 6/12) tem as 8 funcionalidades obrigatórias e as tarefas de qualidade. A CI está verde, mas ainda **falta a revisão e o merge** na `main`.
- **As alterações locais do Rodrigo continuam por publicar** (dados de exemplo maiores, CSS, README). Tocam nos mesmos ficheiros que o PR #3 e vão dar conflitos (secção 5).
- **Ainda não há a tag `v1.0.0`** nem o deploy configurado.
- **Datas:** o congelamento era a 4/12 (o PR chegou a 6/12); entrega e apresentação a **11/12**; teste escrito a 16/12, às 9h00, na sala 4.02.

## 2. O que está no PR #3 (`feature/sprint-5`)

Commits `a6944e6` (Sprint 5) e `905bbf0` (correção do job E2E na CI). Os números abaixo vêm da mensagem do commit; não foram verificados localmente.

### 2.1 Funcionalidades obrigatórias (68 SP)

| Item | O que foi feito | Onde |
|---|---|---|
| Etiquetas | Tags nos pedidos | `pedidos/models.py`, `componentes/Etiquetas.jsx` |
| Histórico de versões | Edição de pedidos com versões e diferenças | `pedidos/services.py`, `EdicaoPedido.jsx`, `HistoricoPedido.jsx` |
| Triagem com IA | Sugestão de categoria, deteção de duplicados e fusão (os votos passam para o principal) | `integracao_ia/adaptador.py`, `TriagemIA.jsx` |
| Comentários e menções | Comentários com `@handle` e notificação ao mencionado | `colaboracao/`, `Comentarios.jsx` |
| Dependências | Dependências entre User Stories, sem ciclos; estado bloqueada/em risco | `requisitos/models.py`, migração `0002_userstory_depende_de` |
| Workspace da equipa | Página por equipa | `pages/Workspace.jsx`, `backlog/` |
| Métricas | Histórico de estados (`TransicaoEstado`), Lead Time e Cycle Time no Dashboard | app nova `metricas/`, `Dashboard.jsx` |
| Webhook do GitHub | Assinatura HMAC; liga commits e PRs pelo código (`F-012`, `US-007`) | app nova `integracao_github/`, `LigacoesGithub.jsx` |

### 2.2 Qualidade e entrega

| Tarefa | Estado no PR #3 |
|---|---|
| Bug da matriz de Priorização (pedidos sobrepostos) | Corrigido (`frontend/src/matriz.js` e teste `matriz.test.jsx`) |
| Refactoring do back-end (lógica nos `services.py`) | Feito |
| Refactoring do front-end | `components.jsx` dividido em `src/componentes/` |
| Testes | Back-end: 174 (97,5% de cobertura). Front-end: 82. |
| Testes E2E (Playwright) | 5 percursos em `frontend/e2e/` |
| Job E2E na CI | Feito e verde |
| Job de deploy na CI | Feito: publica as imagens em `ghcr.io` e chama os deploy hooks. Só corre num push para a `main`. |
| Versão | `1.0.0` no `package.json` (falta a tag no Git) |
| README e `.env.example` | Atualizados (`GITHUB_WEBHOOK_SECRET`, `IA_ADAPTADOR`) |
| `.gitattributes` | Novo (finais de linha LF) |

### 2.3 CI do PR #3

| Job | Resultado |
|---|---|
| backend | ✔ |
| frontend | ✔ |
| e2e | ✔ |
| deploy | ignorado (só corre na `main`) |

## 3. Documentos (em `docs/`, fora do Git)

| Documento | O que é |
|---|---|
| `Sprint5_Plano_Completo.pdf` | Plano do Sprint 5 (12 páginas): backlog, subtarefas, critérios, plano dia a dia, guião da apresentação, riscos |
| `Sprint5_Checklist_Qualidade.md` | Checklist das 9 tarefas de qualidade e entrega |
| `Sprint4_Plano_Completo.pdf` | Plano do Sprint 4 |
| `~/Downloads/FeatureFlow_Manual_Completo.pdf` | Manual da aplicação (versão do Sprint 4; não tem os ecrãs do Sprint 5) |

## 4. Como correr

```bash
open -a Docker
cd ~/Desktop/estrabalho
git fetch && git checkout feature/sprint-5
docker compose up --build
```

Abrir http://localhost:5173. A API está em http://localhost:8000/api/v1/docs.

| Perfil | Email | Palavra-passe |
|---|---|---|
| Gestor de Produto (e admin) | tiago@exemplo.pt | demo-gestor-2026 |
| Gestora de Projeto | ines@exemplo.pt | demo-equipa-2026 |
| Programador | rui@exemplo.pt, marta@exemplo.pt | demo-equipa-2026 |
| Cliente | sofia@, joao@, ana@, miguel@, carla@exemplo.pt | demo-cliente-2026 |

As contas novas (ana, miguel, carla, marta) só existem com os dados de exemplo locais do Rodrigo (secção 5). Confirmem no README do PR #3 quais as contas que ficam.

Testes E2E (com a aplicação a correr):

```bash
cd frontend && npm run e2e
```

Para voltar aos dados limpos antes de apresentar:

```bash
docker compose down -v
```

## 5. Alterações locais por publicar (computador do Rodrigo)

Branch local `feature/sprint-4` (já está na `main`), com 4 ficheiros alterados e sem commit:

| Ficheiro | Mudança local | Também alterado no PR #3? |
|---|---|---|
| `backend/fixtures/dados_exemplo.json` | Dados maiores: 264 objetos (9 utilizadores, 30 pedidos, 61 votos, 19 stories, 2 sprints, 3 releases, 106 notificações) | Sim. O PR tem 49 objetos, com os dados novos do Sprint 5 (tags, versões, transições, comentários) |
| `backend/tests/test_priorizacao.py` | Teste dos dados: 5 pedidos por estado | Sim |
| `frontend/src/estilos.css` | `.barras` com `gap`, `.barra` com `flex: 1`, `.pesquisa` mais flexível | Sim |
| `README.md` | Contagens dos dados e contas | Sim |

**Decisão a tomar:** juntar os dados grandes aos dados do Sprint 5 (dá trabalho, mas a demonstração fica mais rica) ou largar as alterações locais e ficar com os dados do PR #3. Se forem juntar, façam-no depois do merge do PR #3, numa branch nova a partir da `main`, e acrescentem aos dados grandes os modelos novos (tags, versões, `TransicaoEstado`, comentários), para as métricas e o histórico terem conteúdo.

## 6. Próximos passos (até 11/12)

1. **Rever o PR #3** (alguém que não seja o Afonso), testar localmente com `docker compose up --build` e fazer merge na `main`.
2. **Dados de exemplo:** decidir o que fazer com as alterações locais (secção 5).
3. **Deploy:** escolher o alojamento e pôr `DEPLOY_HOOK_BACKEND` e `DEPLOY_HOOK_FRONTEND` nos GitHub Secrets. Sem eles, o job de deploy só publica as imagens e deixa um aviso.
4. **Release:** depois do merge, criar a tag `v1.0.0` na `main` e a Release no GitHub, com notas do que entrou nos Sprints 3, 4 e 5.
5. **Diagramas** (para a entrega e para o teste de 16/12): pôr nas Classes, no ER, no C4, nos Estados e nos Casos de Uso os modelos novos (`Tag`, versões, `Comentario`, `TransicaoEstado`, ligações do GitHub, `depende_de`) e as apps novas `metricas` e `integracao_github`.
6. **Jira:** fechar as histórias S5-01 a S5-08 e as tarefas de qualidade, ligadas ao PR #3; atas da Review e da Retrospetiva.
7. **Apresentação:** slides, dois ensaios e vídeo de reserva. Guião na secção 10 do `Sprint5_Plano_Completo.pdf`.
8. **Manual:** atualizar o manual com os ecrãs novos, se houver tempo.
9. **Antes de apresentar:** `docker compose down -v` e `docker compose up --build`.

## 7. Regras combinadas com a equipa

- **Só código no GitHub:** os documentos ficam em `docs/`, que está no `.gitignore`.
- **Chaves e segredos:** ficam no `.env` ou nos GitHub Secrets; nunca no Git.
- **Commits e pushes:** só quando alguém da equipa pedir.
- **Pull requests:** todo o código entra por PR, com a CI verde e revisão de alguém que não seja o autor.
- **Commits:** levam a chave do Jira (`EDS-xx: ...`).
