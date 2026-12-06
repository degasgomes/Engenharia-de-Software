const CLASSE_ESTADO_STORY = { A_FAZER: 'cinza', EM_PROGRESSO: 'amarelo', EM_REVISAO: 'azul', CONCLUIDO: 'verde' }

export function EstadoStory({ story }) {
  return <span className={`pill pill-${CLASSE_ESTADO_STORY[story.estado]}`}>{story.estado_display}</span>
}

// Definition of Ready: a story só entra num Sprint com pelo menos um critério de aceitação.
export function Pronta({ story }) {
  return story.pronta
    ? <span className="chip chip-verde" title="Cumpre a Definition of Ready">✓ Pronta</span>
    : <span className="chip chip-aviso" title="Falta pelo menos um critério de aceitação">Sem critérios</span>
}

// Diagrama de Estados 2: uma story pode estar bloqueada (depende de outra por concluir) ou em risco.
export function SinaisStory({ story }) {
  return (
    <>
      {story.bloqueada && <span className="chip chip-aviso" title="Depende de stories por concluir">🔒 Bloqueada</span>}
      {story.em_risco && <span className="chip chip-risco" title="O Sprint terminou ou está a terminar">⚠ Em risco</span>}
    </>
  )
}
