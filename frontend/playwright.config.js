import {defineConfig} from '@playwright/test'
import {fileURLToPath} from 'node:url'
const root = fileURLToPath(new URL('../',import.meta.url))
const windows = process.platform === 'win32'
export default defineConfig({
  testDir:'./tests', workers:1, reporter:'list',
  use:{baseURL:'http://127.0.0.1:5173', channel: windows ? 'msedge' : undefined},
  projects:[
    {name:'desktop',use:{viewport:{width:1366,height:900}}},
    {name:'mobile',use:{viewport:{width:390,height:844},hasTouch:true}},
  ],
  webServer:[
    {command:(windows ? '.venv\\Scripts\\python.exe' : '.venv/bin/python')+' -m frontend.demo_api',cwd:root,url:'http://127.0.0.1:8000/api/v1/health',reuseExistingServer:false},
    {command:'npm run dev -- --mode demo',url:'http://127.0.0.1:5173',reuseExistingServer:false},
  ],
})
