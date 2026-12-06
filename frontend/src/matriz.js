// Matriz impacto / esforço: pedidos com os mesmos valores caem na mesma célula e ficavam em cima
// uns dos outros. Aqui agrupam-se por célula e cada pedido recebe um desvio vertical, em píxeis,
// para o grupo ficar em leque à volta do ponto e todos os códigos se lerem.

export const PASSO_DO_LEQUE = 22

export function desviosDoGrupo(tamanho) {
  return Array.from({ length: tamanho }, (_, i) => Math.round((i - (tamanho - 1) / 2) * PASSO_DO_LEQUE))
}

// Devolve [{ pedido, desvio }] pela mesma ordem de entrada.
export function espalharPorCelula(pedidos) {
  const grupos = new Map()
  for (const p of pedidos) {
    const chave = `${p.impacto}/${p.esforco}`
    grupos.set(chave, [...(grupos.get(chave) ?? []), p])
  }
  const desvios = new Map()
  for (const grupo of grupos.values()) {
    const lista = desviosDoGrupo(grupo.length)
    grupo.forEach((p, i) => desvios.set(p.id, lista[i]))
  }
  return pedidos.map((pedido) => ({ pedido, desvio: desvios.get(pedido.id) }))
}
