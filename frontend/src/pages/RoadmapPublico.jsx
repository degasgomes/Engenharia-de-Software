import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import * as api from '../api.js'
import { BotaoTema, Erro, VisaoExecutiva } from '../componentes/index.js'

// US 1.4: o roadmap aberto por um link de partilha, sem sessão e só de leitura.
export default function RoadmapPublico() {
  const { token } = useParams()
  const [releases, setReleases] = useState(null)
  const [erro, setErro] = useState(null)

  useEffect(() => {
    api.obterRoadmapPublico(token).then((dados) => setReleases(dados.releases)).catch(setErro)
  }, [token])

  return (
    <div className="pagina publica">
      <header className="topo">
        <h1>FeatureFlow · Roadmap</h1>
        <span className="suave">Vista só de leitura, partilhada pela equipa de produto</span>
        <div className="conta"><BotaoTema /></div>
      </header>
      <div className="conteudo">
        {erro?.status === 404 && <p className="info">Este link não existe ou foi revogado.</p>}
        {erro && erro.status !== 404 && <Erro erro={erro} />}
        {!erro && !releases && <p className="info">A carregar…</p>}
        {releases && <VisaoExecutiva releases={releases} />}
      </div>
    </div>
  )
}
