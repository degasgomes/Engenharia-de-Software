# FeatureFlow

**Feature Request & Product Roadmap Management System**: projeto de Engenharia de Software da
Universidade da Beira Interior, ano letivo 2026/27. Versão **1.0.0**.

O FeatureFlow junta num só sítio os pedidos de funcionalidades dos clientes e transforma-os em
trabalho planeado:

1. um **Cliente** submete um pedido ("o que precisas?" e "que problema resolve?");
2. os outros clientes **votam** nos pedidos que também querem;
3. a **IA faz a triagem** (categoria, prioridade e possíveis duplicados) e o **Gestor de
   Produto** avalia o esforço e o impacto e **aprova** ou **rejeita** o pedido;
4. os pedidos aprovados dão origem a **User Stories** (com um esboço escrito por IA), que entram
   em **Sprints**; os pedidos são planeados em **Releases** do roadmap e o cliente é avisado
   quando o pedido fica Planeado, Em Desenvolvimento e Lançado;
5. a equipa discute os pedidos com **comentários e @menções**, e os **commits e pull requests do
   GitHub** ficam ligados ao pedido e às stories, para haver rastreabilidade até ao código;
6. o **Dashboard** mostra as métricas (lead time, cycle time, progresso do roadmap, carga das
   equipas e stories em risco).

## Índice

