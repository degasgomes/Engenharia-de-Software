import { useEffect, useState } from 'react'
import * as api from '../api.js'
import { dataCurta, tempoRelativo } from '../formatos.js'
import { alteracoes } from '../versoes.js'
import { Erro } from './Erro.jsx'

// US 1.4: versões do pedido e, em baixo, o histórico de estados (Diagrama de Estados 1).
export default function HistoricoPedido({ pedidoId }) {
  const [dados, setDados] = useState(null)
  const [erro, setErro] = useState(null)

  useEffect(() => {
    Promise.all([api.listarVersoes(pedidoId), api.listarHistoricoEstados(pedidoId)])
      .then(([versoes, estados]) => setDados({ versoes, estados }))
      .catch(setErro)
  }, [pedidoId])

  if (!dados) return erro ? <Erro erro={erro} /> : <p className="info">A carregar…</p>

  const versoes = [...dados.versoes]
  return (
    <>
      <span className="rotulo">Histórico de versões</span>
      {versoes.length === 0 && <p className="info">Este pedido ainda não foi editado.</p>}
      <ol className="versoes" reversed>
        {versoes
          .map((v, i) => ({ v, mudancas: alteracoes(versoes[i - 1], v) }))
          .reverse()
          .map(({ v, mudancas }) => (
            <li key={v.id}>
              <strong>Versão {v.numero}</strong>
              <span className="suave"> · {v.autor ?? 'Desconhecido'} · {tempoRelativo(v.data)}</span>
              <p className="texto"><b>{v.titulo}</b></p>
              <p className="suave nota-curta">{mudancas.join(', ')}</p>
            </li>
          ))}
      </ol>
      <span className="rotulo">Histórico de estados</span>
      {dados.estados.length === 0 && <p className="info">Ainda não houve mudanças de estado.</p>}
      <ul className="criterios">
        {dados.estados.map((t) => (
          <li key={t.id}>
            <span>{t.de_display} → <b>{t.para_display}</b></span>
            <span className="suave">{dataCurta(t.data)}</span>
          </li>
        ))}
      </ul>
    </>
  )
}
