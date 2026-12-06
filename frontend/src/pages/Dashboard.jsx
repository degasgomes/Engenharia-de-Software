import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import * as api from '../api.js'
import { usePedidos } from '../usePedidos.js'
import { Erro, Estado, Pagina } from '../componentes/index.js'
import { codigoPedido, codigoStory, dataCurta } from '../formatos.js'

// Um pedido passa de Submetido a Em Triagem logo na submissão, por isso Submetido não tem barra.
const ESTADOS = [
  ['EM_TRIAGEM', 'Em triagem'],
  ['APROVADO', 'Aprovado'],
  ['REJEITADO', 'Rejeitado'],
  ['PLANEADO', 'Planeado'],
  ['EM_DESENVOLVIMENTO', 'Em desenv.'],
  ['LANCADO', 'Lançado'],
]

// Estados em que o pedido já foi aprovado pelo Gestor de Produto (inclui os que já avançaram).
const JA_APROVADOS = ['APROVADO', 'PLANEADO', 'EM_DESENVOLVIMENTO', 'LANCADO']

// US 4.1: os indicadores refletem as mudanças no quadro em menos de 30 segundos.
export const INTERVALO_METRICAS = 30_000

const dias = (valor) => (valor === null || valor === undefined ? '—' : `${valor} d`)

function CargaEquipas({ equipas }) {
  return (
    <section className="cartao">
      <h2>Carga das equipas</h2>
      {equipas.map((eq) => (
        <div key={eq.equipa} className="carga">
          <strong>{eq.equipa}</strong> <span className="suave">{eq.sprint ? `· Sprint ${eq.sprint}` : '· sem Sprint'}</span>
          <ul className="carga-membros">
            {eq.membros.map((m) => {
              const excesso = m.capacidade_sp > 0 && m.story_points > m.capacidade_sp
              return (
                <li key={m.id}>
                  <span>{m.nome}</span>
                  <div className="trilho">
                    <div
                      className={excesso ? 'excesso' : ''}
                      style={{ width: `${m.capacidade_sp ? Math.min(100, (m.story_points / m.capacidade_sp) * 100) : 0}%` }}
                    />
                  </div>
                  <span>{m.story_points}/{m.capacidade_sp} SP</span>
                </li>
              )
            })}
          </ul>
        </div>
      ))}
    </section>
  )
}

// US 4.1: Story Points concluídos em cada um dos últimos Sprints, por equipa.
function Velocity({ velocity }) {
  const equipas = [...new Set(velocity.map((v) => v.equipa))]
  return (
    <section className="cartao">
      <h2>Velocity</h2>
      {equipas.map((equipa) => {
        const sprints = velocity.filter((v) => v.equipa === equipa)
        const maximo = Math.max(1, ...sprints.map((s) => s.story_points))
        // O Sprint em curso ainda vai a meio: a média só conta os que terminaram.
        const terminados = sprints.filter((s) => s.terminado)
        const media = terminados.length ? Math.round(terminados.reduce((soma, s) => soma + s.story_points, 0) / terminados.length) : null
        return (
          <div key={equipa} className="velocity">
            <div className="linha-progresso">
              <strong>{equipa}</strong>
              <span className="suave">{media === null ? 'ainda sem Sprints terminados' : `média de ${media} SP por Sprint terminado`}</span>
            </div>
            <div className="barras barras-baixas" role="img" aria-label={`Velocity da ${equipa}`}>
              {sprints.map((s) => (
                <div key={s.sprint} className={s.terminado ? 'barra' : 'barra em-curso'}>
                  <span className="valor">{s.story_points}</span>
                  <div style={{ height: `${(s.story_points / maximo) * 100}%` }} />
                  <small>{s.terminado ? `S${s.sprint}` : `S${s.sprint} · em curso`}</small>
                </div>
              ))}
            </div>
          </div>
        )
      })}
      <p className="suave nota-curta">Story Points das User Stories concluídas em cada Sprint.</p>
    </section>
  )
}

// US 4.3: stories Em Progresso há mais tempo do que o Cycle Time médio da mesma estimativa.
function AlertasAtraso({ alertas }) {
  return (
    <section className="cartao alerta-atraso" role="alert">
      <h2>Risco de atraso</h2>
      <ul>
        {alertas.map((a) => (
          <li key={a.id}>
            <strong>{codigoStory(a.id)}</strong> {a.descricao} · {a.dias} d em progresso (média {a.media_dias} d para {a.story_points} SP) · release {a.release}
          </li>
        ))}
      </ul>
    </section>
  )
}

function Indicador({ titulo, valor, nota }) {
  return (
    <section className="cartao indicador">
      <span className="suave">{titulo}</span>
      <strong>{valor}</strong>
      <small>{nota}</small>
    </section>
  )
}

