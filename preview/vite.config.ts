import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import fs from 'fs'
import path from 'path'

function previewApi() {
  return {
    name: 'preview-api',
    configureServer(server) {
      server.middlewares.use('/api/preview', (req, res, next) => {
        if (req.method === 'OPTIONS') {
          res.setHeader('Access-Control-Allow-Origin', '*')
          res.setHeader('Access-Control-Allow-Methods', 'POST')
          res.setHeader('Access-Control-Allow-Headers', 'Content-Type')
          res.statusCode = 204
          res.end()
          return
        }
        if (req.method !== 'POST') return next()

        let body = ''
        req.on('data', chunk => body += chunk)
        req.on('end', () => {
          try {
            const { code } = JSON.parse(body)
            const filePath = path.resolve(__dirname, 'src/components/Generated.tsx')
            fs.writeFileSync(filePath, code)
            res.setHeader('Access-Control-Allow-Origin', '*')
            res.setHeader('Content-Type', 'application/json')
            res.end(JSON.stringify({ ok: true }))
          } catch (e) {
            res.statusCode = 400
            res.end(JSON.stringify({ error: e.message }))
          }
        })
      })
    },
  }
}

export default defineConfig({
  plugins: [react(), tailwindcss(), previewApi()],
})
