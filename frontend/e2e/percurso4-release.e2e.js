import { expect, test } from '@playwright/test'
import { CONTAS, codigoPedido, criarPedidoAprovado, criarRelease, entrar, irPara, paginaDe, unico } from './apoio.js'

test('Percurso 4: associar o pedido a uma Release e publicá-la; o cliente vê a notificação', async ({ page, request, browser }) => {
  const titulo = unico('E2E exportar Excel')
  const nomeRelease = unico('v9')
  const pedidoId = await criarPedidoAprovado(request, titulo)
  await criarRelease(request, nomeRelease)
  await entrar(page, CONTAS.gestor)

  await irPara(page, 'Roadmap')
  await page
    .getByRole('combobox', { name: `Pedido aprovado para a ${nomeRelease}` })
    .selectOption({ label: `${codigoPedido(pedidoId)} ${titulo}` })
  await page.getByRole('button', { name: 'Associar' }).last().click()

  const secao = page.locator('section.cartao', { hasText: nomeRelease }).last()
  await expect(secao.getByText('Planeado')).toBeVisible()
  await secao.getByRole('button', { name: 'Publicar release' }).click()
  await secao.getByRole('button', { name: 'Confirmar publicação' }).click()
  await expect(secao.getByText('Publicada').first()).toBeVisible()
  await expect(secao.getByText('Lançado')).toBeVisible()

  // O cliente, que submeteu o pedido, é avisado na aplicação.
  const cliente = await paginaDe(browser, CONTAS.cliente)
  await irPara(cliente, /Notificações/)
  await expect(cliente.getByText(`O pedido "${titulo}" foi planeado para a release ${nomeRelease}.`)).toBeVisible()
  await expect(cliente.getByText(`O pedido "${titulo}" foi lançado na release ${nomeRelease}.`)).toBeVisible()
  await cliente.context().close()
})
