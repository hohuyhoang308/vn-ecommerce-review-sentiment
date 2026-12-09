import { expect, test } from '@playwright/test'
import { readFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

const sample = fileURLToPath(new URL('../../data/samples/reviews_sample.csv', import.meta.url))

test('predicts positive and negative reviews and clears stale results', async ({ page }) => {
  await page.goto('/')
  const submit = page.getByRole('button', { name: 'Phân tích đánh giá' })
  await submit.click()
  await expect(page.getByRole('alert')).toHaveText('Cần nhập nội dung đánh giá.')
  await page.getByRole('button', { name: 'Khen sản phẩm' }).click()
  await submit.click()
  await expect(page.getByText('Phản hồi tích cực', { exact: true })).toBeVisible()
  await page.getByRole('button', { name: 'Phàn nàn' }).click()
  await expect(page.getByText('Phản hồi tích cực', { exact: true })).toBeHidden()
  await submit.click()
  await expect(page.getByText('Phản hồi tiêu cực', { exact: true })).toBeVisible()
})

test('analyzes a sample, filters bad rows and downloads all results', async ({ page }) => {
  await page.goto('/#csv')
  const example = page.waitForEvent('download')
  await page.getByRole('link', { name: 'Tải CSV mẫu' }).click()
  expect((await example).suggestedFilename()).toBe('reviews_sample.csv')
  const input = page.locator('#review-file')
  await input.setInputFiles({ name: 'bad.csv', mimeType: 'text/csv', buffer: Buffer.from('bad\nfoo') })
  const submit = page.getByRole('button', { name: 'Phân tích CSV' })
  await submit.click()
  await expect(page.getByRole('alert')).toContainText('CSV phải có cột text')
  await input.setInputFiles(sample)
  await submit.click()
  await expect(page.getByRole('row')).toHaveCount(6)
  await page.getByLabel('Hiển thị').selectOption('error')
  await expect(page.getByRole('row')).toHaveCount(2)
  await expect(page.getByRole('row').last()).toContainText('A04')
  const output = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Tải CSV kết quả' }).click()
  const file = await output
  expect(file.suggestedFilename()).toBe('sentiment_results.csv')
  const contents = await readFile(await file.path(), 'utf8')
  expect(contents).toContain('predicted_label,status,error_reason')
  expect(contents).toContain('A01')
  expect(contents).toContain('A05')
  await page.getByRole('button', { name: 'Gỡ tệp' }).click()
  await expect(page.getByRole('table')).toBeHidden()
})

test('renders the demo metrics and navigates on a narrow screen', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 })
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/')
  await page.getByRole('link', { name: 'Đánh giá mô hình' }).click()
  await expect(page).toHaveURL(/#mo-hinh$/)
  await expect(page.getByRole('heading', { name: 'Ma trận nhầm lẫn' })).toBeVisible()
  await expect(page.getByText('shopee-vn-demo-v3', { exact: true })).toBeVisible()
  await expect(page.getByText('0,9422', { exact: true }).first()).toBeVisible()
  await expect(page.getByRole('cell', { name: '1.253', exact: true })).toBeVisible()
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(375)
  await page.goBack()
  await expect(page.getByRole('heading', { name: 'Nội dung đánh giá' })).toBeVisible()
})

test('recovers from an API connection error', async ({ page }) => {
  await page.route('**/api/health', (route) => route.fulfill({ status: 503 }))
  await page.goto('/')
  await expect(page.getByText('Chưa kết nối mô hình')).toBeVisible()
  await expect(page.getByRole('button', { name: 'Phân tích đánh giá' })).toBeDisabled()
  await page.unroute('**/api/health')
  await page.getByRole('button', { name: 'Thử lại' }).click()
  await expect(page.getByText('Mô hình sẵn sàng')).toBeVisible()
  await expect(page.getByRole('button', { name: 'Phân tích đánh giá' })).toBeEnabled()
})

test('exports the analyzed CSV snapshot even if the API stops responding', async ({ page }) => {
  await page.goto('/#csv')
  await page.locator('#review-file').setInputFiles({
    name: 'unicode.csv', mimeType: 'text/csv', buffer: Buffer.from('review_id,text\n@01,"=Hàng, ghi ""đúng""\nnhưng giao muộn"\n@02,\n'),
  })
  await page.getByRole('button', { name: 'Phân tích CSV' }).click()
  await expect(page.getByRole('row', { name: /@02/ })).toContainText('Cần nhập')
  await page.route('**/api/predict/batch*', (route) => route.abort())
  const downloaded = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Tải CSV kết quả' }).click()
  const contents = await readFile(await (await downloaded).path(), 'utf8')
  expect(contents).toMatch(/^\uFEFFreview_id,text,predicted_label,status,error_reason\r\n/)
  expect(contents).toContain("'@01,\"'=Hàng, ghi \"\"đúng\"\"\nnhưng giao muộn\"")
  expect(contents).toContain("'@02,,,error,")
})

test('rejects dropping multiple CSVs and lets the user recover', async ({ page }) => {
  await page.goto('/#csv')
  const dataTransfer = await page.evaluateHandle(() => {
    const files = new DataTransfer()
    for (const name of ['one.csv', 'two.csv']) files.items.add(new File(['text\nGiao nhanh'], name, { type: 'text/csv' }))
    return files
  })
  await page.getByRole('button', { name: /kéo tệp vào đây/ }).dispatchEvent('drop', { dataTransfer })
  await expect(page.getByRole('alert')).toContainText('một tệp CSV mỗi lần')
  const analyze = page.getByRole('button', { name: 'Phân tích CSV' })
  await expect(analyze).toBeDisabled()
  await page.locator('#review-file').setInputFiles(sample)
  await analyze.click()
  await expect(page.getByRole('row')).toHaveCount(6)
})

test('retries evaluation independently when the model has already loaded', async ({ page }) => {
  await page.route('**/api/evaluation', (route) => route.fulfill({ status: 404, json: { detail: 'Chưa có kết quả kiểm thử.' } }))
  await page.goto('/#mo-hinh')
  await expect(page.getByText('Mô hình sẵn sàng')).toBeVisible()
  await expect(page.getByRole('alert')).toContainText('Chưa có kết quả kiểm thử')
  await page.unroute('**/api/evaluation')
  await page.getByRole('button', { name: 'Tải lại kết quả kiểm thử' }).click()
  await expect(page.getByRole('heading', { name: 'Ma trận nhầm lẫn' })).toBeVisible()
})