- [Equipa](#equipa)
- [História do projeto](#história-do-projeto)
- [Como correr](#como-correr)
- [Contas de demonstração](#contas-de-demonstração)
- [Funcionalidades](#funcionalidades)
- [Arquitetura](#arquitetura)
- [Modelo de dados](#modelo-de-dados)
- [Estrutura do repositório](#estrutura-do-repositório)
- [API](#api-apiv1)
- [Regras de negócio](#regras-de-negócio)
- [Ligação ao GitHub (webhook)](#ligação-ao-github-webhook)
- [Variáveis de ambiente](#variáveis-de-ambiente)
- [Testes e qualidade](#testes-e-qualidade)
- [Deployment](#deployment)
- [Segurança](#segurança)
- [Fluxo de trabalho](#fluxo-de-trabalho)
- [Documentação do projeto](#documentação-do-projeto)
- [Resolução de problemas](#resolução-de-problemas)
- [Notas da versão](#notas-da-versão)

## Equipa

| Número | Nome |
|---|---|
| 51618 | Diogo Gomes |
| 53584 | Rodrigo Ferreira |
| 53702 | Tomé Pedro |
| 54584 | Afonso Paraíba |
| 55129 | Henrique Marques |

## História do projeto

Reconstruída a partir do histórico do Git e dos pull requests.

| Data | Marco | Onde |
|---|---|---|
| 18/10/2026 | Criação do repositório | `655bd4e` |
| 19/10/2026 | Esqueleto inicial (front-end e back-end) e primeira CI com lint e testes | `22166b8`, `bbb44d9` |
| 29/10/2026 | **Mini Sprint 3**: fatia vertical em Django + React (registo, login, pedidos, votos, avaliação, aprovação e rejeição) | `aa03c29` |
| 08/11/2026 | Código alinhado com os diagramas (C4 nível 3, `Release.publicar()`); os documentos saem do repositório, que fica só com código | `32fccb2`, `4470b13` |
| 09/11/2026 | Merge do Mini Sprint 3 na `main` | PR #1 |
| 11/11/2026 | **Sprint 4**: Worker e Redis, User Stories com IA, critérios de aceitação, Sprints e Definition of Ready, equipas, roadmap e notificações | `04a7d58`, `b600d6f` |
| 22/11/2026 | Merge do Sprint 4 na `main` | PR #2 |
| 06/12/2026 | **Sprint 5**: triagem com IA e fusão de duplicados, etiquetas, versões e histórico de estados, comentários e @menções, dependências, webhook do GitHub, métricas, workspace, E2E e deploy na CI | PR #3 (`a6944e6`, `905bbf0`) |
| 06/12/2026 | Correções do Sprint 5: imagens de produção, deploy no Render, fusão completa de duplicados, N+1 nas métricas, anexos em produção | PR #4 |
| Dezembro 2026 | **Versão 1.0.0** | tag `v1.0.0` |

| Sprint | Conteúdo |
|---|---|
| Mini Sprint 3 | Registo e login, submeter pedidos, votar, avaliar, aprovar e rejeitar |
| Sprint 4 | Worker e Redis, User Stories geradas com IA, critérios de aceitação, Product Backlog e quadro de estados, Sprints e Definition of Ready, equipas, Releases e Milestones, roadmap, notificações |
| Sprint 5 | Triagem com IA (duplicados, categoria e prioridade sugerida) e fusão de duplicados, etiquetas, edição de pedidos com histórico de versões, histórico de estados, comentários e @menções, dependências entre stories (bloqueada e em risco), ligação a commits e pull requests do GitHub, métricas (lead time e cycle time), workspace da equipa, matriz de priorização sem sobreposição, testes E2E, imagens de produção e deploy |

## Como correr

É preciso ter o [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado.

1. Clonar o repositório e entrar na pasta:

   ```bash
   git clone git@github.com:degasgomes/Engenharia-de-Software.git
   cd Engenharia-de-Software
   ```

2. Abrir o Docker, se ainda não estiver aberto. No macOS, espera até a baleia na barra de cima ficar parada:

   ```bash
   open -a Docker
   ```

3. Arrancar os cinco serviços (base de dados, Redis, back-end, Worker e front-end):

   ```bash
   docker compose up --build
   ```

   Deixa este terminal aberto. O sistema está pronto quando aparecer
   `Starting development server at http://0.0.0.0:8000/`.

4. Abrir o site em **http://localhost:5173** e entrar com uma das
   [contas de demonstração](#contas-de-demonstração).

| Serviço | Endereço |
|---|---|
| Aplicação web | http://localhost:5173 |
| API | http://localhost:8000/api/v1/ (sem login responde 401) |
| Documentação da API (OpenAPI) | http://localhost:8000/api/v1/docs |
| Admin do Django | http://localhost:8000/admin/ |

Na primeira execução, o back-end aplica as migrações e carrega os dados de exemplo
(`backend/fixtures/dados_exemplo.json`, 377 objetos): 9 utilizadores, 1 equipa, 32 pedidos em
todos os estados (com etiquetas, versões, histórico de estados e comentários), 61 votos, 23 User
Stories, 2 Sprints (um terminado e um a decorrer), 3 Releases (uma publicada), 109 notificações e
2 ligações ao GitHub. Os dados só são carregados numa base de dados vazia e só porque
o `docker-compose.yml` define `CARREGAR_DADOS_EXEMPLO=1`.

Os e-mails não são enviados de verdade em desenvolvimento: aparecem no registo do Worker
(`docker compose logs worker`).

### Usar a IA real (opcional)

Sem configuração, o sistema usa um **adaptador falso**, que devolve respostas fixas e não faz
chamadas à rede. Para usar a IA real (Claude, ADR-009) na geração de User Stories e na triagem,
copia `.env.example` para `.env`, põe a tua chave em `ANTHROPIC_API_KEY` e volta a arrancar. O
`.env` não entra no Git.

### Parar e recomeçar

| Para… | Comando |
|---|---|
| Parar | `Ctrl+C` no terminal do `docker compose up`, ou `docker compose down` noutro terminal |
| Voltar aos dados de exemplo (apaga a base de dados) | `docker compose down -v` e depois `docker compose up --build` |

## Contas de demonstração

| Perfil | Email | Palavra-passe |
|---|---|---|
| Gestor de Produto (também admin do Django) | `tiago@exemplo.pt` | `demo-gestor-2026` |
| Cliente | `sofia@exemplo.pt` | `demo-cliente-2026` |
| Cliente | `joao@exemplo.pt`, `ana@exemplo.pt`, `miguel@exemplo.pt`, `carla@exemplo.pt` | `demo-cliente-2026` |
| Gestora de Projeto | `ines@exemplo.pt` | `demo-equipa-2026` |
| Programador | `rui@exemplo.pt`, `marta@exemplo.pt` | `demo-equipa-2026` |

O registo público cria sempre contas de **Cliente**. Os outros perfis atribuem-se no admin do Django.

## Funcionalidades

### Cliente
- Criar conta, entrar e sair.
- Submeter um pedido com título, problema, categoria (opcional) e anexo (opcional, até 10 MB).
  Enquanto escreve, a aplicação mostra pedidos semelhantes, para evitar duplicados.
- Receber um e-mail de confirmação ao submeter. Em desenvolvimento, o e-mail aparece na consola do back-end.
- Ver todos os pedidos, pesquisar, filtrar por estado e por categoria, e ordenar.
- Votar e retirar o voto. Em pedidos rejeitados ou lançados já não se vota.
- Ver "Os meus pedidos", "Votados por mim" e o detalhe de cada pedido, incluindo a justificação
  quando é rejeitado.
- Ver o roadmap com as Releases e os Milestones e mudar para a **Visão Executiva**, que mostra só
  as Releases, os Milestones e os pedidos de cada uma, com a opção de os agrupar por categoria.
- Mudar o **nome e a palavra-passe** em *O meu perfil* (clicar no nome, no menu). O e-mail e o
  perfil são geridos pelo administrador.
- Receber uma notificação, na aplicação e por e-mail, quando um pedido que submeteu ou em que
  votou fica Planeado, Em Desenvolvimento ou Lançado.
- Pôr **etiquetas** (até 8) nos pedidos, separadas por vírgulas.
- **Editar** os seus pedidos (enquanto não estão Rejeitados nem Lançados). Cada alteração fica
  guardada como uma versão, no separador *Histórico*, com o histórico de estados.
- **Comentar** os pedidos e **mencionar** pessoas com `@nome` (a parte do e-mail antes do `@`).
  Quem é mencionado recebe uma notificação e um e-mail.
- Ver, na *Rastreabilidade*, os commits e pull requests do GitHub ligados ao pedido.

### Gestor de Produto
- Tudo o que o Cliente faz.
- Definir o esforço e o impacto (de 1 a 5) e ver o score.
- Aprovar um pedido (só com a estimativa feita) ou rejeitá-lo com justificação.
- Usar a matriz Impacto × Esforço e o ranking dos pedidos por score.
- Consultar o Dashboard com os indicadores, os pedidos por estado, os mais votados e o progresso de cada Release.
- Gerar o esboço de uma User Story com IA a partir de um pedido aprovado, editá-lo ou descartá-lo.
- Escrever critérios de aceitação (Dado/Quando/Então) e ordenar o Product Backlog.
- Criar Releases e Milestones, associar pedidos aprovados e publicar a Release.
- **Triagem com IA** em cada pedido Em Triagem: prioridade sugerida (impacto e esforço, com
  justificação), categoria sugerida e possíveis duplicados. A IA só sugere: o Gestor aplica a
  sugestão ou decide à mão.
- **Fundir duplicados**: o pedido duplicado fica Rejeitado e aponta para o original. Os votos, as
  etiquetas e os comentários passam para o original (um utilizador nunca conta duas vezes).
- Editar qualquer pedido que ainda não esteja terminado.
- **Partilhar o roadmap** com quem não tem conta: na Visão Executiva, *Gerar link de partilha*
  cria um link só de leitura (`/partilha/<token>`). *Revogar* corta o acesso de imediato.

### Gestor de Projeto
- Criar equipas e Sprints.
- Mover User Stories para o Sprint. Uma story sem critérios de aceitação é recusada
  (Definition of Ready).
- Atribuir um responsável da equipa a cada story.
- Ver a carga da equipa: os Story Points do Sprint face à capacidade da equipa e de cada membro.
- Definir **dependências** entre User Stories. Uma story que depende de outra por concluir fica
  **bloqueada** e não arranca; uma story de um Sprint terminado, ou a terminar com a story
  bloqueada, fica **em risco**.
- Abrir o **workspace** de cada equipa: Sprint atual com o quadro, carga por membro, stories em
  risco e a conversa recente nos pedidos da equipa.
- Ver a **Velocity** no Dashboard: os Story Points concluídos nos últimos cinco Sprints de cada
  equipa e a média dos que já terminaram. Os indicadores voltam a ser lidos de 30 em 30 segundos.
- Receber um **alerta de atraso** (notificação e e-mail) quando uma story de um pedido numa
  Release está Em Progresso há mais tempo do que o Cycle Time médio das stories concluídas com a
  mesma estimativa. O alerta chega uma vez por story e também aparece no Dashboard.

### Programador
- Ver o backlog e os Sprints e mover as stories no quadro (A Fazer → Em Progresso → Em Revisão →
  Concluído).

### Ecrãs

| Ecrã | Caminho | Para quê |
|---|---|---|
| Entrar / Criar conta | `/entrar` | Autenticação |
| Dashboard | `/` | Indicadores gerais, lead time, cycle time, progresso do roadmap, stories em risco, alertas de atraso, Velocity e carga das equipas |
| Pedidos | `/pedidos` | Lista com pesquisa, filtros e votos |
| Submeter pedido | `/pedidos/novo` | Formulário com pedidos semelhantes |
| Detalhe do pedido | `/pedidos/{id}` | Estado, votos, anexos e, para o Gestor, estimativa e decisão |
| Priorização | `/priorizacao` | Matriz Impacto × Esforço (pedidos com os mesmos valores afastam-se, para todos os códigos se lerem) e ranking |
| User Stories | `/user-stories` | Gerar com IA, Product Backlog, critérios e quadro de estados |
| Backlog e Sprint | `/backlog` | Criar Sprints e mover stories com Definition of Ready |
| Roadmap | `/roadmap` | Roadmap visual (Gantt), Releases, Milestones e publicação; Visão Executiva e links de partilha |
| Roadmap partilhado | `/partilha/{token}` | Visão Executiva só de leitura, sem conta |
| O meu perfil | `/perfil` | Mudar o nome e a palavra-passe |
| Equipas | `/equipas` | Equipas e membros |
| Workspace da equipa | `/equipas/{id}` | Sprint atual, quadro, carga, stories em risco e conversa recente |
| Notificações | `/notificacoes` | Avisos das mudanças de estado dos pedidos |

Os Clientes não veem User Stories, Backlog e Sprint nem Equipas.

A aplicação tem **modo claro e modo escuro**. O botão ☀️/🌙 do cabeçalho troca o tema e a escolha
fica guardada no browser; na primeira visita segue a preferência do sistema.

## Arquitetura

O sistema é **cliente-servidor em camadas**, com o back-end organizado como **monólito modular**
(ADR-001). As decisões de arquitetura estão registadas como ADRs (ver
[Documentação do projeto](#documentação-do-projeto)).

```
 Utilizadores ──HTTPS──▶ Aplicação Web (React + Vite) ──REST/JSON──▶ API (Django + DRF) ──ORM──▶ PostgreSQL
                                                                         │      │      │
                                                                         │      │      └──▶ Serviço de IA (Claude)
                                                                         │      └──▶ Fila Redis ──▶ Worker Celery ──▶ E-mail
                                                       GitHub ──webhook──┘
```

| Peça | Tecnologia |
|---|---|
| Front-end | React 18, Vite 5, React Router 6 |
| Back-end | Python 3.12, Django 5.2, Django REST Framework, SimpleJWT, drf-spectacular |
| Base de dados | PostgreSQL 16 (SQLite quando não há base configurada, para testes locais) |
| Palavras-passe | Argon2 |
| Tarefas em segundo plano | Celery 5 com Redis 7 (ADR-004) |
| IA | API da Anthropic, modelo Claude Opus 5.5, atrás de um adaptador (ADR-003 e ADR-009) |
| Produção | gunicorn e WhiteNoise (back-end), nginx (front-end), Render |
| Infraestrutura | Docker Compose, GitHub Actions, GitHub Container Registry |
| Qualidade | pytest, pytest-cov, ruff, ESLint, Vitest, React Testing Library, Playwright |

No back-end há quatro camadas:

1. **API**: views, serializers e permissões por perfil (`contas/permissions.py`).
2. **Serviços de domínio**: as regras de negócio, em `services.py` de cada módulo.
3. **Acesso a dados**: modelos Django e ORM.
4. **Adaptadores de integração**: IA (`integracao_ia`), GitHub (`integracao_github`) e e-mail (Worker).

Os módulos falam uns com os outros só através de funções de serviço.

## Modelo de dados

| Módulo | Modelos |
|---|---|
| `contas` | `Utilizador` (com `Perfil`: Cliente, Gestor de Produto, Gestor de Projeto, Programador), `Equipa` |
| `pedidos` | `Pedido` (com `EstadoPedido`), `Categoria`, `Tag`, `Anexo`, `VersaoPedido`, `TransicaoEstado` |
| `priorizacao` | `Voto` (chave primária composta utilizador + pedido) |
| `requisitos` | `UserStory` (com `EstadoStory` e a auto-relação `depende_de`), `CriterioAceitacao` |
| `backlog` | `Sprint` |
| `roadmap` | `Release`, `Milestone` |
| `colaboracao` | `Comentario` (com os mencionados), `Notificacao` |
| `integracao_github` | `LigacaoGithub` (commit ou pull request, ligado a um pedido ou a uma story) |

O diagrama de classes (EDS-13) e o modelo entidade-relação (EDS-14) descrevem estes modelos.

## Estrutura do repositório

```
backend/                Django + DRF
  config/               settings, URLs (/api/v1/) e Celery
  contas/               Utilizador, Perfil, Equipa, registo, JWT, permissões por perfil
  pedidos/              Pedido, Categoria, Tag, Anexo, VersaoPedido, TransicaoEstado, estados e
                        transições, triagem com IA e fusão de duplicados
  priorizacao/          Voto, votar e avaliar
  requisitos/           UserStory, CriterioAceitacao, gerar com IA, quadro de estados, dependências
  backlog/              Sprint, Definition of Ready e workspace da equipa
  roadmap/              Release, Milestone, associar pedidos e publicar
  colaboracao/          Notificacao, Comentario (com @menções) e a tarefa de e-mail do Worker
  integracao_ia/        adaptador do serviço de IA (real e falso): User Stories e triagem
  integracao_github/    LigacaoGithub e o webhook de commits e pull requests
  metricas/             lead time, cycle time, progresso do roadmap e carga das equipas
  fixtures/             dados de exemplo
  tests/                testes pytest
  Dockerfile            alvos "desenvolvimento" e "producao"
  entrypoint.sh         migra a base de dados e, se pedido, carrega os dados de exemplo
frontend/               React + Vite
  src/api.js            módulo único de chamadas à API (tokens, renovação, endpoints)
  src/sessao.jsx        sessão do utilizador e perfil
  src/pages/            um ficheiro por ecrã
  src/componentes/      componentes partilhados (Pagina, Estado, Comentarios, TriagemIA, …)
  src/matriz.js         posição dos pedidos na matriz Impacto × Esforço
  src/gantt.js          cálculo do roadmap visual
  src/tema.js           modo claro e modo escuro
  src/testes/           testes Vitest
  e2e/                  testes E2E (Playwright)
  Dockerfile            alvos "desenvolvimento" (Vite) e "producao" (nginx)
  nginx.conf.template   nginx de produção: site, /api e /media
docker-compose.yml      serviços db, redis, backend, worker e frontend (desenvolvimento)
render.yaml             Blueprint do Render (deploy)
.env.example            modelo do ficheiro .env
.github/                CI (workflows/ci.yml) e modelo de pull request
```

## API (`/api/v1/`)

Todos os endpoints, exceto os de autenticação e o do roadmap partilhado, precisam do cabeçalho
`Authorization: Bearer <access>`.

| Método | Endpoint | Quem | Descrição |
|---|---|---|---|
| POST | `/auth/registo` | público | Cria uma conta de Cliente |
| POST | `/auth/token` | público | Login (`email`, `password`) → `access` e `refresh` |
| POST | `/auth/token/renovar` | público | Renova o token de acesso |
| GET, PATCH | `/auth/eu` | autenticado | Dados do utilizador atual; `PATCH` muda o `nome` |
| POST | `/auth/eu/palavra-passe` | autenticado | Muda a palavra-passe (`atual`, `nova`) → 204 |
| GET | `/pedidos` | autenticado | Lista de pedidos, ordenada por votos |
| POST | `/pedidos` | autenticado | Submete um pedido (multipart, `anexo` opcional) → 201 |
| GET | `/pedidos/{id}` | autenticado | Detalhe de um pedido |
| PATCH | `/pedidos/{id}` | Gestor | Define `esforco` e `impacto` (1 a 5) |
| POST | `/pedidos/{id}/aprovar` | Gestor | Aprova; 400 sem esforço e impacto |
| POST | `/pedidos/{id}/rejeitar` | Gestor | Rejeita; `justificacao` obrigatória |
| POST | `/pedidos/{id}/votos` | autenticado | Vota → 201 (200 se já tinha votado) |
| DELETE | `/pedidos/{id}/votos` | autenticado | Retira o voto → 200 |
| GET | `/categorias` | autenticado | Lista de categorias |
| POST | `/pedidos/{id}/user-stories` | Gestor de Produto | Gera uma User Story com IA; 400 se o pedido não estiver aprovado |
| PATCH | `/pedidos/{id}/editar` | autor ou Gestor de Produto | Edita título, descrição, categoria e etiquetas; cria uma versão |
| GET | `/pedidos/{id}/versoes` | autenticado | Histórico de versões do pedido |
| GET | `/pedidos/{id}/historico` | autenticado | Histórico de estados do pedido |
| GET, POST | `/pedidos/{id}/comentarios` | autenticado | Lista e cria comentários; `@nome` avisa o mencionado |
| POST | `/pedidos/{id}/fundir` | Gestor de Produto | Marca o pedido como duplicado de `destino` e passa os votos, as etiquetas e os comentários |
| GET | `/mencionaveis` | autenticado | Quem se pode mencionar (`handle`) |
| GET | `/metricas` | autenticado | Indicadores do Dashboard (Velocity, alertas de atraso e carga das equipas só para a equipa interna) |
| GET | `/equipas/{id}/workspace` | equipa | Workspace da equipa |
| POST | `/github/webhook` | assinatura do GitHub | Recebe `push` e `pull_request` e liga-os a pedidos e stories |
| GET, POST | `/user-stories` | equipa / Gestores | Product Backlog; criar uma story manual |
| PATCH, DELETE | `/user-stories/{id}` | Gestores | Editar (descrição, Story Points, responsável, `depende_de`) ou descartar |
| POST | `/user-stories/{id}/criterios` | Gestores | Acrescenta um critério Dado/Quando/Então |
| DELETE | `/user-stories/{id}/criterios/{cid}` | Gestores | Retira um critério |
| POST | `/user-stories/{id}/estado` | equipa | Move a story no quadro; 400 se saltar colunas |
| POST | `/user-stories/{id}/mover` | Gestores | Sobe ou desce a story no backlog |
| GET, POST | `/sprints` | equipa / Gestores | Lista e cria Sprints |
| POST | `/sprints/{id}/user-stories` | Gestores | Move uma story para o Sprint; **422** sem critérios |
| DELETE | `/sprints/{id}/user-stories/{sid}` | Gestores | Devolve a story ao Product Backlog |
| GET, POST | `/equipas` | equipa / Gestores | Lista e cria equipas |
| POST, DELETE | `/equipas/{id}/membros` | Gestores | Junta ou retira um membro |
| GET | `/roadmap` e `/releases` | autenticado | Releases com pedidos e Milestones |
| POST | `/releases` | Gestores | Cria uma Release |
| POST | `/releases/{id}/pedidos` | Gestores | Associa um pedido aprovado (passa a Planeado) |
| POST | `/releases/{id}/milestones` | Gestores | Cria um Milestone |
| POST | `/releases/{id}/publicar` | Gestores | Publica a Release (pedidos passam a Lançado) |
| GET, POST | `/roadmap/partilhas` | Gestores | Links de partilha ativos; criar um link |
| DELETE | `/roadmap/partilhas/{id}` | Gestores | Revoga o link → 204 |
| GET | `/publico/roadmap/{token}` | público | Visão Executiva do roadmap; 404 se o link não existir ou estiver revogado |
| GET | `/notificacoes` | autenticado | As notificações do próprio utilizador |
| PATCH | `/notificacoes/{id}` | autenticado | Marca como lida |
| POST | `/notificacoes/marcar-todas` | autenticado | Marca todas como lidas |

"Equipa" são todos os perfis menos o Cliente. "Gestores" são o Gestor de Produto e o Gestor de Projeto.

A documentação interativa (OpenAPI/Swagger) está em http://localhost:8000/api/v1/docs.

## Regras de negócio

| Regra | Onde é garantida |
|---|---|
| Um voto por utilizador e pedido | Chave primária composta da tabela `voto` |
| Não se vota nem se retira o voto em pedidos Rejeitados ou Lançados (403) | `Pedido.aceita_votos`, `priorizacao/services.py` |
| Depois de submetido, o pedido recebe o e-mail de confirmação e passa a Em Triagem | `pedidos/services.py` |
| Só se aprova ou rejeita um pedido Em Triagem | `Pedido.aprovar()` e `Pedido.rejeitar()` |
| Aprovar exige esforço e impacto | `Pedido.aprovar()` |
| Rejeitar exige justificação | `Pedido.rejeitar()` |
| Só o Gestor de Produto avalia, aprova e rejeita | `contas/permissions.py` |
| Score = 100 × impacto × (6 − esforço) / 25 | `frontend/src/formatos.js` |
| A IA só sugere: no máximo 2 tentativas; se falhar, a story nasce com a descrição do pedido e sem critérios | `requisitos/services.py` |
| Definition of Ready: uma story só entra num Sprint com pelo menos um critério (422) | `UserStory.esta_pronta()`, `backlog/services.py` |
| O responsável por uma story tem de ser da equipa do Sprint | `requisitos/serializers.py` |
| Associar um pedido aprovado a uma Release passa-o a Planeado | `Pedido.planear()`, `roadmap/services.py` |
| A 1.ª story em Em Progresso passa o pedido Planeado a Em Desenvolvimento | `requisitos/services.py` |
| Publicar a Release passa os pedidos a Lançado e fecha a Release | `roadmap/services.py` |
| Se o pedido já tiver uma story em curso quando entra na Release, passa logo a Em Desenvolvimento | `roadmap/services.py` |
| Progresso de uma Release = User Stories concluídas / total (100% depois de publicada) | `Release.progresso()` |
| Só Planeado, Em Desenvolvimento e Lançado avisam o cliente (autor e votantes); aprovar e rejeitar não | `colaboracao/services.py` |
| O e-mail é enviado pelo Worker, nunca dentro do pedido HTTP | `colaboracao/tasks.py` |
| O alerta de atraso compara com o Cycle Time médio das stories concluídas com os mesmos Story Points e só é enviado uma vez por story | `metricas/services.py` |
| Um link de partilha revogado deixa logo de dar acesso; só os Gestores criam e revogam links | `roadmap/views.py` |
| O utilizador só muda o próprio nome e palavra-passe (com a atual); o e-mail e o perfil não | `contas/serializers.py` |
| Cada gravação do pedido cria uma versão; um pedido Rejeitado ou Lançado já não se edita | `pedidos/services.py` |
| Cada mudança de estado do pedido fica no histórico de estados | `Pedido._registar()` |
| A triagem com IA só sugere; se a IA falhar, o pedido segue para a triagem sem sugestões | `pedidos/services.py`, `integracao_ia/adaptador.py` |
| Fundir um duplicado rejeita-o e passa os votos (sem repetidos), as etiquetas e os comentários; o destino tem de aceitar votos | `pedidos/services.py` |
| Uma story bloqueada (depende de outra por concluir) não arranca | `UserStory.mudar_estado()` |
| Uma story não depende de si própria nem fecha um ciclo de dependências | `requisitos/serializers.py` |
| Uma story está em risco se o Sprint terminou, ou termina em 3 dias ou menos e está bloqueada | `UserStory.em_risco` |
| Uma @menção avisa o mencionado (nunca o autor do comentário) na aplicação e por e-mail | `colaboracao/services.py` |
| O webhook só aceita pedidos com assinatura HMAC válida e fica desligado sem segredo | `integracao_github/services.py` |
| Aprovados = pedidos que já passaram a aprovação (Aprovado, Planeado, Em Desenvolvimento, Lançado) | `metricas/services.py` |

Estados de um pedido: `SUBMETIDO` → `EM_TRIAGEM` → `APROVADO` ou `REJEITADO` → `PLANEADO` →
`EM_DESENVOLVIMENTO` → `LANCADO`.

Estados de uma User Story: `A_FAZER` → `EM_PROGRESSO` → `EM_REVISAO` → `CONCLUIDO`. A revisão
pode devolver a story a Em Progresso.

## Ligação ao GitHub (webhook)

O GitHub avisa o FeatureFlow de cada `push` e `pull_request`. Quando a mensagem do commit (ou o
título ou corpo do pull request) menciona `F-012` (um pedido) ou `US-007` (uma User Story), fica
uma ligação, visível em *Rastreabilidade*. Por exemplo: `git commit -m "US-007: agendar o envio"`.

1. Escolhe um segredo e põe-no no `.env` (`GITHUB_WEBHOOK_SECRET=...`); volta a arrancar o sistema.
2. No repositório do GitHub: *Settings → Webhooks → Add webhook*.
3. *Payload URL*: `https://<o teu endereço>/api/v1/github/webhook`. Em desenvolvimento, é preciso
   expor a porta 8000 com um túnel (por exemplo, `ngrok http 8000`).
4. *Content type*: `application/json`. *Secret*: o mesmo valor do `.env`.
5. Eventos: *Just let me select individual events* → **Pushes** e **Pull requests**.

Sem segredo, o webhook responde 503. Com a assinatura errada, responde 403.

## Variáveis de ambiente

Em desenvolvimento nenhuma é obrigatória: o `docker-compose.yml` define as da base de dados e do
Redis, e as restantes vêm do `.env` (modelo em `.env.example`).

| Variável | Onde | Para quê |
|---|---|---|
| `DJANGO_DEBUG` | back-end | `1` em desenvolvimento (por defeito); a imagem de produção define `0` |
| `DJANGO_SECRET_KEY` | back-end | Obrigatória com `DJANGO_DEBUG=0`; sem ela o back-end não arranca |
| `DJANGO_ALLOWED_HOSTS` | back-end | Domínios aceites (por defeito `localhost,127.0.0.1,backend`) |
| `RENDER_EXTERNAL_HOSTNAME` | back-end | Definida pelo Render; o domínio é acrescentado aos aceites |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | back-end | Endereços `https://` de onde o admin do Django aceita formulários |
| `DATABASE_URL` | back-end | `postgresql://utilizador:palavra-passe@host:porta/base` (tem prioridade) |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` | back-end | Alternativa ao `DATABASE_URL`; sem nenhuma, usa SQLite |
| `REDIS_URL` | back-end | Fila do Worker; sem ela, as tarefas correm no próprio pedido |
| `CARREGAR_DADOS_EXEMPLO` | back-end | `1` carrega os dados de exemplo numa base vazia |
| `ANTHROPIC_API_KEY` | back-end | Chave da IA real; sem ela usa-se o adaptador falso |
| `IA_ADAPTADOR`, `IA_MODELO`, `IA_TIMEOUT_SEGUNDOS` | back-end | Escolha do adaptador (`anthropic` ou `falso`), modelo e tempo limite |
| `GITHUB_WEBHOOK_SECRET` | back-end | Segredo do webhook; vazio, o webhook fica desligado |
| `DJANGO_EMAIL_BACKEND`, `DJANGO_DEFAULT_FROM_EMAIL` | back-end | Envio de e-mail (por defeito, para a consola) |
| `PORT`, `GUNICORN_WORKERS` | back-end (produção) | Porta e número de processos do gunicorn |
| `PORT`, `BACKEND_URL` | front-end (produção) | Porta do nginx e endereço do back-end para `/api` e `/media` |
| `DEPLOY_HOOK_BACKEND`, `DEPLOY_HOOK_FRONTEND` | GitHub Secrets | Opcionais: endereços que a CI chama para pedir o deploy |

## Testes e qualidade

| Conjunto | Ferramenta | Quantidade |
|---|---|---|
| Back-end | pytest (PostgreSQL na CI, SQLite local) | 206 testes, cerca de 97% de cobertura (mínimo de 70%, RNF-09) |
| Front-end | Vitest + React Testing Library | 95 testes |
| E2E | Playwright | 6 percursos |
| Lint | ruff (Python), ESLint (JavaScript) | sem erros |

### Back-end (sem Docker)

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements-dev.txt
cd backend
../.venv/bin/pytest --cov --cov-fail-under=70
../.venv/bin/ruff check .
```

Sem base de dados configurada, o back-end usa SQLite, o que chega para os testes locais. Os
testes nunca chamam a IA real nem precisam do Redis: usam um adaptador falso e as tarefas do
Worker correm no próprio processo.

### Front-end

```bash
cd frontend
npm install
npm run lint
npm test
npm run build
```

### Testes E2E (Playwright)

Percorrem a aplicação no browser, como um utilizador. Precisam do sistema a correr
(`docker compose up -d --build`) e correm com os dados de exemplo e o adaptador falso de IA
(**sem** chave da Anthropic):

```bash
cd frontend
npm ci
npx playwright install chromium
npm run e2e
```

| Percurso | O que verifica |
|---|---|
| 1 | O cliente entra, submete um pedido com etiquetas e vota |
| 2 | O gestor faz a triagem com IA, estima, aprova e vê o pedido na matriz de priorização |
| 3 | Gerar uma User Story com IA, acrescentar um critério e pô-la num Sprint |
| 4 | Associar o pedido a uma Release e publicá-la; o cliente vê as notificações |
| 5 | Comentário com `@menção` e notificação ao mencionado |
| 6 | O gestor partilha a Visão Executiva; um visitante sem conta abre o link; depois de revogado, deixa de abrir |

Cada teste cria os seus próprios dados com nomes únicos, por isso podem repetir-se sem limpar a
base de dados. Para ter a certeza de que partem de uma base limpa: `docker compose down -v` e
`docker compose up -d --build`. Se um teste falhar, ficam o ecrã e o trace em `frontend/test-results` (na CI, o relatório HTML é guardado como artefacto).

### Integração contínua

O workflow `.github/workflows/ci.yml` corre em cada pull request e em cada push para `main` e
`develop`:

| Job | O que faz |
|---|---|
| `backend` | ruff, verificação de migrações em falta, pytest em PostgreSQL com cobertura mínima de 70% e carregamento dos dados de exemplo |
| `frontend` | ESLint, Vitest e build |
| `e2e` | Arranca o `docker compose`, corre o Playwright e guarda o relatório como artefacto se falhar |
| `imagens` | Constrói as imagens de produção do back-end e do front-end, sem as publicar |
| `deploy` | Só num push para a `main`, depois dos quatro anteriores: publica as imagens no GitHub Container Registry e chama os deploy hooks, se existirem |

## Deployment

### Imagens de produção

Os dois Dockerfiles têm dois alvos. O `docker compose` usa o alvo `desenvolvimento` (servidores
de desenvolvimento do Django e do Vite, com recarregamento). O alvo `producao` é o último, e é o
que o Render e a CI constroem:

| Imagem | Alvo `producao` |
|---|---|
| Back-end | gunicorn, `DJANGO_DEBUG=0`, sem as dependências de teste, utilizador sem privilégios, ficheiros estáticos pelo WhiteNoise e anexos em `/media/` |
| Front-end | build do Vite servido pelo nginx, que reencaminha `/api` e `/media` para `BACKEND_URL` |

O job `deploy` da CI publica-as em `ghcr.io/degasgomes/engenharia-de-software/backend` e
`/frontend`, com as etiquetas `latest` e o hash do commit.

### Render (Blueprint)

O ficheiro `render.yaml` descreve tudo o que é preciso no plano gratuito do Render: a base de
dados PostgreSQL, a API (`featureflow-eds-api`) e o site (`featureflow-eds`).

1. Entrar em [render.com](https://render.com) com a conta do GitHub.
2. *New → Blueprint* e escolher o repositório `degasgomes/Engenharia-de-Software`.
3. Confirmar. O Render cria a base de dados, gera a `DJANGO_SECRET_KEY`, constrói as duas imagens
   e liga a API à base de dados (`DATABASE_URL`).
4. Opcional: no painel da API, preencher `ANTHROPIC_API_KEY` e `GITHUB_WEBHOOK_SECRET`.
5. Abrir `https://featureflow-eds.onrender.com`. Se o Render der outro nome à API, corrigir
   `BACKEND_URL` no painel do site.

A partir daí, cada commit na `main` é publicado automaticamente, mas só depois de a CI passar
(`autoDeployTrigger: checksPass`).

Notas sobre o plano gratuito:

- Os serviços adormecem sem tráfego; o primeiro pedido depois disso demora cerca de um minuto.
- Não há Redis nem Worker: as tarefas (e-mails) correm no próprio pedido, como nos testes, e a
  verificação dos atrasos (US 4.3) corre quando alguém da equipa abre o Dashboard.
- Para a apresentação, o Blueprint define `CARREGAR_DADOS_EXEMPLO=1`, que cria as contas de
  demonstração, com as palavras-passe públicas deste README. Num serviço real, essa variável não
  se define.
- Os anexos ficam no disco do contentor e perdem-se em cada deploy. Num serviço real iriam para
  um armazenamento de objetos (S3 ou equivalente).

### Outro alojamento

Qualquer alojamento que corra contentores serve: usar as imagens do GitHub Container Registry,
configurar as [variáveis de ambiente](#variáveis-de-ambiente) e, se se quiser que a CI dispare o
deploy, criar os segredos `DEPLOY_HOOK_BACKEND` e `DEPLOY_HOOK_FRONTEND` em *Settings → Secrets
and variables → Actions*. O Worker usa a imagem do back-end com o comando
`celery -A config worker -B -l info` (o `-B` agenda a verificação de atrasos de hora a hora).

## Segurança

- **Palavras-passe:** Argon2 (RNF-03).
- **Autenticação:** JWT (ADR-005), com token de acesso de 30 minutos e de renovação de 1 dia.
- **Roadmap partilhado:** é o único endpoint de dados sem sessão. O token é aleatório (192 bits),
  dá só leitura da Visão Executiva (sem ids, progresso nem User Stories) e pode ser revogado.
- **Permissões:** por perfil, em `contas/permissions.py`; o Cliente não vê a área da equipa.
- **Segredos:** a chave da IA, o segredo do webhook e a `DJANGO_SECRET_KEY` ficam no `.env` ou no
  alojamento, nunca no Git.
- **Webhook do GitHub:** assinatura HMAC SHA-256 comparada em tempo constante.
- **Produção:** `DEBUG` desligado, chave secreta obrigatória, cookies só por HTTPS, contentor sem
  root.
- **Tokens no browser:** os tokens ficam no `localStorage`. É simples e dispensa a proteção CSRF,
  mas um ataque de XSS conseguiria lê-los. Para o reduzir, o React escapa todo o texto que mostra
  (a aplicação não usa `dangerouslySetInnerHTML`) e os tokens duram pouco. A alternativa seria um
  cookie `HttpOnly`, que o JavaScript não lê, mas que obriga a tratar o CSRF.

## Fluxo de trabalho

- **Planeamento:** o trabalho é feito no Jira, no espaço "Engenharia de software", com chaves `EDS-xx`.
- **Branches:** a `main` é estável. Cada item tem a sua branch, `feature/EDS-xx-descricao`.
- **Commits:** levam a chave do Jira (`EDS-xx: ...`).
- **Pull requests:** todo o código entra por pull request, com a CI verde e revisão de alguém que
  não seja o autor. O modelo em `.github/pull_request_template.md` lembra a chave do Jira e a
  lista de verificação.
- **Merge:** *squash and merge*, com a chave do Jira na mensagem final, para a `main` ter um
  commit por item.
- **Versões:** [SemVer](https://semver.org/lang/pt-PT/). Cada versão tem uma tag `vX.Y.Z` na
  `main` e uma Release no GitHub com as notas.

## Documentação do projeto

Os documentos de engenharia estão na pasta [`docs/`](docs/README.md), atualizados para a versão
1.0.0. Os diagramas que mudaram durante a implementação têm uma secção "Atualização do Sprint 5"
e o código PlantUML novo; as fontes estão em [`docs/plantuml/`](docs/plantuml).

| Documento | Conteúdo |
|---|---|
| Personas e Cenários | Personas, cenários e User Stories |
| Product Backlog | Backlog priorizado por sprint |
| Wireframes | Ecrãs da aplicação |
| EDS-10 | Estilo arquitetural e ADRs 001 a 007 |
| EDS-11 | Diagramas C4 (contexto, contentores e componentes) |
| EDS-12 | Casos de uso |
| EDS-13 | Diagrama de classes e decisões de design |
| EDS-14 | Modelo entidade-relação |
| Diagramas de Sequência 1 a 4 | Triagem com IA, gerar User Stories, votar, Definition of Ready |
| Diagramas de Estados e de Atividade | Ciclo de vida do pedido e da User Story; do pedido à User Story |

ADRs: 001 estilo arquitetural, 002 stack tecnológica, 003 adaptador de IA, 004 Celery e Redis,
005 JWT e permissões por perfil, 006 API REST versionada, 007 atualização dos dashboards,
008 ferramenta de IA para programar, 009 fornecedor de LLM.

## Resolução de problemas

| Sintoma | Causa e solução |
|---|---|
| `port is already allocated` | O projeto já está a correr. Abre http://localhost:5173 ou corre `docker compose down` |
| `Cannot connect to the Docker daemon` | O Docker Desktop não está aberto: `open -a Docker` e espera um pouco |
| Não aparecem os dados novos depois de atualizar o código | Os dados só entram numa base vazia: `docker compose down -v` e `docker compose up --build` |
| `entrypoint.sh: no such file or directory` (Windows) | Fins de linha CRLF. O `.gitattributes` obriga a LF; volta a clonar o repositório |
| A IA devolve sempre o mesmo texto | Não há `ANTHROPIC_API_KEY`: está a ser usado o adaptador falso |
| O webhook responde 503 | Falta o `GITHUB_WEBHOOK_SECRET` |
| O back-end de produção não arranca: `ImproperlyConfigured` | Falta a `DJANGO_SECRET_KEY` |
| O site no Render demora a abrir | O plano gratuito adormece os serviços; o primeiro pedido acorda-os |

## Notas da versão

### 1.0.0 (dezembro de 2026)

Primeira versão completa, com os Sprints 3, 4 e 5.

- **Pedidos:** submeter com anexo e etiquetas, votar, editar com histórico de versões, histórico
  de estados, comentários e @menções.
- **Triagem e priorização:** triagem com IA (categoria, prioridade e duplicados), fusão de
  duplicados, estimativa de esforço e impacto, aprovação e rejeição, matriz Impacto × Esforço.
- **Requisitos e planeamento:** User Stories geradas com IA, critérios de aceitação, Product
  Backlog, Sprints com Definition of Ready, quadro de estados, dependências entre stories,
  equipas e workspace.
- **Roadmap:** Releases e Milestones, roadmap visual, publicação de Releases e notificações aos
  clientes; Visão Executiva agrupável por categoria e links de partilha só de leitura, sem conta
  e revogáveis.
- **Integrações:** webhook do GitHub (commits e pull requests ligados a pedidos e stories) e
  Worker para os e-mails e para a verificação de atrasos.
- **Métricas:** lead time, cycle time, Velocity, progresso do roadmap, carga das equipas, stories
  em risco e alertas de atraso aos Gestores de Projeto (verificados de hora a hora pelo Worker).
- **Contas:** perfil com mudança de nome e de palavra-passe.
- **Qualidade e entrega:** 206 testes no back-end, 95 no front-end, 6 percursos E2E, CI com cinco
  jobs, imagens de produção e deploy no Render.
- **Documentação:** documentos de engenharia na pasta `docs/`, com os diagramas atualizados.
