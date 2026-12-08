import { defineConfig } from '@playwright/test'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../', import.meta.url))
const python = process.env.PYTHON ?? 'python'
const api = 'http://127.0.0.1:8100'
const web = 'http://127.0.0.1:5174'

export default defineConfig({
  testDir: './e2e',
  use: { baseURL: web, trace: 'retain-on-failure' },
  webServer: [
    { command: `"${python}" -m uvicorn reviewscope.api.main:app --host 127.0.0.1 --port 8100`, cwd: root, url: `${api}/api/health` },
    { command: 'npm run dev -- --host 127.0.0.1 --port 5174 --strictPort', url: web, env: { SENTIMENT_API_TARGET: api } },
  ],
})
