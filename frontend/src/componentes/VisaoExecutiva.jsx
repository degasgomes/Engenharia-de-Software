import { useState } from 'react'
import { dataCurta } from '../formatos.js'

const SEM_CATEGORIA = 'Sem categoria'

function porCategoria(pedidos) {
  const grupos = new Map()
  for (const p of pedidos) {
    const nome = p.categoria || SEM_CATEGORIA
    grupos.set(nome, [...(grupos.get(nome) ?? []), p])
  }
  return [...grupos].sort(([a], [b]) => (a === SEM_CATEGORIA) - (b === SEM_CATEGORIA) || a.localeCompare(b, 'pt'))
}

function Pedidos({ pedidos }) {
  return (
    <ul className="lista-executiva">
      {pedidos.map((p, i) => (
        <li key={`${i}-${p.titulo}`}>
          <span>{p.titulo}</span>
          <span className="pill">{p.estado}</span>
        </li>
      ))}
    </ul>
  )
}

// US 1.1: só Releases, Milestones e os pedidos de cada Release, sem detalhes de engenharia.
// Recebe os pedidos já com o estado por extenso: serve o roadmap interno e o link partilhado.
export function VisaoExecutiva({ releases }) {
  const [agrupar, setAgrupar] = useState(false)

  return (
    <div className="visao-executiva">
      <label className="opcao">
        <input type="checkbox" checked={agrupar} onChange={(e) => setAgrupar(e.target.checked)} /> Agrupar por categoria
      </label>
      {releases.length === 0 && <p className="info">Ainda não há releases planeadas.</p>}
      {releases.map((r) => (
        <section key={r.nome} className="cartao">
          <div className="cabecalho-cartao">
            <h2>
              {r.nome}{' '}
              <span className={r.publicada ? 'pill pill-verde' : 'pill pill-azul'}>{r.publicada ? 'Lançada' : 'Prevista'}</span>
            </h2>
            <span className="suave">{dataCurta(r.data_prevista)}</span>
          </div>
          {r.milestones.length > 0 && (
            <ul className="milestones">
              {r.milestones.map((m) => (
                <li key={`${m.nome}-${m.data}`}><span className="gantt-milestone amostra" /> {m.nome} <span className="suave">· {dataCurta(m.data)}</span></li>
              ))}
            </ul>
          )}
          {r.pedidos.length === 0 && <p className="info">Sem funcionalidades nesta release.</p>}
          {agrupar
            ? porCategoria(r.pedidos).map(([categoria, pedidos]) => (
                <div key={categoria} role="group" aria-label={categoria} className="grupo-categoria">
                  <h3>{categoria}</h3>
                  <Pedidos pedidos={pedidos} />
                </div>
              ))
            : <Pedidos pedidos={r.pedidos} />}
        </section>
      ))}
    </div>
  )
}
