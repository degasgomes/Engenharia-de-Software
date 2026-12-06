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

**Pull requests:** #1 (Mini Sprint 3), #2 (Sprint 4), #3 (Sprint 5), #4 (correções de produção e deploy no Render), #5 (requisitos finais e documentação).

**Como correr:** `docker compose up --build` e abrir http://localhost:5173 (contas de demonstração no README).
