// Etiquetas escritas como "pdf, relatórios" passam a uma lista, sem vazias.
export const parseEtiquetas = (texto) =>
  texto
    .split(',')
    .map((t) => t.trim())
    .filter(Boolean)
