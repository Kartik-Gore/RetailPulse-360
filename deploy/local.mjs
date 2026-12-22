import { createServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { execFile } from 'node:child_process';
import { join, extname } from 'node:path';
import metrics from '../api/metrics.js';

process.chdir(fileURLToPath(new URL('../', import.meta.url)));
try {
  process.loadEnvFile('.env.local');
} catch (error) {
  if (error.code !== 'ENOENT') throw error;
}
if (!process.env.SUPABASE_URL || !process.env.SUPABASE_PUBLISHABLE_KEY?.startsWith('sb_publishable_')) {
  throw Error('Configure .env.local using the instructions in deploy/README.md');
}
const dir = '.prep/local-site';
process.env.RETAILPULSE_OUTPUT = dir;
const { publicFiles } = await import('./build.mjs');
const routes = new Map([...publicFiles, 'index.html','powerbi/Dashboard.html','metrics.js']
  .map(file => ['/'+file, file]));
routes.set('/', 'index.html');
const types = {'.js':'text/javascript', '.html':'text/html; charset=utf-8', '.png':'image/png',
  '.xlsx':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'};
const server = createServer(async (req,res) => {
  res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Cache-Control','no-store');
  if (req.headers.host !== '127.0.0.1:'+server.address().port) return res.writeHead(403).end();
  if (req.method !== 'GET') return res.writeHead(405).end();
  const path = req.url.split('?')[0];
  if (path === '/api/metrics') {
    return metrics(req,{
      setHeader: (k,v) => { if (k.toLowerCase() !== 'cache-control') res.setHeader(k,v); },
      status(code) { res.statusCode=code; return this; },
      json(data) { res.setHeader('Content-Type','application/json'); res.end(JSON.stringify(data)); }
    });
  }
  const file = routes.get(path);
  if (!file) return res.writeHead(404).end();
  try {
    const bytes = readFileSync(join(dir,file));
    res.setHeader('Content-Type',types[extname(file)] || 'application/octet-stream');
    res.end(bytes);
  } catch { res.writeHead(500).end(); }
});
server.listen(0,'127.0.0.1',()=>{
  const url = 'http://127.0.0.1:'+server.address().port+'/';
  console.log('RetailPulse 360  '+url+'   Press Ctrl+C to stop.');
  if (process.argv.includes('--open') && process.platform === 'win32')
    execFile('rundll32.exe',['url.dll,FileProtocolHandler',url],err=>{if(err) console.log('Open the URL above in your browser.');});
});
