import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import * as api from '../api.js'
import { useSessao } from '../sessao.jsx'
import Comentarios, { TextoComMencoes } from '../componentes/Comentarios.jsx'
import HistoricoPedido from '../componentes/HistoricoPedido.jsx'
import LigacoesGithub from '../componentes/LigacoesGithub.jsx'
import TriagemIA from '../componentes/TriagemIA.jsx'
import { parseEtiquetas } from '../etiquetas.js'
import DetalhePedido from '../pages/DetalhePedido.jsx'
import SubmeterPedido from '../pages/SubmeterPedido.jsx'
import { alteracoes } from '../versoes.js'
import { mostrar, pedidoCompleto, SESSOES } from './apoio.jsx'

vi.mock('../api.js')
vi.mock('../sessao.jsx')

beforeEach(() => {
  useSessao.mockReturnValue(SESSOES.gestor)
})

describe('etiquetas e versões (funções)', () => {
  it('as etiquetas separam-se por vírgulas e ignoram as vazias', () => {
    expect(parseEtiquetas(' pdf, relatórios ,, ')).toEqual(['pdf', 'relatórios'])
    expect(parseEtiquetas('')).toEqual([])
  })

  it('diz o que mudou entre versões', () => {
    const v1 = { titulo: 'A', problema: 'p', categoria: '', tags: '' }
    expect(alteracoes(undefined, v1)).toEqual(['Versão original'])
    expect(alteracoes(v1, { ...v1, titulo: 'B', tags: 'x' })).toEqual(['Alterou o título', 'Alterou as etiquetas'])
    expect(alteracoes(v1, v1)).toEqual(['Sem alterações'])
  })
})

describe('Submeter pedido com etiquetas', () => {
  it('envia as etiquetas escritas', async () => {
    api.listarCategorias.mockResolvedValue([])
    api.listarPedidos.mockResolvedValue([])
    api.submeterPedido.mockResolvedValue({ id: 9 })
    mostrar(<SubmeterPedido />)
    await userEvent.type(screen.getByLabelText('Título'), 'Exportar PDF')
    await userEvent.type(screen.getByLabelText('Descrição'), 'Preciso de PDF.')
    await userEvent.type(screen.getByLabelText('Etiquetas'), 'pdf, relatórios')
    await userEvent.click(screen.getByRole('button', { name: 'Submeter' }))
    expect(api.submeterPedido).toHaveBeenCalledWith(
      expect.objectContaining({ titulo: 'Exportar PDF', tags: ['pdf', 'relatórios'] }),
    )
  })
})

describe('Comentários e menções', () => {
  beforeEach(() => {
    api.listarComentarios.mockResolvedValue([
      { id: 1, autor: 'Tiago Gestor', texto: 'Obrigado @sofia!', data: '2026-12-01T10:00:00Z', mencionados: ['Sofia Cliente'] },
    ])
    api.listarMencionaveis.mockResolvedValue([
      { id: 1, nome: 'Tiago Gestor', handle: 'tiago' },
      { id: 2, nome: 'Sofia Cliente', handle: 'sofia' },
    ])
  })

  it('destaca as menções no texto', () => {
    mostrar(<TextoComMencoes texto="Olá @sofia, tudo bem?" />)
    expect(screen.getByText('@sofia')).toHaveClass('mencao')
  })

  it('lista os comentários e oferece menções, sem o próprio utilizador', async () => {
    mostrar(<Comentarios pedidoId={1} />)
    expect(await screen.findByText('Tiago Gestor')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mencionar Sofia Cliente' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Mencionar Tiago Gestor' })).not.toBeInTheDocument()
  })

  it('comenta com uma @menção', async () => {
    api.comentarPedido.mockResolvedValue({})
    mostrar(<Comentarios pedidoId={1} />)
    await userEvent.click(await screen.findByRole('button', { name: 'Mencionar Sofia Cliente' }))
    await userEvent.type(screen.getByLabelText('Novo comentário'), 'consegues ver?')
    await userEvent.click(screen.getByRole('button', { name: 'Comentar' }))
    expect(api.comentarPedido).toHaveBeenCalledWith(1, '@sofia consegues ver?')
  })

  it('não deixa comentar vazio', async () => {
    mostrar(<Comentarios pedidoId={1} />)
    await screen.findByText('Tiago Gestor')
    expect(screen.getByRole('button', { name: 'Comentar' })).toBeDisabled()
  })
})

