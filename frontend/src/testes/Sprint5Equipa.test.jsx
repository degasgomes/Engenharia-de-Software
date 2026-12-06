import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import * as api from '../api.js'
import { useSessao } from '../sessao.jsx'
import Dashboard from '../pages/Dashboard.jsx'
import UserStories from '../pages/UserStories.jsx'
import Workspace from '../pages/Workspace.jsx'
import { mostrar, pedidoCompleto, SESSOES, story } from './apoio.jsx'

vi.mock('../api.js')
vi.mock('../sessao.jsx')

beforeEach(() => {
  useSessao.mockReturnValue(SESSOES.gestor)
})

describe('Dashboard: métricas', () => {
  const metricas = {
    lead_time_dias: 12.5,
    cycle_time_dias: null,
    progresso_roadmap: 40,
    stories_em_risco: 2,
    carga_equipas: [
      { equipa: 'Equipa Alfa', sprint: 3, membros: [
        { id: 4, nome: 'Inês Projeto', capacidade_sp: 10, story_points: 12 },
        { id: 5, nome: 'Rui Programador', capacidade_sp: 20, story_points: 5 },
      ] },
    ],
  }

  beforeEach(() => {
    api.obterRoadmap.mockResolvedValue([])
  })

  it('Aprovados conta os pedidos que já avançaram, não só os que estão Aprovados', async () => {
    api.obterMetricas.mockResolvedValue(metricas)
    api.listarPedidos.mockResolvedValue(
      ['APROVADO', 'PLANEADO', 'EM_DESENVOLVIMENTO', 'LANCADO', 'REJEITADO', 'EM_TRIAGEM'].map((estado, i) =>
        pedidoCompleto({ id: i + 1, titulo: `Pedido ${i + 1}`, estado, estado_display: estado }),
      ),
    )
    mostrar(<Dashboard />)
    const indicador = (await screen.findByText('Aprovados / Rejeitados')).closest('section')
    expect(within(indicador).getByText('4 / 1')).toBeInTheDocument()
  })

  it('mostra lead time, cycle time, progresso, risco e a carga das equipas', async () => {
    api.obterMetricas.mockResolvedValue(metricas)
    api.listarPedidos.mockResolvedValue([pedidoCompleto()])
    mostrar(<Dashboard />)
    expect(await screen.findByText('12.5 d')).toBeInTheDocument()
    expect(screen.getByText('Cycle time').closest('section')).toHaveTextContent('—')
    expect(screen.getByText('40%')).toBeInTheDocument()
    expect(screen.getByText('Stories em risco').closest('section')).toHaveTextContent('2')
    expect(screen.getByText('Equipa Alfa')).toBeInTheDocument()
    expect(screen.getByText('12/10 SP')).toBeInTheDocument() // acima da capacidade
  })

  it('o Dashboard abre mesmo sem métricas', async () => {
    api.obterMetricas.mockRejectedValue(new Error('falhou'))
    api.listarPedidos.mockResolvedValue([pedidoCompleto()])
    mostrar(<Dashboard />)
    expect(await screen.findByText('Pedidos por estado')).toBeInTheDocument()
    expect(screen.queryByText('Lead time')).not.toBeInTheDocument()
  })
})

