import { Link, useParams } from 'react-router-dom'
import * as api from '../api.js'
import { useDados } from '../useDados.js'
import { Avatar, Erro, Pagina, SinaisStory } from '../componentes/index.js'
import { codigoStory, dataCurta, tempoRelativo } from '../formatos.js'

const COLUNAS = [
  ['A_FAZER', 'A Fazer'],
  ['EM_PROGRESSO', 'Em Progresso'],
  ['EM_REVISAO', 'Em Revisão'],
  ['CONCLUIDO', 'Concluído'],
]

// Team workspace: tudo o que a equipa precisa de ver num só ecrã.
export default function Workspace() {
  const { id } = useParams()
  const { dados, erro } = useDados(() => api.obterWorkspace(id))

  if (!dados) return <Pagina titulo="Workspace da equipa">{erro ? <Erro erro={erro} /> : <p className="info">A carregar…</p>}</Pagina>

  const { equipa, sprint_atual: sprint } = dados
  const stories = sprint?.user_stories ?? []
  const pontos = (lista) => lista.reduce((soma, s) => soma + (s.story_points ?? 0), 0)

  return (
    <Pagina titulo={`Workspace · ${equipa.nome}`}>
      <p><Link to="/equipas" className="ligacao-suave">← Equipas</Link></p>

      <div className="grelha-2-1">
        <section className="cartao">
          {sprint ? (
            <>
              <h2>Sprint {sprint.numero}</h2>
              <p className="texto">{sprint.objetivo}</p>
              <p className="suave nota-curta">
                {dataCurta(sprint.data_inicio)} → {dataCurta(sprint.data_fim)} · {stories.length} stories ·{' '}
                {sprint.total_story_points}/{sprint.capacidade} SP da capacidade
              </p>
              <div className="quadro mini">
                {COLUNAS.map(([estado, nome]) => {
                  const daColuna = stories.filter((s) => s.estado === estado)
                  return (
                    <section key={estado} className="coluna" aria-label={nome}>
                      <h3>{nome} <span className="suave">({daColuna.length} · {pontos(daColuna)} SP)</span></h3>
                      {daColuna.map((s) => (
                        <article key={s.id} className="cartao cartao-quadro">
                          <span className="suave codigo">{codigoStory(s.id)}</span>
                          <p>{s.descricao}</p>
                          <SinaisStory story={s} />
                          <small className="suave">{s.responsavel_nome ?? 'Sem responsável'}</small>
                        </article>
                      ))}
                    </section>
                  )
                })}
              </div>
            </>
          ) : (
            <p className="info">Esta equipa ainda não tem Sprints. Cria um em <Link to="/backlog">Backlog e Sprint</Link>.</p>
          )}
        </section>

        <div>
          <section className="cartao">
            <h2>Membros</h2>
            <ul className="membros">
              {equipa.membros.map((m) => {
                const carga = sprint?.carga.find((c) => c.id === m.id)
                return (
                  <li key={m.id}>
                    <Avatar nome={m.nome} />
                    <span className="resumo">{m.nome}</span>
                    {carga && <small className="suave">{carga.story_points}/{carga.capacidade_sp} SP</small>}
                  </li>
                )
              })}
            </ul>
          </section>

          <section className="cartao">
            <h2>Em risco ou bloqueadas</h2>
            {dados.em_risco.length === 0 && <p className="info">Nada em risco neste momento.</p>}
            <ul className="criterios">
              {dados.em_risco.map((s) => (
                <li key={s.id}>
                  <span>{codigoStory(s.id)} {s.descricao}</span>
                  <span className="etiquetas sinais"><SinaisStory story={s} /></span>
                </li>
              ))}
            </ul>
          </section>

          <section className="cartao">
            <h2>Conversa recente</h2>
            {dados.comentarios_recentes.length === 0 && <p className="info">Ainda não há comentários nos pedidos desta equipa.</p>}
            <ul className="comentarios">
              {dados.comentarios_recentes.map((c) => (
                <li key={c.id}>
                  <div className="cabecalho-comentario">
                    <strong>{c.autor}</strong>
                    <small className="suave">{tempoRelativo(c.data)}</small>
                  </div>
                  <p className="texto">{c.texto}</p>
                  <Link to={`/pedidos/${c.pedido}`} className="ligacao-suave">{c.pedido_titulo}</Link>
                </li>
              ))}
            </ul>
          </section>
        </div>
      </div>
    </Pagina>
  )
}