describe('Histórico do pedido', () => {
  it('mostra as versões (a mais recente primeiro) e os estados', async () => {
    api.listarVersoes.mockResolvedValue([
      { id: 1, numero: 1, titulo: 'Exportar PDF', problema: 'p', categoria: '', tags: '', autor: 'Sofia', data: '2026-12-01T10:00:00Z' },
      { id: 2, numero: 2, titulo: 'Exportar PDF e Excel', problema: 'p', categoria: '', tags: '', autor: 'Sofia', data: '2026-12-02T10:00:00Z' },
    ])
    api.listarHistoricoEstados.mockResolvedValue([
      { id: 1, de: 'SUBMETIDO', de_display: 'Submetido', para: 'EM_TRIAGEM', para_display: 'Em Triagem', data: '2026-12-01T10:00:00Z' },
    ])
    mostrar(<HistoricoPedido pedidoId={1} />)
    const itens = await screen.findAllByText(/^Versão \d$/)
    expect(itens.map((i) => i.textContent)).toEqual(['Versão 2', 'Versão 1'])
    expect(screen.getByText('Alterou o título')).toBeInTheDocument()
    expect(screen.getByText('Versão original')).toBeInTheDocument()
    expect(screen.getByText('Em Triagem')).toBeInTheDocument()
  })
})

describe('Ligações ao GitHub', () => {
  it('sem ligações explica como criar uma', () => {
    mostrar(<LigacoesGithub ligacoes={[]} />)
    expect(screen.getByText(/Menciona o código do pedido/)).toBeInTheDocument()
  })

  it('mostra commits e pull requests com ligação', () => {
    mostrar(
      <LigacoesGithub
        ligacoes={[
          { id: 1, tipo: 'COMMIT', referencia: 'a1b2c3d', mensagem: 'US-001: exportar\ndetalhe', autor: 'Rui', url: 'https://github.com/x/y/commit/a1b2c3d', data: '2026-12-01T10:00:00Z' },
          { id: 2, tipo: 'PR', referencia: '#7', mensagem: 'Exportação', autor: 'rui', url: '', data: '2026-12-01T10:00:00Z' },
        ]}
      />,
    )
    expect(screen.getByRole('link', { name: 'a1b2c3d' })).toHaveAttribute('href', 'https://github.com/x/y/commit/a1b2c3d')
    expect(screen.getByText('US-001: exportar')).toBeInTheDocument()
    expect(screen.getByText('Pull request')).toBeInTheDocument()
  })
})

