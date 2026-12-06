import { screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import * as api from '../api.js'
import { useSessao } from '../sessao.jsx'
import { desviosDoGrupo, espalharPorCelula, PASSO_DO_LEQUE } from '../matriz.js'
import Priorizacao from '../pages/Priorizacao.jsx'
import { mostrar, pedidoCompleto, SESSOES } from './apoio.jsx'

vi.mock('../api.js')
vi.mock('../sessao.jsx')

describe('matriz: espalhar pedidos da mesma célula', () => {
  it('um pedido sozinho fica no ponto', () => {
    expect(desviosDoGrupo(1)).toEqual([0])
  })

  it('o grupo fica em leque centrado no ponto', () => {
    expect(desviosDoGrupo(2)).toEqual([-PASSO_DO_LEQUE / 2, PASSO_DO_LEQUE / 2])
    expect(desviosDoGrupo(3)).toEqual([-PASSO_DO_LEQUE, 0, PASSO_DO_LEQUE])
  })

  it('só os pedidos da mesma célula se afastam, mantendo a ordem', () => {
    const pedidos = [
      { id: 1, impacto: 4, esforco: 2 },
      { id: 2, impacto: 3, esforco: 3 },
      { id: 3, impacto: 4, esforco: 2 },
    ]
    const resultado = espalharPorCelula(pedidos)
    expect(resultado.map((r) => r.pedido.id)).toEqual([1, 2, 3])
    expect(resultado.map((r) => r.desvio)).toEqual([-11, 0, 11])
  })

  it('células diferentes com os valores trocados não se confundem', () => {
    const resultado = espalharPorCelula([
      { id: 1, impacto: 1, esforco: 2 },
      { id: 2, impacto: 2, esforco: 1 },
    ])
    expect(resultado.map((r) => r.desvio)).toEqual([0, 0])
  })
})

describe('Priorização', () => {
  beforeEach(() => {
    useSessao.mockReturnValue(SESSOES.gestor)
  })

  it('dois pedidos com impacto 4 e esforço 2 mostram os dois códigos, afastados', async () => {
    api.listarPedidos.mockResolvedValue([
      pedidoCompleto({ id: 1, impacto: 4, esforco: 2, estado: 'APROVADO', estado_display: 'Aprovado' }),
      pedidoCompleto({ id: 2, titulo: 'Modo escuro', impacto: 4, esforco: 2, estado: 'APROVADO', estado_display: 'Aprovado' }),
    ])
    mostrar(<Priorizacao />)
    const pontoUm = (await screen.findByTitle(/Exportar relatórios — impacto 4, esforço 2/))
    const pontoDois = screen.getByTitle(/Modo escuro — impacto 4, esforço 2/)

    // Os dois códigos estão no DOM e lêem-se.
    expect(pontoUm).toHaveTextContent('F-001')
    expect(pontoDois).toHaveTextContent('F-002')
    // Estão na mesma coluna e impacto, mas com desvios verticais diferentes.
    expect(pontoUm.style.left).toBe(pontoDois.style.left)
    expect(pontoUm.style.bottom).not.toBe(pontoDois.style.bottom)
  })
})
