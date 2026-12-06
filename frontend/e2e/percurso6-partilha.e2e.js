import { expect, test } from '@playwright/test'
import { CONTAS, entrar, irPara } from './apoio.js'

test('Percurso 6: o Gestor partilha a Visão Executiva do roadmap e revoga o link', async ({ page, browser }) => {
  await entrar(page, CONTAS.gestor)
  await irPara(page, 'Roadmap')
  await page.getByRole('button', { name: 'Visão Executiva' }).click()
  const criado = page.waitForResponse((r) => r.url().endsWith('/roadmap/partilhas') && r.request().method() === 'POST')
  await page.getByRole('button', { name: 'Gerar link de partilha' }).click()
  const { token } = await (await criado).json()
  const link = new URL(`/partilha/${token}`, page.url()).href
  const linha = page.locator('div.linha-formulario', { has: page.locator(`input[value="${link}"]`) })
  await expect(linha).toBeVisible()

  // Quem recebe o link não tem conta: vê o roadmap, só de leitura.
  const visitante = await (await browser.newContext()).newPage()
  await visitante.goto(link)
  await expect(visitante.getByText('Vista só de leitura, partilhada pela equipa de produto')).toBeVisible()
  await expect(visitante.getByText('v1.1').first()).toBeVisible()
  await expect(visitante.getByRole('button', { name: /Publicar|Gerar|Sair/ })).toHaveCount(0)

  // Revogar corta o acesso de imediato.
  await linha.getByRole('button', { name: 'Revogar' }).click()
  await expect(linha).toHaveCount(0)
  await visitante.reload()
  await expect(visitante.getByText('Este link não existe ou foi revogado.')).toBeVisible()
})
