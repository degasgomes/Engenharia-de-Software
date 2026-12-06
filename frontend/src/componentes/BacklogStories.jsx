import { useState } from 'react'
import { Link } from 'react-router-dom'
import * as api from '../api.js'
import { codigoPedido, codigoStory } from '../formatos.js'
import EditorStory from './EditorStory.jsx'
import { EstadoStory, Pronta, SinaisStory } from './Story.jsx'

// O Product Backlog: as stories pela ordem que o Gestor de Produto definiu.
export default function BacklogStories({ stories, executar, ocupado, podePlanear }) {
  const [aberta, setAberta] = useState(null)
  if (stories.length === 0) return <p className="info">O Product Backlog está vazio. Gere uma User Story a partir de um pedido aprovado.</p>
  return (
    <ul className="lista">
      {stories.map((s, i) => (
        <li key={s.id} className="cartao story">
          <div className="linha-story">
            {podePlanear && (
              <div className="ordem">
                <button disabled={ocupado || i === 0} onClick={() => executar(() => api.moverNoBacklog(s.id, 'cima'))} aria-label="Subir no backlog">▲</button>
                <button disabled={ocupado || i === stories.length - 1} onClick={() => executar(() => api.moverNoBacklog(s.id, 'baixo'))} aria-label="Descer no backlog">▼</button>
              </div>
            )}
            <div className="resumo">
              <span className="suave codigo">
                {codigoStory(s.id)}
                {s.pedido && <> · <Link to={`/pedidos/${s.pedido}`}>{codigoPedido(s.pedido)} {s.pedido_titulo}</Link></>}
                {s.gerada_por_ia && <> · <span className="chip chip-ia">Esboço da IA</span></>}
              </span>
              <p className="descricao-story">{s.descricao}</p>
              <div className="etiquetas">
                <Pronta story={s} />
                <SinaisStory story={s} />
                <span className="chip">{s.story_points ?? '?'} SP</span>
                <span className="chip">{s.sprint_numero ? `Sprint ${s.sprint_numero}` : 'Product Backlog'}</span>
                {s.responsavel_nome && <span className="chip">{s.responsavel_nome}</span>}
              </div>
            </div>
            <EstadoStory story={s} />
            {podePlanear && (
              <button className="secundario" onClick={() => setAberta(aberta === s.id ? null : s.id)} aria-expanded={aberta === s.id}>
                {aberta === s.id ? 'Fechar' : 'Editar'}
              </button>
            )}
          </div>
          {aberta === s.id && <EditorStory key={s.id} story={s} stories={stories} executar={executar} ocupado={ocupado} />}
        </li>
      ))}
    </ul>
  )
}
