export function BotaoVoto({ pedido, aoVotar, ocupado }) {
  return (
    <button
      className={pedido.votado ? 'voto votado' : 'voto'}
      onClick={() => aoVotar(pedido)}
      disabled={ocupado || !pedido.aceita_votos}
      aria-pressed={pedido.votado}
      title={
        !pedido.aceita_votos
          ? 'Este pedido já não aceita alterações de votos'
          : pedido.votado ? 'Retirar voto' : 'Votar'
      }
    >
      ▲ {pedido.total_votos}
    </button>
  )
}
