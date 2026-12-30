import {build} from 'vite'

const mode = process.env.OSAKARD_MODE
const origin = process.env.VITE_API_ORIGIN || ''
if (!['catalog', 'demo'].includes(mode) || !/^https:\/\/[a-z0-9-]+(?:\.[a-z0-9-]+)+$/.test(origin)) {
  throw new Error('Set OSAKARD_MODE and one HTTPS API origin before building')
}
await build({mode: mode === 'demo' ? 'demo' : 'production'})
