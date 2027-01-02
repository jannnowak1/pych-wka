import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const VW=process.argv[2]==='pion'?{width:390,height:780}:{width:844,height:390};const cx=await b.newContext({viewport:VW,deviceScaleFactor:3,isMobile:true,hasTouch:true});const p=await cx.newPage(); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('png') ? 'image/png' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
const T0=Date.now();await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.waitForFunction(()=>!document.getElementById('go').disabled,null,{timeout:120000});console.log('start po',Date.now()-T0,'ms');await p.screenshot({path:'m0.png'});await p.tap('#go');



const cdp=await cx.newCDPSession(p),W=VW.width,H=VW.height,tp=(type,pts)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y,id])=>({x,y,id}))});
const st=()=>p.evaluate(()=>{const P=__pych,L=P.LA;return [L.x,L.z,L.yaw,L.v,P.GA.m,P.GA.bieg,L.p].map(v=>+v.toFixed(2))});
const vis=()=>p.evaluate(()=>[...document.querySelectorAll('button,#gal')].filter(e=>e.offsetParent!==null||getComputedStyle(e).position==='fixed'&&e.getClientRects().length).map(e=>{const r=e.getBoundingClientRect();return (e.textContent||e.id)+'@'+[r.left,r.top,r.right,r.bottom].map(v=>v|0)}).join(' | '));
// czas gry niezależny od szybkości rysowania
const krok=n=>p.evaluate(n=>{for(let i=0;i<n;i++)__pych.step(1/60);__pych.draw(1/60)},n);
const sta=()=>p.evaluate(()=>{const P=__pych;for(let i=0;i<30;i++)P.step(1/60);P.draw(1/60);P.draw(1/60);return 'LA '+P.LA.on+' KT '+P.KT.t+' | '+document.getElementById('tip').innerText.replace(/\n+/g,' / ')});
await p.waitForTimeout(1500);console.log('START',await sta());console.log(await vis());await p.screenshot({path:'a.png',timeout:90000});
await p.tap('#ta');await p.waitForTimeout(800);console.log('PO WEJSCIU',await sta());console.log(await vis());await p.screenshot({path:'b.png',timeout:90000});
await p.locator('#mrow button',{hasText:'Odcumuj'}).tap();await p.waitForTimeout(3000);console.log('PO ODCUMOWANIU',await sta());
await p.evaluate(()=>{const P=__pych;P.G.p.set(-20,0,110);P.G.yaw=0;P.step(1/60);P.draw(1/60)});await p.waitForTimeout(800);await p.locator('#mrow button',{hasText:'Kotwica'}).tap();await p.evaluate(()=>{for(let i=0;i<1500;i++)__pych.step(1/60)});await p.waitForTimeout(1000);console.log('KOTWICA',await sta());await p.locator('#mrow button',{hasText:'Wyciągnij'}).tap();await p.evaluate(()=>{for(let i=0;i<200;i++)__pych.step(1/60)});await p.waitForTimeout(1000);console.log('WYBIERANIE',await sta());await p.screenshot({path:'c.png',timeout:90000});await b.close();
