import { useState } from 'react'
import { guardarTema, lerTema, outroTema } from '../tema.js'

export function BotaoTema() {
  const [tema, setTema] = useState(lerTema)
  const seguinte = outroTema(tema)
  return (
    <button
      className="botao-tema"
      onClick={() => {
        guardarTema(seguinte)
        setTema(seguinte)
      }}
      aria-label={`Mudar para o modo ${seguinte}`}
      title={`Mudar para o modo ${seguinte}`}
    >
      {tema === 'escuro' ? '☀️' : '🌙'}
    </button>
  )
}
