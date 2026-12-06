import { useState } from 'react'
import * as api from '../api.js'
import { useSessao } from '../sessao.jsx'
import { useDados } from '../useDados.js'
import { tempoRelativo } from '../formatos.js'
import { Erro } from './Erro.jsx'

const PADRAO_MENCAO = /(@[\w.-]+)/g

// Destaca as @menções no texto de um comentário.
export function TextoComMencoes({ texto }) {
  return texto.split(PADRAO_MENCAO).map((parte, i) =>
    parte.startsWith('@') ? <strong key={i} className="mencao">{parte}</strong> : parte,
  )
}

// US 2.4: discussão no pedido. Uma @menção avisa o utilizador mencionado.
export default function Comentarios({ pedidoId }) {
  const { utilizador } = useSessao()
  const { dados, erro, ocupado, executar } = useDados(async () => {
    const [comentarios, pessoas] = await Promise.all([api.listarComentarios(pedidoId), api.listarMencionaveis()])
    return { comentarios, pessoas }
  })
  const [texto, setTexto] = useState('')

  if (!dados) return erro ? <Erro erro={erro} /> : <p className="info">A carregar…</p>

  const mencionar = (handle) => setTexto((t) => `${t}${t && !t.endsWith(' ') ? ' ' : ''}@${handle} `)

  return (
    <div className="discussao">
      {dados.comentarios.length === 0 && <p className="info">Ainda não há comentários. Começa a conversa.</p>}
      <ul className="comentarios">
        {dados.comentarios.map((c) => (
          <li key={c.id}>
            <div className="cabecalho-comentario">
              <strong>{c.autor}</strong>
              <small className="suave">{tempoRelativo(c.data)}</small>
            </div>
            <p className="texto"><TextoComMencoes texto={c.texto} /></p>
          </li>
        ))}
      </ul>
      <form
        onSubmit={async (e) => {
          e.preventDefault()
          if (await executar(() => api.comentarPedido(pedidoId, texto))) setTexto('')
        }}
      >
        <label>
          Novo comentário
          <textarea
            rows={3}
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            placeholder="Escreve um comentário. Usa @nome para mencionar alguém."
            required
          />
        </label>
        <div className="etiquetas">
          <span className="suave">Mencionar:</span>
          {dados.pessoas
            .filter((p) => p.id !== utilizador.id)
            .map((p) => (
              <button type="button" key={p.id} className="chip" onClick={() => mencionar(p.handle)} aria-label={`Mencionar ${p.nome}`}>
                @{p.handle}
              </button>
            ))}
        </div>
        <Erro erro={erro} />
        <div className="acoes">
          <button type="submit" className="primario" disabled={ocupado || !texto.trim()}>Comentar</button>
        </div>
      </form>
    </div>
  )
}
