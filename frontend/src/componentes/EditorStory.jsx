import { useState } from 'react'
import * as api from '../api.js'
import { codigoStory } from '../formatos.js'

const CRITERIO_VAZIO = { dado: '', quando: '', entao: '' }

// Editor de uma User Story: descrição, Story Points, dependências e critérios de aceitação.
export default function EditorStory({ story, stories, executar, ocupado }) {
  const [descricao, setDescricao] = useState(story.descricao)
  const [pontos, setPontos] = useState(story.story_points ?? '')
  const [criterio, setCriterio] = useState(CRITERIO_VAZIO)
  const campo = (nome) => ({
    value: criterio[nome],
    onChange: (e) => setCriterio({ ...criterio, [nome]: e.target.value }),
    required: true,
  })

  return (
    <div className="editor-story">
      <form
        onSubmit={(e) => {
          e.preventDefault()
          executar(() => api.editarUserStory(story.id, { descricao, story_points: pontos === '' ? null : Number(pontos) }))
        }}
      >
        <label>
          Descrição
          <textarea rows={3} value={descricao} onChange={(e) => setDescricao(e.target.value)} required />
        </label>
        <div className="acoes">
          <label className="em-linha">
            Story Points
            <input type="number" min="0" max="100" value={pontos} onChange={(e) => setPontos(e.target.value)} className="curto" />
          </label>
          <button type="button" className="perigo" disabled={ocupado} onClick={() => executar(() => api.apagarUserStory(story.id))}>
            Descartar
          </button>
          <button type="submit" className="primario" disabled={ocupado}>Guardar</button>
        </div>
      </form>

      <h3>Dependências</h3>
      <p className="suave nota-curta">A story só pode arrancar quando as stories de que depende estiverem concluídas.</p>
      <div className="etiquetas">
        {stories
          .filter((outra) => outra.id !== story.id)
          .map((outra) => (
            <label key={outra.id} className="em-linha dependencia">
              <input
                type="checkbox"
                checked={story.depende_de.includes(outra.id)}
                disabled={ocupado}
                onChange={(e) =>
                  executar(() =>
                    api.editarUserStory(story.id, {
                      depende_de: e.target.checked
                        ? [...story.depende_de, outra.id]
                        : story.depende_de.filter((id) => id !== outra.id),
                    }),
                  )
                }
              />
              {codigoStory(outra.id)}
            </label>
          ))}
      </div>

      <h3>Critérios de aceitação</h3>
      {story.criterios.length === 0 && <p className="info">Ainda não há critérios. Sem critérios, a story não entra num Sprint.</p>}
      <ul className="criterios">
        {story.criterios.map((c) => (
          <li key={c.id}>
            <span><b>Dado</b> {c.dado}, <b>quando</b> {c.quando}, <b>então</b> {c.entao}</span>
            <button className="ligacao" disabled={ocupado} onClick={() => executar(() => api.retirarCriterio(story.id, c.id))} aria-label="Retirar critério">✕</button>
          </li>
        ))}
      </ul>
      <form
        className="linha-formulario"
        onSubmit={async (e) => {
          e.preventDefault()
          if (await executar(() => api.acrescentarCriterio(story.id, criterio))) setCriterio(CRITERIO_VAZIO)
        }}
      >
        <input placeholder="Dado…" aria-label="Dado" {...campo('dado')} />
        <input placeholder="Quando…" aria-label="Quando" {...campo('quando')} />
        <input placeholder="Então…" aria-label="Então" {...campo('entao')} />
        <button type="submit" className="secundario" disabled={ocupado}>+ Critério</button>
      </form>
    </div>
  )
}
