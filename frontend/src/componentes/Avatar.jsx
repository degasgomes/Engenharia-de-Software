import { iniciais } from '../formatos.js'

export function Avatar({ nome }) {
  return <span className="avatar" title={nome}>{iniciais(nome)}</span>
}