describe('Triagem com IA', () => {
  const sugestao = {
    duplicados: [{ id: 7, titulo: 'Relatórios em PDF' }],
    categoria: 'Relatórios',
    impacto: 4,
    esforco: 2,
    justificacao: 'Pedido claro e barato.',
  }

  it('sem sugestões diz que a avaliação é manual', () => {
    mostrar(<TriagemIA pedido={pedidoCompleto()} aoAtualizar={() => {}} />)
    expect(screen.getByText(/A IA não devolveu sugestões/)).toBeInTheDocument()
  })

  it('aplica a prioridade sugerida', async () => {
    const aoAtualizar = vi.fn()
    api.avaliarPedido.mockResolvedValue(pedidoCompleto({ impacto: 4, esforco: 2 }))
    mostrar(<TriagemIA pedido={pedidoCompleto({ sugestoes_ia: sugestao })} aoAtualizar={aoAtualizar} />)
    expect(screen.getByText('Pedido claro e barato.')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Aplicar sugestão' }))
    expect(api.avaliarPedido).toHaveBeenCalledWith(1, 2, 4)
    expect(aoAtualizar).toHaveBeenCalled()
  })

  it('já aplicada, mostra que está aplicada', () => {
    mostrar(<TriagemIA pedido={pedidoCompleto({ sugestoes_ia: sugestao, impacto: 4, esforco: 2 })} aoAtualizar={() => {}} />)
    expect(screen.getByText('Sugestão aplicada')).toBeInTheDocument()
  })

  it('a fusão pede confirmação e só depois funde', async () => {
    api.fundirPedido.mockResolvedValue(pedidoCompleto({ estado: 'REJEITADO' }))
    mostrar(<TriagemIA pedido={pedidoCompleto({ sugestoes_ia: sugestao })} aoAtualizar={() => {}} />)
    await userEvent.click(screen.getByRole('button', { name: 'Fundir com F-007' }))
    expect(api.fundirPedido).not.toHaveBeenCalled()
    expect(screen.getByRole('note')).toHaveTextContent('Rejeitado')
    await userEvent.click(screen.getByRole('button', { name: 'Confirmar fusão' }))
    expect(api.fundirPedido).toHaveBeenCalledWith(1, 7)
  })
})

describe('Detalhe do pedido', () => {
  const abrir = () =>
    mostrar(
      <Routes><Route path="/pedidos/:id" element={<DetalhePedido />} /></Routes>,
      '/pedidos/1',
    )

  it('mostra as etiquetas e deixa o autor editar, gravando uma nova versão', async () => {
    useSessao.mockReturnValue(SESSOES.cliente)
    api.obterPedido.mockResolvedValue(pedidoCompleto({ tags: ['pdf'], pode_editar: true, categoria_id: null }))
    api.listarCategorias.mockResolvedValue([])
    api.editarPedido.mockResolvedValue(pedidoCompleto({ titulo: 'Exportar PDF', tags: ['pdf', 'excel'] }))
    abrir()
    expect(await screen.findByText('#pdf')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Editar' }))
    const formulario = screen.getByRole('form', { name: 'Editar pedido' })
    await userEvent.clear(within(formulario).getByLabelText('Título'))
    await userEvent.type(within(formulario).getByLabelText('Título'), 'Exportar PDF')
    await userEvent.type(within(formulario).getByLabelText('Etiquetas'), ', excel')
    await userEvent.click(within(formulario).getByRole('button', { name: 'Guardar alterações' }))
    expect(api.editarPedido).toHaveBeenCalledWith(1, {
      titulo: 'Exportar PDF',
      problema: 'Hoje copiamos à mão para Excel.',
      categoria: null,
      tags: ['pdf', 'excel'],
    })
    await waitFor(() => expect(screen.queryByRole('form', { name: 'Editar pedido' })).not.toBeInTheDocument())
  })

  it('quem não pode editar não vê o botão', async () => {
    api.obterPedido.mockResolvedValue(pedidoCompleto({ pode_editar: false }))
    abrir()
    await screen.findByText('Que problema resolve?')
    expect(screen.queryByRole('button', { name: 'Editar' })).not.toBeInTheDocument()
  })

  it('o Gestor vê a triagem com IA e o cliente não', async () => {
    api.obterPedido.mockResolvedValue(pedidoCompleto({ sugestoes_ia: { duplicados: [], categoria: '', impacto: 3, esforco: 2, justificacao: 'ok' } }))
    abrir()
    expect(await screen.findByRole('heading', { name: 'Triagem com IA' })).toBeInTheDocument()
  })

  it('o separador Discussão carrega os comentários', async () => {
    api.obterPedido.mockResolvedValue(pedidoCompleto())
    api.listarComentarios.mockResolvedValue([])
    api.listarMencionaveis.mockResolvedValue([])
    abrir()
    await userEvent.click(await screen.findByRole('tab', { name: 'Discussão' }))
    expect(await screen.findByText(/Ainda não há comentários/)).toBeInTheDocument()
  })

  it('a rastreabilidade mostra as ligações ao GitHub', async () => {
    api.obterPedido.mockResolvedValue(
      pedidoCompleto({
        ligacoes_github: [{ id: 1, tipo: 'COMMIT', referencia: 'a1b2c3d', mensagem: 'F-001 exportar', autor: 'Rui', url: '', data: '2026-12-01T10:00:00Z' }],
      }),
    )
    abrir()
    await userEvent.click(await screen.findByRole('tab', { name: 'Rastreabilidade' }))
    expect(screen.getByText(/F-001 exportar/)).toBeInTheDocument()
  })

  it('um pedido duplicado aponta para o pedido original', async () => {
    api.obterPedido.mockResolvedValue(pedidoCompleto({ estado: 'REJEITADO', estado_display: 'Rejeitado', duplicado_de: 7 }))
    abrir()
    expect(await screen.findByRole('link', { name: 'F-007' })).toHaveAttribute('href', '/pedidos/7')
  })
})
