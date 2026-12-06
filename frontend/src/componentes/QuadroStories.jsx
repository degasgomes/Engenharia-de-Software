import { Link } from 'react-router-dom'
import * as api from '../api.js'
import { codigoStory } from '../formatos.js'
import { SinaisStory } from './Story.jsx'

const COLUNAS = [
  ['A_FAZER', 'A Fazer'],
  ['EM_PROGRESSO', 'Em Progresso'],
  ['EM_REVISAO', 'Em Revisão'],
  ['CONCLUIDO', 'Concluído'],
]
// Diagrama de Estados 2: para onde cada coluna pode avançar e recuar.
const SEGUINTE = { A_FAZER: 'EM_PROGRESSO', EM_PROGRESSO: 'EM_REVISAO', EM_REVISAO: 'CONCLUIDO' }
const ANTERIOR = { EM_PROGRESSO: 'A_FAZER', EM_REVISAO: 'EM_PROGRESSO' }

// Um pedido só passa a Em Desenvolvimento (e o cliente só é avisado) se já estiver numa Release.
const EM_CURSO = ['EM_PROGRESSO', 'EM_REVISAO']
const semRelease = (s) => EM_CURSO.includes(s.estado) && s.pedido_estado === 'APROVADO'

export default function QuadroStories({ stories, executar, ocupado }) {
  const porPlanear = stories.filter(semRelease)
  return (
    <>
    {porPlanear.length > 0 && (
      <p className="aviso" role="note">
        {porPlanear.length === 1 ? 'Há 1 story em curso' : `Há ${porPlanear.length} stories em curso`} de pedidos que
        ainda não estão numa Release. Enquanto o pedido não for planeado, não passa a Em Desenvolvimento e o
        cliente não é avisado. <Link to="/roadmap">Planear no Roadmap →</Link>
      </p>
    )}
    <div className="quadro">
      {COLUNAS.map(([estado, nome]) => {
        const daColuna = stories.filter((s) => s.estado === estado)
        return (
          <section key={estado} className="coluna" aria-label={nome}>
            <h2>{nome} <span className="suave">({daColuna.length})</span></h2>
            {daColuna.map((s) => (
              <article key={s.id} className="cartao cartao-quadro">
                <span className="suave codigo">{codigoStory(s.id)}{s.sprint_numero ? ` · Sprint ${s.sprint_numero}` : ''}</span>
                <p>{s.descricao}</p>
                {semRelease(s) && <span className="chip chip-aviso">Pedido sem release</span>}
                <SinaisStory story={s} />
                <div className="acoes entre">
                  <button disabled={ocupado || !ANTERIOR[estado]} onClick={() => executar(() => api.mudarEstadoStory(s.id, ANTERIOR[estado]))} aria-label={`Recuar ${codigoStory(s.id)}`}>←</button>
                  <small className="suave">{s.responsavel_nome ?? 'Sem responsável'}</small>
                  <button disabled={ocupado || !SEGUINTE[estado] || (s.bloqueada && estado === 'A_FAZER')} title={s.bloqueada && estado === 'A_FAZER' ? 'Bloqueada: depende de stories por concluir' : undefined} onClick={() => executar(() => api.mudarEstadoStory(s.id, SEGUINTE[estado]))} aria-label={`Avançar ${codigoStory(s.id)}`}>→</button>
                </div>
              </article>
            ))}
          </section>
        )
      })}
    </div>
    </>
  )
}
