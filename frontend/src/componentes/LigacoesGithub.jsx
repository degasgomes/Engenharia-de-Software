import { tempoRelativo } from '../formatos.js'

// US 3.2: commits e pull requests do GitHub ligados ao pedido (ou às suas User Stories).
export default function LigacoesGithub({ ligacoes }) {
  if (!ligacoes?.length) {
    return (
      <p className="suave nota">
        Sem commits nem pull requests ligados. Menciona o código do pedido (F-001) ou da story (US-001) na
        mensagem do commit.
      </p>
    )
  }
  return (
    <ul className="criterios ligacoes-github">
      {ligacoes.map((l) => (
        <li key={l.id}>
          <span>
            <span className="chip">{l.tipo === 'PR' ? 'Pull request' : 'Commit'}</span>{' '}
            {l.url ? <a href={l.url} target="_blank" rel="noreferrer">{l.referencia}</a> : l.referencia}{' '}
            {l.mensagem.split('\n')[0]}
          </span>
          <span className="suave">{l.autor} · {tempoRelativo(l.data)}</span>
        </li>
      ))}
    </ul>
  )
}
