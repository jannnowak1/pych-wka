import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });

const L=[['ostroga',-71,26,-1.95],['zatoka',-92,-34,1.9],['środek na port',-10,10,1.5]];
await p.evaluate(()=>{__pych.qual=1});
for(const [n,x,z,y] of L)console.log(n,await p.evaluate(async([x,z,y])=>{const{G,R,draw}=__pych;G.on=true;G.p.set(x,0,z);G.v.set(0,0,0);G.w=0;G.yaw=y;R.info.autoReset=false;for(let i=0;i<3;i++)draw(1/60);R.info.reset();const gl=R.getContext(),px=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);const t=performance.now();for(let i=0;i<4;i++){draw(1/60)}gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);const d=(performance.now()-t)/4,r=R.info.render;return `${d|0} ms/klatkę (procesor), trójkątów ${(r.triangles/4/1e3)|0} tys., rysowań ${r.calls/4|0}`},[x,z,y]));
await b.close();