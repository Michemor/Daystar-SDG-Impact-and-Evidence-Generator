import { expect, test } from '@playwright/test'

test('an older API response shows a visible startup error', async ({ page }) => {
  await page.route('**/api/analytics/overall/', route => route.fulfill({
    json: { total_projects: 0, total_publications: 0 },
  }))
  await page.goto('/')
  await expect(page.getByRole('alert')).toContainText('its dashboard data format is outdated')
  await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible()
})

test('overview shows statistics when the recent publications request fails', async ({ page }) => {
  await page.route('**/api/publications/?view=recent', route => route.fulfill({
    status: 503,
    json: { detail: 'Publications are temporarily unavailable.' },
  }))
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'Top SDGs by publications' })).toBeVisible()
  await expect(page.getByRole('alert')).toContainText('Recent publications could not be loaded.')
})

test('guest browsing, sign-up, moderation and downloads', async ({ page, browser }) => {
  const title = 'Clean water browser test project'
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'SDG Impact Dashboard', exact: true })).toBeVisible()
  await page.goto('/reports')
  await expect(page.getByRole('link', { name: 'Sign in to export reports' })).toBeVisible()
  await page.getByRole('button', { name: 'Add New Entry' }).click()
  await expect(page).toHaveURL(/\/login$/)
  await page.getByRole('link', { name: 'Create an account' }).click()
  await page.getByLabel('Username', { exact: true }).fill('browser-contributor')
  await page.getByLabel('Password', { exact: true }).fill('Octopus!Harbor-Riddle27')
  await page.getByRole('button', { name: 'Create account' }).click()
  await expect(page).toHaveURL(/\/add-entry$/)
  await page.locator('#title').fill(title)
  await page.locator('#description').fill('Clean water and sanitation for a rural community.')
  await page.locator('#lead_author_username').fill('Test Author')
  await page.locator('#lead_author_email').fill('author@example.test')
  await page.locator('form button[type="submit"]').click()
  await page.getByRole('button', { name: 'Yes, I Agree' }).click()
  await page.getByRole('button', { name: 'Submit Activity' }).click()
  await expect(page.getByText('Entry submitted for staff review.')).toBeVisible()

  await page.goto('/projects')
  await expect(page.getByText('No published records match these filters.')).toBeVisible()

  const staff = await browser.newPage()
  try {
    await staff.goto('http://127.0.0.1:18000/admin/')
    await staff.locator('#id_username').fill('e2e-admin')
    await staff.locator('#id_password').fill('Isolated-e2e-Admin!27')
    await staff.getByRole('button', { name: 'Log in' }).click()
    await staff.getByRole('link', { name: 'Entry submissions' }).click()
    await staff.locator('[name="_selected_action"]').check()
    await staff.locator('[name="action"]').selectOption('approve')
    await staff.getByRole('button', { name: 'Go' }).click()
    await expect(staff.getByText('Published 1 submissions.')).toBeVisible()
  } finally {
    await staff.close()
  }

  await page.reload()
  await page.getByRole('button', { name: title }).click()
  await expect(page.getByText('Clean water and sanitation for a rural community.')).toBeVisible()
  await page.goto('/reports')
  for (const format of ['CSV', 'PDF']) {
    const downloadPromise = page.waitForEvent('download')
    await page.getByRole('button', { name: `Export ${format}` }).click()
    const download = await downloadPromise
    expect(download.suggestedFilename()).toMatch(new RegExp(`\\.${format.toLowerCase()}$`))
  }
})

test('dashboard navigation fits phone, tablet and desktop widths', async ({ page }) => {
  for (const width of [320, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 800 })
    await page.goto('/')
    await expect(page.getByRole('heading', { name: 'Top SDGs by publications' })).toBeVisible()
    const navigation = page.getByRole('navigation', { name: 'Dashboard' })
    if (width < 1024) {
      await expect(navigation).toBeHidden()
      await page.getByRole('button', { name: 'Toggle sidebar', exact: true }).click()
    }
    await expect(navigation).toBeVisible()
    await expect(page.getByRole('button', { name: 'Add New Entry' })).toBeInViewport()
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
    await navigation.getByRole('button', { name: 'Projects and Publications' }).click()
    await expect(page.getByRole('heading', { name: 'Projects and Publications' })).toBeVisible()
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
  }
})
