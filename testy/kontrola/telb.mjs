import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const VW=process.argv[2]==='pion'?{width:390,height:780}:{width:844,height:390};const cx=await b.newContext({viewport:VW,deviceScaleFactor:3,isMobile:true,hasTouch:true});const p=await cx.newPage(); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { window.wLodzi_ = 1; try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('png') ? 'image/png' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
const T0=Date.now();await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.waitForFunction(()=>!document.getElementById('go').disabled,null,{timeout:120000});console.log('start po',Date.now()-T0,'ms');await p.screenshot({path:'m0.png'});await p.tap('#go');



const cdp=await cx.newCDPSession(p),W=VW.width,H=VW.height,tp=(type,pts)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y,id])=>({x,y,id}))});
const st=()=>p.evaluate(()=>{const P=__pych,L=P.LA;return [L.x,L.z,L.yaw,L.v,P.GA.m,P.GA.bieg,L.p].map(v=>+v.toFixed(2))});
const vis=()=>p.evaluate(()=>[...document.querySelectorAll('button,#gal')].filter(e=>e.offsetParent!==null||getComputedStyle(e).position==='fixed'&&e.getClientRects().length).map(e=>{const r=e.getBoundingClientRect();return (e.textContent||e.id)+'@'+[r.left,r.top,r.right,r.bottom].map(v=>v|0)}).join(' | '));
// czas gry niezależny od szybkości rysowania
const krok=n=>p.evaluate(n=>{for(let i=0;i<n;i++)__pych.step(1/60);__pych.draw(1/60)},n);
await p.evaluate(()=>{window.auto_=1;__pych.key});console.log('LODZ',await vis());
await p.evaluate(()=>{const P=__pych;P.key.p=0;P.startQuest(13);});await p.waitForTimeout(1500);
await p.evaluate(()=>{const P=__pych;P.key.l=1;P.wysE?P.wysE():dispatchEvent(new KeyboardEvent('keydown',{code:'KeyE'}))});await p.waitForTimeout(2500);
console.log('BRZEG on',await p.evaluate(()=>__pych.LA.on+' key.l '+__pych.key.l),await vis());await p.screenshot({path:'m1.png',timeout:90000});
await p.evaluate(()=>{const L=__pych.LA;L.x=-165;L.z=-32;L.yaw=0;L.v=0;L.p=0});
const g=await p.evaluate(()=>{const r=document.getElementById('gal').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]});
let a=await st();await tp('touchStart',[[g[0],g[1],1]]);await tp('touchMove',[[g[0],g[1]-60,1]]);await krok(60);let b2=await st();console.log('przod (z maleje)',a,b2);
await tp('touchMove',[[g[0]+60,g[1],1]]);await krok(30);a=await st();await krok(30);console.log('bok w prawo (x rosnie)',a,await st());
await tp('touchMove',[[g[0],g[1]-20,1]]);await krok(60);console.log('lekko: predkosc',(await st())[3]);
a=await st();await tp('touchStart',[[g[0],g[1]-60,1],[W*.7,H*.4,2]]);await tp('touchMove',[[g[0],g[1]-60,1],[W*.7+60,H*.4,2]]);await krok(20);console.log('dwa palce: yaw maleje i dalej idzie',a,await st());await p.screenshot({path:'m2.png',timeout:90000});
await tp('touchEnd',[]);await p.evaluate(g=>{const c=document.getElementById('c');c.setPointerCapture=()=>{};const e=(t,id,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:id,clientX:x,clientY:y}));e('pointerdown',7,g[0],g[1]);e('pointermove',7,g[0],g[1]-60);e('pointerdown',8,600,100);e('pointermove',8,620,100);e('pointerup',8,620,100)},g);await krok(40);console.log('po puszczeniu prawego idzie',(await st())[3]);await p.evaluate(()=>document.getElementById('c').dispatchEvent(new PointerEvent('pointerup',{pointerId:7})));
await krok(60);console.log('stop',(await st())[3],(await st())[4]);
await p.tap('#tbi');await tp('touchStart',[[g[0],g[1],1]]);await tp('touchMove',[[g[0],g[1]-60,1]]);await krok(40);console.log('bieg',(await st())[3],(await st())[5]);await tp('touchEnd',[]);await krok(40);console.log('bieg po puszczeniu',await st());
await p.evaluate(()=>{const L=__pych.LA,G=__pych.G;L.x=G.p.x+3;L.z=G.p.z});await p.waitForTimeout(1500);await p.tap('#ta');await p.waitForTimeout(1500);console.log('W LODZI on',await p.evaluate(()=>__pych.LA.on),await vis());await p.screenshot({path:'m3.png',timeout:90000});await b.close();