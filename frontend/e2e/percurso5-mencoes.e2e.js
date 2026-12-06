import { expect, test } from '@playwright/test'
import { CONTAS, criarPedido, entrar, irPara, paginaDe, unico } from './apoio.js'

test('Percurso 5: comentário com @menção e notificação ao mencionado', async ({ page, request, browser }) => {
  const titulo = unico('E2E notificações push')
  const id = await criarPedido(request, titulo, CONTAS.gestor)
  await entrar(page, CONTAS.gestor)
  await page.goto(`/pedidos/${id}`)

  await page.getByRole('tab', { name: 'Discussão' }).click()
  await page.getByRole('button', { name: 'Mencionar Sofia Cliente' }).click()
  await page.getByLabel('Novo comentário').press('End')
  await page.getByLabel('Novo comentário').pressSequentially('consegues rever este pedido?')
  await page.getByRole('button', { name: 'Comentar' }).click()

  const comentario = page.locator('.comentarios li', { hasText: 'consegues rever este pedido?' })
  await expect(comentario).toBeVisible()
  await expect(comentario.locator('.mencao')).toHaveText('@sofia')

  // A Sofia vê a notificação com a menção e chega ao pedido.
  const sofia = await paginaDe(browser, CONTAS.cliente)
  await irPara(sofia, /Notificações/)
  const aviso = sofia.locator('.notificacao', { hasText: `Tiago Gestor mencionou-te num comentário do pedido "${titulo}".` })
  await expect(aviso).toBeVisible()
  await aviso.getByRole('link', { name: 'Ver pedido' }).click()
  await sofia.getByRole('tab', { name: 'Discussão' }).click()
  await expect(sofia.getByText('consegues rever este pedido?')).toBeVisible()
  await sofia.context().close()
})
