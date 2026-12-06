import { expect, test } from '@playwright/test'
import { CONTAS, entrar, irPara, unico } from './apoio.js'

test('Percurso 1: o cliente entra, submete um pedido e vota', async ({ page }) => {
  const titulo = unico('E2E exportar PDF')
  await entrar(page, CONTAS.cliente)

  await page.getByRole('button', { name: '+ Novo pedido' }).click()
  await page.getByLabel('Título').fill(titulo)
  await page.getByLabel('Descrição').fill('Preciso de exportar os relatórios em PDF.')
  await page.getByLabel('Etiquetas').fill('e2e, pdf')
  await page.getByRole('button', { name: 'Submeter' }).click()

  await expect(page.getByText('Pedido submetido com sucesso.')).toBeVisible()
  await expect(page.getByRole('heading', { name: titulo })).toBeVisible()
  await expect(page.getByText('#e2e')).toBeVisible()
  await expect(page.getByText('Em Triagem').first()).toBeVisible()

  // Um pedido novo não tem votos; ao votar, o contador sobe e o botão fica marcado.
  await page.getByRole('button', { name: '▲ 0' }).click()
  const votado = page.getByRole('button', { name: '▲ 1' })
  await expect(votado).toHaveAttribute('aria-pressed', 'true')

  // Aparece na lista, com o voto.
  await irPara(page, 'Pedidos')
  await page.getByLabel('Pesquisar pedidos').fill(titulo)
  await page.getByLabel('Pesquisar pedidos').press('Enter')
  await expect(page.getByRole('link', { name: titulo })).toBeVisible()
})
