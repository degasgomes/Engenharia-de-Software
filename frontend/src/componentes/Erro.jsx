export function Erro({ erro }) {
  return erro ? <p className="erro" role="alert">{erro.message}</p> : null
}