describe('User Stories: dependências', () => {
  const stories = [
    story({ id: 1, descricao: 'Base' }),
    story({ id: 2, descricao: 'Depende da base', depende_de: [1], bloqueada: true, bloqueada_por: [1], em_risco: true }),
  ]

  beforeEach(() => {
    api.listarUserStories.mockResolvedValue(stories)
    api.listarPedidos.mockResolvedValue([])
    api.editarUserStory.mockResolvedValue({})
  })

  it('mostra as stories bloqueadas e em risco', async () => {
    mostrar(<UserStories />)
    expect(await screen.findByText(/Bloqueada/)).toBeInTheDocument()
    expect(screen.getByText(/Em risco/)).toBeInTheDocument()
  })

  it('marca uma dependência no editor', async () => {
    mostrar(<UserStories />)
    const botoes = await screen.findAllByRole('button', { name: 'Editar' })
    await userEvent.click(botoes[0]) // a story 1
    await userEvent.click(screen.getByRole('checkbox', { name: 'US-002' }))
    expect(api.editarUserStory).toHaveBeenCalledWith(1, { depende_de: [2] })
  })

  it('desmarca uma dependência existente', async () => {
    mostrar(<UserStories />)
    const botoes = await screen.findAllByRole('button', { name: 'Editar' })
    await userEvent.click(botoes[1]) // a story 2
    const caixa = screen.getByRole('checkbox', { name: 'US-001' })
    expect(caixa).toBeChecked()
    await userEvent.click(caixa)
    expect(api.editarUserStory).toHaveBeenCalledWith(2, { depende_de: [] })
  })

  it('no quadro, uma story bloqueada não pode avançar', async () => {
    mostrar(<UserStories />)
    await userEvent.click(await screen.findByRole('tab', { name: 'Quadro de estados' }))
    expect(screen.getByRole('button', { name: 'Avançar US-002' })).toBeDisabled()
    expect(screen.getByRole('button', { name: 'Avançar US-001' })).toBeEnabled()
  })
})

describe('Workspace da equipa', () => {
  const dados = {
    equipa: { id: 1, nome: 'Equipa Alfa', membros: [{ id: 4, nome: 'Inês Projeto', perfil: 'GESTOR_PROJETO' }, { id: 5, nome: 'Rui Programador', perfil: 'PROGRAMADOR' }] },
    sprint_atual: {
      id: 3, numero: 3, objetivo: 'Entregar as exportações', data_inicio: '2026-11-30', data_fim: '2026-12-11',
      total_story_points: 8, capacidade: 40,
      carga: [{ id: 5, nome: 'Rui Programador', capacidade_sp: 20, story_points: 5 }],
      user_stories: [
        story({ id: 1, estado: 'EM_PROGRESSO', estado_display: 'Em Progresso', story_points: 5, responsavel_nome: 'Rui Programador' }),
        story({ id: 2, estado: 'A_FAZER', story_points: 3, bloqueada: true }),
      ],
    },
    sprints: [{ id: 3, numero: 3, objetivo: 'Entregar as exportações' }],
    em_risco: [story({ id: 2, bloqueada: true, em_risco: true })],
    comentarios_recentes: [
      { id: 1, autor: 'Rui Programador', texto: 'Já comecei.', data: '2026-12-02T10:00:00Z', pedido: 5, pedido_titulo: 'Agendar relatórios' },
    ],
  }
  const abrir = () =>
    mostrar(<Routes><Route path="/equipas/:id" element={<Workspace />} /></Routes>, '/equipas/1')

  it('junta Sprint, quadro, carga, risco e conversa', async () => {
    api.obterWorkspace.mockResolvedValue(dados)
    abrir()
    expect(await screen.findByText('Entregar as exportações')).toBeInTheDocument()
    expect(api.obterWorkspace).toHaveBeenCalledWith('1')
    expect(screen.getByText(/8\/40 SP da capacidade/)).toBeInTheDocument()
    const emProgresso = screen.getByRole('region', { name: 'Em Progresso' })
    expect(within(emProgresso).getByText('US-001')).toBeInTheDocument()
    expect(screen.getByText('5/20 SP')).toBeInTheDocument()
    expect(screen.getByText('Já comecei.')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Agendar relatórios' })).toHaveAttribute('href', '/pedidos/5')
    expect(screen.getAllByText(/Bloqueada/).length).toBeGreaterThan(0)
  })

  it('sem Sprint, sugere criar um', async () => {
    api.obterWorkspace.mockResolvedValue({ ...dados, sprint_atual: null, sprints: [], em_risco: [], comentarios_recentes: [] })
    abrir()
    expect(await screen.findByText(/ainda não tem Sprints/)).toBeInTheDocument()
    expect(screen.getByText('Nada em risco neste momento.')).toBeInTheDocument()
  })
})
