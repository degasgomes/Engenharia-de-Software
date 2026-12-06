const CLASSE_ESTADO = {
  SUBMETIDO: 'azul',
  EM_TRIAGEM: 'amarelo',
  APROVADO: 'verde',
  REJEITADO: 'vermelho',
  PLANEADO: 'azul',
  EM_DESENVOLVIMENTO: 'amarelo',
  LANCADO: 'verde',
}

export function Estado({ pedido }) {
  return (
    <span className={`pill pill-${CLASSE_ESTADO[pedido.estado] ?? 'cinza'}`}>
      {pedido.estado_display}
    </span>
  )
}
