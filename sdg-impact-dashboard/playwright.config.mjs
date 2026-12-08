import { mkdtempSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import process from 'node:process'
import { defineConfig } from '@playwright/test'

const backend = 'http://127.0.0.1:18000'
const frontend = 'http://127.0.0.1:15173'
const database = process.env.E2E_DATABASE_URL ||
  `sqlite:///${join(mkdtempSync(join(tmpdir(), 'sdg-e2e-')), 'db.sqlite3').replaceAll('\\', '/')}`
const python = process.env.E2E_PYTHON || 'python'
const shellPython = `"${python}"`

export default defineConfig({
  testDir: './e2e',
  timeout: 90000,
  expect: { timeout: 15000 },
  use: {
    baseURL: frontend,
    channel: process.env.E2E_BROWSER_CHANNEL,
    trace: 'retain-on-failure',
  },
  webServer: [
    {
      command: `${shellPython} manage.py migrate --noinput && ${shellPython} manage.py createsuperuser --noinput && ${shellPython} manage.py runserver 127.0.0.1:18000 --noreload`,
      cwd: '../backend',
      url: `${backend}/health/`,
      env: {
        RENDER: 'false',
        DATABASE_URL: database,
        SECRET_KEY: 'isolated-browser-tests-only-do-not-use-in-production',
        DEBUG: 'true',
        ALLOWED_HOSTS: 'localhost,127.0.0.1',
        CORS_ALLOWED_ORIGINS: frontend,
        PYTHONDONTWRITEBYTECODE: '1',
        DJANGO_SUPERUSER_USERNAME: 'e2e-admin',
        DJANGO_SUPERUSER_EMAIL: 'admin@example.test',
        DJANGO_SUPERUSER_PASSWORD: 'Isolated-e2e-Admin!27',
      },
      timeout: 120000,
    },
    {
      command: 'npm run dev -- --host 127.0.0.1 --port 15173 --strictPort',
      url: frontend,
      env: { VITE_API_BASE_URL: '/api', VITE_DEV_API_TARGET: backend },
    },
  ],
})
