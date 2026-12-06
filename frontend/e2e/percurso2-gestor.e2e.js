import { expect, test } from '@playwright/test'
import { CONTAS, criarPedido, entrar, irPara, unico } from './apoio.js'

test('Percurso 2: o gestor faz a triagem, aprova e prioriza na matriz', async ({ page, request }) => {
  const titulo = unico('E2E modo escuro')
  const id = await criarPedido(request, titulo)
  await entrar(page, CONTAS.gestor)
  await page.goto(`/pedidos/${id}`)

  // Triagem com IA (adaptador falso): sugere prioridade e a decisão continua a ser do Gestor.
  await expect(page.getByRole('heading', { name: 'Triagem com IA' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Aprovar' })).toBeDisabled()

  await page.getByLabel('Impacto').fill('4')
  await page.getByLabel('Esforço').fill('2')
  await page.getByRole('button', { name: 'Guardar estimativa' }).click()
  await expect(page.getByText('Estimativa guardada')).toBeVisible()

  await page.getByRole('button', { name: 'Aprovar' }).click()
  await expect(page.getByText('Aprovado').first()).toBeVisible()

  // Na matriz de priorização, o pedido aparece com a estimativa certa.
  await irPara(page, 'Priorização')
  await expect(page.getByTitle(`${titulo} — impacto 4, esforço 2`)).toBeVisible()
  await expect(page.getByRole('button', { name: new RegExp(titulo) })).toBeVisible()
})
