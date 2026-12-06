// Apoio dos testes E2E: contas de demonstração, início de sessão e criação de dados pela API.
import { expect } from '@playwright/test'

export const CONTAS = {
  cliente: { email: 'sofia@exemplo.pt', password: 'demo-cliente-2026', nome: 'Sofia Cliente' },
  gestor: { email: 'tiago@exemplo.pt', password: 'demo-gestor-2026', nome: 'Tiago Gestor' },
}

// Um nome único por execução, para os testes não dependerem de dados anteriores.
export const unico = (prefixo) => `${prefixo} ${Date.now()}-${Math.floor(Math.random() * 1000)}`

export async function entrar(page, conta) {
  await page.goto('/entrar')
  await page.getByLabel('Email').fill(conta.email)
  await page.getByLabel('Palavra-passe').fill(conta.password)
  await page.locator('form').getByRole('button', { name: 'Entrar' }).click()
  await expect(page.getByText(conta.nome, { exact: true }).first()).toBeVisible()
}

// Abre uma sessão noutro contexto (por exemplo, o cliente que recebe a notificação).
export async function paginaDe(browser, conta) {
  const contexto = await browser.newContext()
  const page = await contexto.newPage()
  await entrar(page, conta)
  return page
}

async function chamar(request, conta, metodo, caminho, dados) {
  const login = await request.post('/api/v1/auth/token', { data: { email: conta.email, password: conta.password } })
  const { access } = await login.json()
  const resposta = await request.fetch(`/api/v1${caminho}`, {
    method: metodo,
    data: dados,
    headers: { Authorization: `Bearer ${access}` },
  })
  expect(resposta.ok(), `${metodo} ${caminho} → ${resposta.status()}`).toBeTruthy()
  return resposta.json()
}

export const codigoPedido = (id) => `F-${String(id).padStart(3, '0')}`

export async function criarPedido(request, titulo, conta = CONTAS.cliente) {
  const pedido = await chamar(request, conta, 'POST', '/pedidos', {
    titulo,
    problema: `Descrição do pedido "${titulo}", escrita pelo teste E2E.`,
  })
  return pedido.id
}

export async function criarPedidoAprovado(request, titulo) {
  const id = await criarPedido(request, titulo)
  await chamar(request, CONTAS.gestor, 'PATCH', `/pedidos/${id}`, { esforco: 2, impacto: 4 })
  await chamar(request, CONTAS.gestor, 'POST', `/pedidos/${id}/aprovar`)
  return id
}

export const criarRelease = (request, nome) =>
  chamar(request, CONTAS.gestor, 'POST', '/releases', { nome, data_prevista: '2027-06-30' })

export async function criarSprint(request) {
  const equipas = await chamar(request, CONTAS.gestor, 'GET', '/equipas')
  return chamar(request, CONTAS.gestor, 'POST', '/sprints', {
    equipa: equipas[0].id,
    objetivo: unico('Sprint E2E'),
    data_inicio: '2027-01-04',
    data_fim: '2027-01-15',
  })
}

// Navega pelo menu lateral (há outras ligações com o mesmo texto nos ecrãs).
export const irPara = (page, nome) => page.locator('aside').getByRole('link', { name: nome }).click()
