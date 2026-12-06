import { act, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { Route, Routes } from 'react-router-dom'
import * as api from '../api.js'
import { useSessao } from '../sessao.jsx'
import Dashboard, { INTERVALO_METRICAS } from '../pages/Dashboard.jsx'
import Perfil from '../pages/Perfil.jsx'
import Roadmap from '../pages/Roadmap.jsx'
import RoadmapPublico from '../pages/RoadmapPublico.jsx'
import { mostrar, SESSOES } from './apoio.jsx'

vi.mock('../api.js')
vi.mock('../sessao.jsx')

const METRICAS = {
  lead_time_dias: 12,
  cycle_time_dias: 3,
  progresso_roadmap: 40,
  stories_em_risco: 0,
  carga_equipas: [],
  velocity: [
    { equipa: 'Equipa Alfa', sprint: 1, story_points: 13, terminado: true },
    { equipa: 'Equipa Alfa', sprint: 2, story_points: 21, terminado: true },
    { equipa: 'Equipa Alfa', sprint: 3, story_points: 2, terminado: false },
  ],
  alertas_atraso: [
    { id: 7, descricao: 'Exportar para Excel', story_points: 3, dias: 5, media_dias: 2, release: 'v1.1' },
  ],
}

const RELEASE = {
  id: 1,
  nome: 'v1.1',
  data_prevista: '2026-12-04',
  data_publicacao: null,
  publicada: false,
  progresso: 50,
  milestones: [{ id: 1, nome: 'Beta para clientes', data: '2026-11-27' }],
  pedidos: [
    { id: 5, titulo: 'Agendar relatórios', estado: 'PLANEADO', estado_display: 'Planeado', categoria: 'Relatórios' },
    { id: 6, titulo: 'Modo escuro', estado: 'PLANEADO', estado_display: 'Planeado', categoria: 'Interface' },
    { id: 8, titulo: 'Exportar PDF', estado: 'APROVADO', estado_display: 'Aprovado', categoria: 'Relatórios' },
  ],
}

describe('Dashboard: Velocity e alertas de atraso (US 4.1 e 4.3)', () => {
  beforeEach(() => {
    useSessao.mockReturnValue(SESSOES.gestor)
    api.listarPedidos.mockResolvedValue([])
    api.obterRoadmap.mockResolvedValue([])
    api.obterMetricas.mockResolvedValue(METRICAS)
  })
  afterEach(() => vi.useRealTimers())

  it('mostra os Story Points concluídos em cada Sprint', async () => {
    mostrar(<Dashboard />)
    const grafico = await screen.findByRole('img', { name: /Velocity/ })
    expect(within(grafico).getByText('21')).toBeInTheDocument()
    expect(within(grafico).getByText('S1')).toBeInTheDocument()
    expect(screen.getByText(/média de 17 SP/)).toBeInTheDocument()
  })

  it('o Sprint em curso aparece mas não conta para a média', async () => {
    mostrar(<Dashboard />)
    const grafico = await screen.findByRole('img', { name: /Velocity/ })
    expect(within(grafico).getByText('S3 · em curso')).toBeInTheDocument()
    expect(screen.getByText(/média de 17 SP por Sprint terminado/)).toBeInTheDocument()
  })

  it('alerta as stories que passaram o Cycle Time habitual', async () => {
    mostrar(<Dashboard />)
    const alerta = await screen.findByRole('alert')
    expect(alerta).toHaveTextContent('US-007')
    expect(alerta).toHaveTextContent('5 d em progresso (média 2 d para 3 SP)')
    expect(alerta).toHaveTextContent('v1.1')
  })

  it('volta a ler as métricas sem recarregar a página', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    mostrar(<Dashboard />)
    await screen.findByRole('alert')
    expect(api.obterMetricas).toHaveBeenCalledTimes(1)
    await act(() => vi.advanceTimersByTimeAsync(INTERVALO_METRICAS))
    expect(api.obterMetricas).toHaveBeenCalledTimes(2)
  })
})