export default function Dashboard() {
  const { pedidos, erro } = usePedidos()
  const [releases, setReleases] = useState([])
  const [metricas, setMetricas] = useState(null)

  useEffect(() => {
    api.obterRoadmap().then(setReleases).catch(() => {})
    const lerMetricas = () => Promise.resolve(api.obterMetricas()).then(setMetricas).catch(() => {})
    lerMetricas()
    const intervalo = setInterval(lerMetricas, INTERVALO_METRICAS)
    return () => clearInterval(intervalo)
  }, [])

  if (!pedidos) return <Pagina titulo="Dashboard">{erro ? <Erro erro={erro} /> : <p className="info">A carregar…</p>}</Pagina>

  const contar = (estado) => pedidos.filter((p) => p.estado === estado).length
  const semanaPassada = Date.now() - 7 * 86400 * 1000
  const novos = pedidos.filter((p) => new Date(p.data_submissao) > semanaPassada).length
  const porEstado = ESTADOS.map(([estado, nome]) => ({ nome, total: contar(estado) }))
  const maximo = Math.max(1, ...porEstado.map((e) => e.total))
  // Um pedido rejeitado já não está em jogo, por mais votos que tenha.
  const maisVotados = pedidos
    .filter((p) => p.estado !== 'REJEITADO')
    .sort((a, b) => b.total_votos - a.total_votos).slice(0, 4)
  const maxVotos = Math.max(1, ...maisVotados.map((p) => p.total_votos))
  const recentes = [...pedidos]
    .sort((a, b) => new Date(b.data_submissao) - new Date(a.data_submissao))
    .slice(0, 4)
  const totalVotos = pedidos.reduce((soma, p) => soma + p.total_votos, 0)

  return (
    <Pagina titulo="Dashboard">
      <div className="grelha-4">
        <Indicador titulo="Pedidos submetidos" valor={pedidos.length} nota={`+${novos} nos últimos 7 dias`} />
        <Indicador
          titulo="Aprovados / Rejeitados"
          valor={`${pedidos.filter((p) => JA_APROVADOS.includes(p.estado)).length} / ${contar('REJEITADO')}`}
          nota="decisões do Gestor de Produto"
        />
        <Indicador titulo="Votos" valor={totalVotos} nota="em todos os pedidos" />
        <Indicador titulo="Por avaliar" valor={contar('SUBMETIDO') + contar('EM_TRIAGEM')} nota="à espera de decisão" />
      </div>

      {metricas && (
        <div className="grelha-4">
          <Indicador titulo="Lead time" valor={dias(metricas.lead_time_dias)} nota="da submissão ao lançamento" />
          <Indicador titulo="Cycle time" valor={dias(metricas.cycle_time_dias)} nota="do arranque à conclusão da story" />
          <Indicador titulo="Progresso do roadmap" valor={`${metricas.progresso_roadmap}%`} nota="stories concluídas nas releases" />
          <Indicador titulo="Stories em risco" valor={metricas.stories_em_risco} nota="Sprint terminado ou story bloqueada" />
        </div>
      )}

      {metricas?.alertas_atraso?.length > 0 && <AlertasAtraso alertas={metricas.alertas_atraso} />}

      <div className="grelha-2-1">
        <section className="cartao">
          <h2>Pedidos por estado</h2>
          <div className="barras">
            {porEstado.map((e) => (
              <div key={e.nome} className="barra">
                <span className="valor">{e.total}</span>
                <div style={{ height: `${(e.total / maximo) * 100}%` }} />
                <small>{e.nome}</small>
              </div>
            ))}
          </div>
        </section>
        <section className="cartao">
          <h2>Mais votados</h2>
          {maisVotados.map((p) => (
            <div key={p.id} className="progresso">
              <Link to={`/pedidos/${p.id}`} className="suave">{p.titulo}</Link>
              <div className="trilho"><div className="suave-preenchido" style={{ width: `${(p.total_votos / maxVotos) * 100}%` }} /></div>
            </div>
          ))}
        </section>
      </div>

      {releases.length > 0 && (
        <section className="cartao">
          <div className="cabecalho-cartao">
            <h2>Progresso do roadmap</h2>
            <Link to="/roadmap" className="ligacao-suave">Ver roadmap →</Link>
          </div>
          {releases.map((r) => (
            <div key={r.id} className="progresso">
              <div className="linha-progresso">
                <strong>{r.nome}</strong>
                <span className="suave">
                  {r.pedidos.length} {r.pedidos.length === 1 ? 'pedido' : 'pedidos'} ·{' '}
                  {r.publicada ? `publicada a ${dataCurta(r.data_publicacao)}` : `prevista para ${dataCurta(r.data_prevista)}`}
                </span>
                <span>{r.progresso}%</span>
              </div>
              <div
                className="trilho"
                role="progressbar"
                aria-label={`Progresso da ${r.nome}`}
                aria-valuenow={r.progresso}
                aria-valuemin={0}
                aria-valuemax={100}
              >
                <div style={{ width: `${r.progresso}%` }} />
              </div>
            </div>
          ))}
          <p className="suave nota-curta">Percentagem de User Stories concluídas nos pedidos de cada release.</p>
        </section>
      )}

      {metricas?.velocity?.length > 0 && <Velocity velocity={metricas.velocity} />}

      {metricas?.carga_equipas?.length > 0 && <CargaEquipas equipas={metricas.carga_equipas} />}

      <section className="cartao">
        <div className="cabecalho-cartao">
          <h2>Pedidos recentes</h2>
          <Link to="/pedidos" className="ligacao-suave">Ver todos →</Link>
        </div>
        {recentes.map((p) => (
          <Link key={p.id} to={`/pedidos/${p.id}`} className="linha-recente">
            <span className="suave codigo">{codigoPedido(p.id)}</span>
            <span className="titulo-recente">{p.titulo}</span>
            <Estado pedido={p} />
            <span className="votos">▲ {p.total_votos}</span>
          </Link>
        ))}
        {recentes.length === 0 && <p className="info">Ainda não há pedidos.</p>}
      </section>
    </Pagina>
  )
}
