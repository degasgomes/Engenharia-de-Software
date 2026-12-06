// Etiquetas (tags) dos pedidos: mostrar e escrever.

export function Etiquetas({ tags }) {
  if (!tags?.length) return null
  return (
    <span className="etiquetas" aria-label="Etiquetas">
      {tags.map((t) => <span key={t} className="chip chip-tag">#{t}</span>)}
    </span>
  )
}

export function CampoEtiquetas({ valor, aoMudar }) {
  return (
    <label>
      Etiquetas
      <input
        placeholder="Separadas por vírgulas, por exemplo: pdf, relatórios"
        value={valor}
        onChange={(e) => aoMudar(e.target.value)}
      />
    </label>
  )
}
