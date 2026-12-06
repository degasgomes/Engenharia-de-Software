import { useState } from 'react'
import { Link } from 'react-router-dom'
import * as api from '../api.js'
import { codigoPedido, NIVEL } from '../formatos.js'
import { Erro } from './Erro.jsx'

// Triagem com IA, só para o Gestor de Produto: duplicados, categoria e sugestão de prioridade.
// A IA só sugere; quem decide é o Gestor.
export default function TriagemIA({ pedido, aoAtualizar }) {
  const sugestao = pedido.sugestoes_ia
  const [aConfirmar, setAConfirmar] = useState(null)
  const [erro, setErro] = useState(null)
  const [ocupado, setOcupado] = useState(false)

  async function executar(acao) {
    setErro(null)
    setOcupado(true)
    try {
      aoAtualizar(await acao())
      setAConfirmar(null)
    } catch (err) {
      setErro(err)
    } finally {
      setOcupado(false)
    }
  }

  if (!sugestao) {
    return (
      <section className="cartao">
        <h2>Triagem com IA</h2>
        <p className="info">A IA não devolveu sugestões para este pedido. Avalia-o manualmente.</p>
      </section>
    )
  }

  const jaAplicada = pedido.impacto === sugestao.impacto && pedido.esforco === sugestao.esforco
  return (
    <section className="cartao triagem">
      <h2>Triagem com IA</h2>
      <span className="rotulo">Prioridade sugerida</span>
      <p className="texto">
        Impacto <b>{NIVEL[sugestao.impacto]}</b> ({sugestao.impacto}/5) · Esforço <b>{NIVEL[sugestao.esforco]}</b> ({sugestao.esforco}/5)
      </p>
      {sugestao.justificacao && <p className="suave nota-curta">{sugestao.justificacao}</p>}
      <div className="acoes">
        {jaAplicada
          ? <span className="sucesso">Sugestão aplicada</span>
          : (
            <button
              className="secundario"
              disabled={ocupado}
              onClick={() => executar(() => api.avaliarPedido(pedido.id, sugestao.esforco, sugestao.impacto))}
            >
              Aplicar sugestão
            </button>
          )}
      </div>
      {sugestao.categoria && <p className="suave nota-curta">Categoria sugerida: {sugestao.categoria}</p>}

      <span className="rotulo">Possíveis duplicados</span>
      {sugestao.duplicados.length === 0 && <p className="info">Nenhum pedido parecido.</p>}
      <ul className="criterios">
        {sugestao.duplicados.map((d) => (
          <li key={d.id}>
            <span><Link to={`/pedidos/${d.id}`}>{codigoPedido(d.id)}</Link> {d.titulo}</span>
            {aConfirmar === d.id ? (
              <span className="acoes">
                <button className="ligacao" onClick={() => setAConfirmar(null)}>Cancelar</button>
                <button className="perigo" disabled={ocupado} onClick={() => executar(() => api.fundirPedido(pedido.id, d.id))}>
                  Confirmar fusão
                </button>
              </span>
            ) : (
              <button className="secundario" disabled={ocupado} onClick={() => setAConfirmar(d.id)} aria-label={`Fundir com ${codigoPedido(d.id)}`}>
                É duplicado
              </button>
            )}
          </li>
        ))}
      </ul>
      {aConfirmar && (
        <p className="aviso" role="note">
          O pedido fica <b>Rejeitado</b> como duplicado de {codigoPedido(aConfirmar)} e os seus votos passam para esse pedido.
        </p>
      )}
      <Erro erro={erro} />
    </section>
  )
}
