# AGENT.md: FeatureFlow, sessão de fecho de 6/12/2026

Registo da sessão com o Claude Code que fechou o Sprint 5 e preparou a versão 1.0.0. Serve para
qualquer pessoa (ou agente) continuar o trabalho a partir daqui. Complementa o
[`HANDOFF.md`](HANDOFF.md), que descreve o estado antes desta sessão.

## Estado atual

| O quê | Estado |
|---|---|
| PRs #3, #4 e #5 | Na `main` desde 6/12/2026 (commits de merge, para manter os autores dos commits) |
| Tag `v1.0.0` e Release no GitHub | Criadas: https://github.com/degasgomes/Engenharia-de-Software/releases/tag/v1.0.0 |
| Deploy no Render | Configurado no `render.yaml`; falta criar o Blueprint no Render |

## O que se fez

### 1. Revisão do Sprint 5

Problemas encontrados: imagens de produção com servidores de desenvolvimento, `DEBUG` ligado por
defeito, dados de exemplo com palavras-passe públicas carregados em qualquer base vazia, PR fora
do prazo e sem revisão, commits sem chave do Jira, regra de edição duplicada, consultas N+1 nas
métricas e fusão de duplicados incompleta.

### 2. Correções e deploy (PR #4)

- Dockerfiles com alvos `desenvolvimento` e `producao` (gunicorn, nginx, sem root, sem `DEBUG`).
- `DJANGO_SECRET_KEY` obrigatória em produção; cookies seguros; `DATABASE_URL`; anexos servidos
  sem `DEBUG`.
- Dados de exemplo só com `CARREGAR_DADOS_EXEMPLO=1`; job `imagens` na CI; `render.yaml`.
- Fusão passa etiquetas e comentários; métricas sem N+1.
- README completo e equipa com números de aluno.

### 3. Requisitos que faltavam (PR #5)

| Requisito | O que ficou feito |
|---|---|
| US 4.1, Velocity | Story Points concluídos nos últimos cinco Sprints de cada equipa; a média conta só os Sprints terminados; o Dashboard volta a ler as métricas de 30 em 30 s |
| US 1.1, Visão Executiva | Botão no Roadmap: só Releases, Milestones e pedidos, agrupáveis por categoria |
| US 1.4, partilha sem conta | Links só de leitura (`/partilha/<token>`), criados e revogados pelos Gestores; endpoint público `/api/v1/publico/roadmap/<token>` |
| Gerir perfil | Ecrã *O meu perfil*: mudar o nome e a palavra-passe (com a atual) |
| US 4.3, alerta de atraso | Story Em Progresso há mais tempo do que o Cycle Time médio das concluídas com os mesmos SP, num pedido de uma Release: notificação e e-mail aos Gestores de Projeto, uma vez por story. Corre de hora a hora no Worker (`-B`) e ao abrir o Dashboard |

Os dados de exemplo ganharam um Sprint 2 (a decorrer) e stories concluídas no Sprint 1, para a
Velocity e o alerta aparecerem na demonstração.

Tudo foi feito com TDD (testes escritos e vistos a falhar antes do código). Verificação: 206
testes no back-end (97% de cobertura), 95 no front-end, 6 percursos E2E contra a aplicação a
correr, ruff, ESLint e build.

Não ficou feito: o Burndown do Sprint (também referido na US 4.1).

### 4. Documentação

A pasta `docs/` passou a estar no repositório, a pedido do Rodrigo (antes estava no
`.gitignore`). Oito documentos foram atualizados: EDS-10, EDS-11, EDS-12, EDS-13, EDS-14,
Diagrama de Sequência 1, Diagramas de Estados e Diagrama de Atividade. Cada um mantém as páginas
originais e ganha uma secção "Atualização do Sprint 5", o diagrama novo e o código PlantUML. As
versões anteriores dos PDFs ficam só em local (`docs/versao_anterior/`, ignorada pelo Git).

Diferenças entre os documentos e o código que foram corrigidas (boas para estudar para o teste
de 16/12):

- A triagem com IA corre na API, na submissão (até 2 tentativas com tempo limite); o Worker
  envia os e-mails e verifica os atrasos.
- Uma story bloqueada não arranca; a Definition of Ready é verificada ao entrar no Sprint.
- Em Revisão e Concluído são movimentos no quadro; o webhook do GitHub não muda o estado.
- A fusão de um duplicado passa-o a Rejeitado em vez de o remover.
- Os comentários pertencem só ao pedido; há a associação "menciona".
- Classes e tabelas novas: `VersaoPedido`, `TransicaoEstado`, `LigacaoGithub`,
  `comentario_mencao`, `LinkPartilha`; `pedido.duplicado_de_id`;
  `user_story.alerta_atraso_enviado`; a tabela de dependências é `user_story_dependencia`.
- A app chama-se `metricas`, não `analitica`.
- O C4 tem um ator novo, a Direção, que vê o roadmap pelo link de partilha.

## O que falta (por ordem)

1. **Merge, tag e Release:** feitos a 6/12/2026. Os PRs entraram sem revisão de outro colega;
   quem quiser rever pode fazê-lo nos PRs #3, #4 e #5, já fechados.

2. **Pasta `docs/` local:** quem tinha uma `docs/` fora do Git tem de lhe mudar o nome antes de
   passar para a `main` (`mv docs docs_local`); o Git recusa a troca enquanto ela existir.

3. **Render:** render.com → entrar com o GitHub → *New → Blueprint* → repositório → confirmar.
   O site fica em `https://featureflow-eds.onrender.com` se o nome estiver livre; se o Render der
   outro nome à API, corrigir `BACKEND_URL` no serviço do site. O `render.yaml` foi simulado em
   Docker, mas não foi testado no Render.

4. **Dados de exemplo:** decidir se os dados maiores que o Rodrigo tem por gravar na
   `feature/sprint-4` se juntam aos de agora (numa branch nova, depois do merge).

5. **Jira, atas, apresentação e manual:** ver `HANDOFF.md`, secção 6.

## Notas técnicas

- Para correr tudo: `docker compose up --build`; os testes E2E precisam da aplicação a correr
  (`cd frontend && npm run e2e`).
- Depois de mudar os dados de exemplo numa base que já existe:
  `docker compose exec backend sh -c 'python manage.py flush --noinput && python manage.py loaddata dados_exemplo'`.
- PlantUML 1.2026: `!option handwritten true` em vez de `skinparam handwritten true`.
- Para regenerar um diagrama: `plantuml -tsvg x.puml && rsvg-convert -f pdf -o x.pdf x.svg`
  (o `-tpdf` do PlantUML sai vazio).
- O Git deste Mac é antigo: não tem `git worktree remove` nem `git branch --show-current`.

## Regras da equipa (lembrete)

- Segredos no `.env` ou nos GitHub Secrets, nunca no Git.
- Commits e pushes só quando alguém da equipa pede.
- Todo o código entra por PR, com CI verde e revisão de alguém que não seja o autor.
- Commits com a chave do Jira (`EDS-xx: ...`); squash and merge.
- Os documentos de engenharia vivem em `docs/` (mudou a 6/12/2026: antes ficavam fora do Git).
