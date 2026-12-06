import { render } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'

// Os ecrãs usam ligações e o cabeçalho com pesquisa, por isso precisam de um router.
export const mostrar = (ecra, caminho = '/') => render(<MemoryRouter initialEntries={[caminho]}>{ecra}</MemoryRouter>)

export const SESSOES = {
  cliente: { utilizador: { id: 2, nome: 'Sofia Cliente', perfil: 'CLIENTE' }, eGestor: false, podePlanear: false, eInterno: false },
  gestor: { utilizador: { id: 1, nome: 'Tiago Gestor', perfil: 'GESTOR_PRODUTO' }, eGestor: true, podePlanear: true, eInterno: true },
  programador: { utilizador: { id: 5, nome: 'Rui Programador', perfil: 'PROGRAMADOR' }, eGestor: false, podePlanear: false, eInterno: true },
}

export const story = (extra = {}) => ({
  id: 1,
  descricao: 'Como gestora, eu preciso de agendar relatórios.',
  story_points: 5,
  ordem_backlog: 1,
  estado: 'A_FAZER',
  estado_display: 'A Fazer',
  gerada_por_ia: false,
  pedido: 5,
  pedido_titulo: 'Agendar o envio de relatórios',
  pedido_estado: 'PLANEADO',
  sprint: null,
  sprint_numero: null,
  responsavel: null,
  responsavel_nome: null,
  criterios: [{ id: 1, dado: 'um relatório', quando: 'agendo', entao: 'é enviado' }],
  pronta: true,
  depende_de: [],
  bloqueada: false,
  bloqueada_por: [],
  em_risco: false,
  ligacoes_github: [],
  ...extra,
})

export const pedidoCompleto = (extra = {}) => ({
  id: 1,
  titulo: 'Exportar relatórios',
  problema: 'Hoje copiamos à mão para Excel.',
  estado: 'EM_TRIAGEM',
  estado_display: 'Em Triagem',
  esforco: null,
  impacto: null,
  total_votos: 2,
  votado: false,
  aceita_votos: true,
  data_submissao: '2026-12-01T10:00:00Z',
  justificacao_rejeicao: '',
  autor: 'Sofia Cliente',
  autor_id: 2,
  categoria: null,
  categoria_id: null,
  anexos: [],
  release: null,
  release_nome: null,
  data_lancamento: null,
  user_stories: [],
  tags: [],
  duplicado_de: null,
  sugestoes_ia: null,
  ligacoes_github: [],
  pode_editar: false,
  ...extra,
})