describe('Roadmap: Visão Executiva e partilha (US 1.1 e 1.4)', () => {
  beforeEach(() => {
    api.obterRoadmap.mockResolvedValue([RELEASE])
    api.listarPedidos.mockResolvedValue([])
    api.listarPartilhas.mockResolvedValue([])
  })

  it('a Visão Executiva só mostra releases, milestones e pedidos', async () => {
    useSessao.mockReturnValue(SESSOES.gestor)
    mostrar(<Roadmap />)
    await userEvent.click(await screen.findByRole('button', { name: 'Visão Executiva' }))
    expect(screen.getByText('Agendar relatórios')).toBeInTheDocument()
    expect(screen.getByText(/Beta para clientes/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Publicar release' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: '+ Nova release' })).not.toBeInTheDocument()
  })

  it('agrupa os pedidos de cada release por categoria', async () => {
    useSessao.mockReturnValue(SESSOES.cliente)
    mostrar(<Roadmap />)
    await userEvent.click(await screen.findByRole('button', { name: 'Visão Executiva' }))
    await userEvent.click(screen.getByRole('checkbox', { name: 'Agrupar por categoria' }))
    const relatorios = screen.getByRole('group', { name: 'Relatórios' })
    expect(within(relatorios).getByText('Agendar relatórios')).toBeInTheDocument()
    expect(within(relatorios).getByText('Exportar PDF')).toBeInTheDocument()
    expect(within(screen.getByRole('group', { name: 'Interface' })).getByText('Modo escuro')).toBeInTheDocument()
  })

  it('o Gestor gera um link só de leitura e revoga-o', async () => {
    useSessao.mockReturnValue(SESSOES.gestor)
    api.criarPartilha.mockResolvedValue({ id: 3, token: 'abc123', data_criacao: '2026-12-06T10:00:00Z' })
    api.revogarPartilha.mockResolvedValue(null)
    mostrar(<Roadmap />)
    await userEvent.click(await screen.findByRole('button', { name: 'Visão Executiva' }))
    api.listarPartilhas.mockResolvedValue([{ id: 3, token: 'abc123', data_criacao: '2026-12-06T10:00:00Z' }])
    await userEvent.click(screen.getByRole('button', { name: 'Gerar link de partilha' }))
    expect(api.criarPartilha).toHaveBeenCalled()
    expect(await screen.findByDisplayValue(/\/partilha\/abc123$/)).toBeInTheDocument()

    api.listarPartilhas.mockResolvedValue([])
    await userEvent.click(screen.getByRole('button', { name: 'Revogar' }))
    expect(api.revogarPartilha).toHaveBeenCalledWith(3)
  })

  it('os clientes não partilham o roadmap', async () => {
    useSessao.mockReturnValue(SESSOES.cliente)
    mostrar(<Roadmap />)
    await userEvent.click(await screen.findByRole('button', { name: 'Visão Executiva' }))
    expect(screen.queryByRole('button', { name: 'Gerar link de partilha' })).not.toBeInTheDocument()
    expect(api.listarPartilhas).not.toHaveBeenCalled()
  })
})

describe('Roadmap partilhado, sem conta (US 1.4)', () => {
  const abrir = () =>
    mostrar(
      <Routes>
        <Route path="/partilha/:token" element={<RoadmapPublico />} />
      </Routes>,
      '/partilha/abc123',
    )

  it('mostra a Visão Executiva do link', async () => {
    api.obterRoadmapPublico.mockResolvedValue({
      releases: [
        {
          nome: 'v1.1',
          data_prevista: '2026-12-04',
          publicada: false,
          milestones: [{ nome: 'Beta para clientes', data: '2026-11-27' }],
          pedidos: [{ titulo: 'Agendar relatórios', categoria: 'Relatórios', estado: 'Planeado' }],
        },
      ],
    })
    abrir()
    expect(await screen.findByText('Agendar relatórios')).toBeInTheDocument()
    expect(api.obterRoadmapPublico).toHaveBeenCalledWith('abc123')
    expect(screen.getByText(/só de leitura/i)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Publicar|Gerar/ })).not.toBeInTheDocument()
  })

  it('um link revogado não mostra nada', async () => {
    api.obterRoadmapPublico.mockRejectedValue(Object.assign(new Error('Not found.'), { status: 404 }))
    abrir()
    expect(await screen.findByText('Este link não existe ou foi revogado.')).toBeInTheDocument()
  })
})

describe('Perfil', () => {
  const atualizarUtilizador = vi.fn()

  beforeEach(() => {
    useSessao.mockReturnValue({
      ...SESSOES.cliente,
      utilizador: { ...SESSOES.cliente.utilizador, email: 'sofia@exemplo.pt' },
      atualizarUtilizador,
    })
  })

  it('muda o nome e atualiza a sessão', async () => {
    api.atualizarPerfil.mockResolvedValue({ id: 2, nome: 'Sofia Lopes', email: 'sofia@exemplo.pt', perfil: 'CLIENTE' })
    mostrar(<Perfil />)
    expect(screen.getByText('sofia@exemplo.pt')).toBeInTheDocument()
    const nome = screen.getByRole('textbox', { name: 'Nome' })
    await userEvent.clear(nome)
    await userEvent.type(nome, 'Sofia Lopes')
    await userEvent.click(screen.getByRole('button', { name: 'Guardar nome' }))
    expect(api.atualizarPerfil).toHaveBeenCalledWith({ nome: 'Sofia Lopes' })
    expect(atualizarUtilizador).toHaveBeenCalledWith(expect.objectContaining({ nome: 'Sofia Lopes' }))
    expect(await screen.findByText('Nome guardado.')).toBeInTheDocument()
  })

  it('não muda a palavra-passe se a confirmação não coincidir', async () => {
    mostrar(<Perfil />)
    await userEvent.type(screen.getByLabelText('Palavra-passe atual'), 'senha-segura-123')
    await userEvent.type(screen.getByLabelText('Nova palavra-passe'), 'outra-senha-456')
    await userEvent.type(screen.getByLabelText('Confirmar a nova'), 'outra-senha-789')
    await userEvent.click(screen.getByRole('button', { name: 'Mudar palavra-passe' }))
    expect(api.mudarPalavraPasse).not.toHaveBeenCalled()
    expect(screen.getByText('As duas palavras-passe novas não coincidem.')).toBeInTheDocument()
  })

  it('muda a palavra-passe', async () => {
    api.mudarPalavraPasse.mockResolvedValue(null)
    mostrar(<Perfil />)
    await userEvent.type(screen.getByLabelText('Palavra-passe atual'), 'senha-segura-123')
    await userEvent.type(screen.getByLabelText('Nova palavra-passe'), 'outra-senha-456')
    await userEvent.type(screen.getByLabelText('Confirmar a nova'), 'outra-senha-456')
    await userEvent.click(screen.getByRole('button', { name: 'Mudar palavra-passe' }))
    expect(api.mudarPalavraPasse).toHaveBeenCalledWith('senha-segura-123', 'outra-senha-456')
    expect(await screen.findByText('Palavra-passe alterada.')).toBeInTheDocument()
  })
})
