# Documentação do FeatureFlow

Documentos de engenharia do projeto, atualizados para a versão 1.0.0 (dezembro de 2026).
Os documentos cujos diagramas mudaram durante a implementação mantêm as páginas originais e têm
uma secção **"Atualização do Sprint 5 (versão 1.0.0)"**, seguida do diagrama novo e do código
PlantUML. Quando essa secção contradiz uma página anterior, prevalece a atualização.

## Requisitos

| Documento | Conteúdo |
|---|---|
| [Personas e Cenários](Personas_e_Cenarios.pdf) | Personas, cenários e User Stories com critérios de aceitação |
| [Product Backlog](Product_Backlog.pdf) | Backlog priorizado por sprint |
| [Wireframes](<FeatureFlow – Wireframes.pdf>) | Ecrãs da aplicação |

## Arquitetura e design

| Documento | Conteúdo | Atualizado na 1.0.0 |
|---|---|---|
| [EDS-10](EDS-10_Estilo_Arquitetural_ADRs.pdf) | Estilo arquitetural e ADRs 001 a 007 | Sim: triagem na API, Worker, exceção à autenticação, produção |
| [ADR-008](adr/ADR-008-ferramenta-ia-programacao.md) | Ferramenta de IA para programar | Não |
| [EDS-11](EDS-11_Diagramas_C4.pdf) | Diagramas C4 (contexto, contentores e componentes) | Sim |
| [EDS-12](EDS-12_Casos_de_Uso.pdf) | Casos de uso | Sim: o que ficou implementado |
| [EDS-13](EDS-13_Diagrama_de_Classes.pdf) | Diagrama de classes e decisões de design | Sim |
| [EDS-14](EDS-14_Modelo_ER.pdf) | Modelo entidade-relação | Sim |
| [Diagrama de Sequência 1](Diagrama1_Triagem_com_IA.pdf) | Submeter e triar pedido com IA | Sim: triagem na API, fusão |
| [Diagrama de Sequência 2](Diagrama2_Gerar_User_Stories.pdf) | Gerar User Stories com IA | Não |
| [Diagrama de Sequência 3](Diagrama3_Votar_Mecanismo_de_Votacao.pdf) | Votar | Não |
| [Diagrama de Sequência 4](Diagrama4_Definition_of_Ready.pdf) | Definition of Ready | Não |
| [Diagramas de Estados](Diagramas_de_Estados.pdf) | Ciclo de vida do pedido e da User Story | Sim |
| [Diagrama de Atividade](Diagrama_Atividade.pdf) | Do pedido à User Story | Sim: IA na API, fusão |
| [`plantuml/`](plantuml) | Código PlantUML dos diagramas atualizados | |

## Sprints e entrega

| Documento | Conteúdo |
|---|---|
| [Mini Sprint 3](Mini_Sprint3_Execucao.md) | Execução do Mini Sprint 3 |
| [Plano do Sprint 4](Sprint4_Plano_Completo.pdf) | Backlog do sprint, subtarefas, critérios e riscos |
| [Plano do Sprint 5](Sprint5_Plano_Completo.pdf) | Backlog do sprint, subtarefas, critérios e riscos |
| [Checklist de qualidade do Sprint 5](Sprint5_Checklist_Qualidade.md) | Verificações antes da entrega |
| [HANDOFF](HANDOFF.md) | Estado do projeto antes da sessão de fecho de 6/12/2026 |
| [AGENT](AGENT.md) | O que foi feito na sessão de fecho e o que falta |
| [Notas da versão 1.0.0](notas_v1.0.0.md) | Texto da Release no GitHub |

## Estudo

| Documento | Conteúdo |
|---|---|
| [Guia de estudo dos diagramas](Guia_Estudo_Diagramas.pdf) | Resumo para o teste |

Para editar um diagrama: abrir o `.puml` em `plantuml/` (ou colá-lo em planttext.com) e gerar o
SVG com `plantuml -tsvg ficheiro.puml`.
