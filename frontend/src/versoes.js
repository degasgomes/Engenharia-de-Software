const CAMPOS = [
  ['titulo', 'o título'],
  ['problema', 'a descrição'],
  ['categoria', 'a categoria'],
  ['tags', 'as etiquetas'],
]

// O que mudou de uma versão do pedido para a seguinte.
export function alteracoes(anterior, atual) {
  if (!anterior) return ['Versão original']
  const mudancas = CAMPOS.filter(([campo]) => anterior[campo] !== atual[campo]).map(([, nome]) => `Alterou ${nome}`)
  return mudancas.length ? mudancas : ['Sem alterações']
}
