import { useState } from 'react'
import * as api from '../api.js'
import { useSessao } from '../sessao.jsx'
import { useDados } from '../useDados.js'
import { Erro, Pagina } from '../componentes/index.js'
import BacklogStories from '../componentes/BacklogStories.jsx'
import QuadroStories from '../componentes/QuadroStories.jsx'
import { codigoPedido, codigoStory } from '../formatos.js'

export default function UserStories() {
  const { eGestor, podePlanear } = useSessao()
  const { dados, erro, ocupado, executar } = useDados(async () => {
    const [stories, pedidos] = await Promise.all([api.listarUserStories(), api.listarPedidos()])
    return { stories, pedidos }
  })
  const [separador, setSeparador] = useState('backlog')
  const [pedidoId, setPedidoId] = useState('')
  const [nova, setNova] = useState('')
  const [aviso, setAviso] = useState(null)

  if (!dados) return <Pagina titulo="User Stories">{erro ? <Erro erro={erro} /> : <p className="info">A carregar…</p>}</Pagina>

  const aprovados = dados.pedidos.filter((p) => ['APROVADO', 'PLANEADO', 'EM_DESENVOLVIMENTO'].includes(p.estado))

  async function gerar(e) {
    e.preventDefault()
    setAviso(null)
    let story
    const correu = await executar(async () => { story = await api.gerarUserStory(pedidoId) })
    if (!correu) return
    setAviso(
      story.gerada_por_ia
        ? `A IA escreveu o esboço ${codigoStory(story.id)}. Reveja-o e edite-o ou descarte-o.`
        : `A IA não respondeu. A story ${codigoStory(story.id)} foi criada com a descrição original do pedido, sem critérios.`,
    )
    setPedidoId('')
  }

  return (
    <Pagina titulo="User Stories">
      {eGestor && (
        <section className="cartao">
          <h2>Gerar User Story com IA</h2>
          <form className="linha-formulario" onSubmit={gerar}>
            <select value={pedidoId} onChange={(e) => setPedidoId(e.target.value)} required aria-label="Pedido aprovado">
              <option value="">Escolher um pedido aprovado…</option>
              {aprovados.map((p) => <option key={p.id} value={p.id}>{codigoPedido(p.id)} {p.titulo}</option>)}
            </select>
            <button type="submit" className="primario" disabled={ocupado || !pedidoId}>{ocupado ? 'A gerar…' : '✨ Gerar esboço'}</button>
          </form>
          <p className="suave nota-curta">A IA só sugere: o esboço fica em A Fazer, no fim do backlog, para o Gestor de Produto rever.</p>
        </section>
      )}
      {podePlanear && (
        <form
          className="linha-formulario margem"
          onSubmit={async (e) => {
            e.preventDefault()
            if (await executar(() => api.criarUserStory(nova))) setNova('')
          }}
        >
          <input value={nova} onChange={(e) => setNova(e.target.value)} placeholder="Como <papel>, eu preciso de <o quê>, para que <benefício>" aria-label="Nova User Story" required />
          <button type="submit" className="secundario" disabled={ocupado}>+ Story manual</button>
        </form>
      )}
      {aviso && <p className="sucesso" role="status">{aviso}</p>}
      <Erro erro={erro} />

      <div className="separadores linha-separadores" role="tablist">
        {[['backlog', `Product Backlog (${dados.stories.length})`], ['quadro', 'Quadro de estados']].map(([chave, nome]) => (
          <button key={chave} role="tab" aria-selected={separador === chave} className={separador === chave ? 'ativo' : ''} onClick={() => setSeparador(chave)}>{nome}</button>
        ))}
      </div>
      {separador === 'backlog'
        ? <BacklogStories stories={dados.stories} executar={executar} ocupado={ocupado} podePlanear={podePlanear} />
        : <QuadroStories stories={dados.stories} executar={executar} ocupado={ocupado} />}
    </Pagina>
  )
}
