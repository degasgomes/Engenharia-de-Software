import { useState } from 'react'
import * as api from '../api.js'
import { useSessao } from '../sessao.jsx'
import { Erro, Pagina } from '../componentes/index.js'

const NOMES_PERFIL = {
  CLIENTE: 'Cliente',
  GESTOR_PRODUTO: 'Gestor de Produto',
  GESTOR_PROJETO: 'Gestor de Projeto',
  PROGRAMADOR: 'Programador',
}

const VAZIO = { atual: '', nova: '', confirmar: '' }

// Gerir perfil: o próprio utilizador muda o nome e a palavra-passe. O e-mail e o perfil são do admin.
export default function Perfil() {
  const { utilizador, atualizarUtilizador } = useSessao()
  const [nome, setNome] = useState(utilizador.nome)
  const [senhas, setSenhas] = useState(VAZIO)
  const [aviso, setAviso] = useState(null)
  const [erro, setErro] = useState(null)

  async function executar(acao, mensagem) {
    setErro(null)
    setAviso(null)
    try {
      await acao()
      setAviso(mensagem)
    } catch (err) {
      setErro(err)
    }
  }

  function guardarNome(e) {
    e.preventDefault()
    executar(async () => atualizarUtilizador(await api.atualizarPerfil({ nome })), 'Nome guardado.')
  }

  function mudarPalavraPasse(e) {
    e.preventDefault()
    if (senhas.nova !== senhas.confirmar) {
      setAviso(null)
      setErro(new Error('As duas palavras-passe novas não coincidem.'))
      return
    }
    executar(async () => {
      await api.mudarPalavraPasse(senhas.atual, senhas.nova)
      setSenhas(VAZIO)
    }, 'Palavra-passe alterada.')
  }

  const campo = (chave) => ({ value: senhas[chave], onChange: (e) => setSenhas({ ...senhas, [chave]: e.target.value }) })

  return (
    <Pagina titulo="O meu perfil">
      <Erro erro={erro} />
      {aviso && <p className="sucesso" role="status">{aviso}</p>}
      <section className="cartao">
        <h2>Dados da conta</h2>
        <dl className="dados-conta">
          <dt>E-mail</dt><dd>{utilizador.email}</dd>
          <dt>Perfil</dt><dd>{NOMES_PERFIL[utilizador.perfil] ?? utilizador.perfil}</dd>
        </dl>
        <form className="linha-formulario" onSubmit={guardarNome}>
          <label className="campo">
            Nome
            <input value={nome} onChange={(e) => setNome(e.target.value)} required maxLength={100} />
          </label>
          <button type="submit" className="secundario">Guardar nome</button>
        </form>
      </section>
      <section className="cartao">
        <h2>Palavra-passe</h2>
        <form className="formulario-senha" onSubmit={mudarPalavraPasse}>
          <label className="campo">Palavra-passe atual<input type="password" autoComplete="current-password" required {...campo('atual')} /></label>
          <label className="campo">Nova palavra-passe<input type="password" autoComplete="new-password" required minLength={8} {...campo('nova')} /></label>
          <label className="campo">Confirmar a nova<input type="password" autoComplete="new-password" required {...campo('confirmar')} /></label>
          <button type="submit" className="primario">Mudar palavra-passe</button>
        </form>
      </section>
    </Pagina>
  )
}
