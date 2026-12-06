import { useEffect, useState } from 'react'
import * as api from '../api.js'
import { Erro } from './Erro.jsx'
import { parseEtiquetas } from '../etiquetas.js'
import { CampoEtiquetas } from './Etiquetas.jsx'

// US 1.4: o autor (ou o Gestor de Produto) edita o pedido. Cada gravação cria uma versão.
export default function EdicaoPedido({ pedido, aoGuardar, aoCancelar }) {
  const [titulo, setTitulo] = useState(pedido.titulo)
  const [problema, setProblema] = useState(pedido.problema)
  const [categoria, setCategoria] = useState(pedido.categoria_id ?? '')
  const [tags, setTags] = useState(pedido.tags.join(', '))
  const [categorias, setCategorias] = useState([])
  const [erro, setErro] = useState(null)
  const [ocupado, setOcupado] = useState(false)

  useEffect(() => {
    api.listarCategorias().then(setCategorias).catch(() => setCategorias([]))
  }, [])

  async function guardar(e) {
    e.preventDefault()
    setErro(null)
    setOcupado(true)
    try {
      aoGuardar(
        await api.editarPedido(pedido.id, {
          titulo,
          problema,
          categoria: categoria === '' ? null : Number(categoria),
          tags: parseEtiquetas(tags),
        }),
      )
    } catch (err) {
      setErro(err)
      setOcupado(false)
    }
  }

  return (
    <form className="cartao" onSubmit={guardar} aria-label="Editar pedido">
      <h2>Editar pedido</h2>
      <label>
        Título
        <input value={titulo} onChange={(e) => setTitulo(e.target.value)} maxLength={200} required />
      </label>
      <label>
        Descrição
        <textarea value={problema} onChange={(e) => setProblema(e.target.value)} rows={5} required />
      </label>
      <div className="duas-colunas">
        <label>
          Categoria
          <select value={categoria} onChange={(e) => setCategoria(e.target.value)}>
            <option value="">Sem categoria</option>
            {categorias.map((c) => <option key={c.id} value={c.id}>{c.nome}</option>)}
          </select>
        </label>
        <CampoEtiquetas valor={tags} aoMudar={setTags} />
      </div>
      <p className="suave nota-curta">Ao guardar, fica registada uma nova versão no histórico do pedido.</p>
      <Erro erro={erro} />
      <div className="acoes">
        <button type="button" className="secundario" onClick={aoCancelar}>Cancelar</button>
        <button type="submit" className="primario" disabled={ocupado}>Guardar alterações</button>
      </div>
    </form>
  )
}
