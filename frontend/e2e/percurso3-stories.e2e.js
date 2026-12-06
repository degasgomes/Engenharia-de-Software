import { expect, test } from '@playwright/test'
import { CONTAS, codigoPedido, criarPedidoAprovado, criarSprint, entrar, irPara, unico } from './apoio.js'

test('Percurso 3: gerar uma User Story com IA, acrescentar critérios e pô-la num Sprint', async ({ page, request }) => {
  const titulo = unico('E2E agendar relatórios')
  const pedidoId = await criarPedidoAprovado(request, titulo)
  const sprint = await criarSprint(request)
  await entrar(page, CONTAS.gestor)

  await irPara(page, 'User Stories')
  await page.getByRole('combobox', { name: 'Pedido aprovado' }).selectOption({ label: `${codigoPedido(pedidoId)} ${titulo}` })
  await page.getByRole('button', { name: /Gerar esboço/ }).click()
  const aviso = page.getByRole('status')
  await expect(aviso).toContainText('A IA escreveu o esboço')
  const codigo = (await aviso.textContent()).match(/US-\d+/)[0]

  // Acrescenta mais um critério Dado/Quando/Então à story gerada.
  const story = page.locator('li.story', { hasText: codigo })
  await story.getByRole('button', { name: 'Editar' }).click()
  await story.getByRole('textbox', { name: 'Dado' }).fill('um agendamento semanal')
  await story.getByRole('textbox', { name: 'Quando' }).fill('chega a hora marcada')
  await story.getByRole('textbox', { name: 'Então' }).fill('o relatório é enviado por e-mail')
  await story.getByRole('button', { name: '+ Critério' }).click()
  await expect(story.getByText('o relatório é enviado por e-mail')).toBeVisible()

  // Passa a story para o Sprint (cumpre a Definition of Ready).
  await irPara(page, 'Backlog e Sprint')
  await page.getByLabel('Sprint', { exact: true }).selectOption({ label: `Sprint ${sprint.numero} — ${sprint.equipa_nome}` })
  await page.getByRole('button', { name: `Mover ${codigo} para o Sprint` }).click()
  await expect(page.getByRole('button', { name: `Retirar ${codigo} do Sprint` })).toBeVisible()
})
