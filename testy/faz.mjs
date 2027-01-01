import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({timeout:90000,path:f,timeout:90000})};


await run(()=>{const s=document.createElement('style');s.textContent='body>*:not(canvas){visibility:hidden!important}';document.head.append(s);const P=__pych;let b=null;for(let x=-60;x<80&&!b;x+=3)for(let z=-20;z<90;z+=3){let ok=1;for(const[a,c]of[[0,0],[4,0],[-4,0],[0,4],[0,-4],[0,-9]])if(Math.abs(P.depth(x+a,z+c)-1.5)>.35)ok=0;if(ok&&!b)b=[x,z]}window.MB=b;const g=P.G;g.on=true;g.p.set(b[0],0,b[1]);g.yaw=0;g.v.set(0,0,0)});
const ust=s=>run(s=>{const P=__pych,g=P.G;g.on=false;g.p.set(MB[0],0,MB[1]);g.yaw=0;g.v.set(0,0,0);g.w=0;g.side=s;g.st='idle'},s);
let n=0;const N='abcdefghijkl';for(const s of [1,-1]){await ust(s);await run(()=>{for(let i=0;i<9;i++)__pych.draw(.08)});await p.screenshot({timeout:90000,path:'f'+N[n++]+'.png'});await run(()=>{__pych.G.on=true;__pych.key.p=1;__pych.G.on=false});for(const k of [14,20,24,24,26]){const r=await run(k=>{const P=__pych;P.G.on=true;P.key.p=1;for(let i=0;i<k/4;i++){for(let j=0;j<8;j++)P.step(1/120);P.draw(1/15)}P.G.on=false;return P.G.st+' '+P.G.side+' '+JSON.stringify(P.kat)},k);console.log(N[n],r);await p.screenshot({timeout:90000,path:'f'+N[n++]+'.png'})}await run(()=>{__pych.key.p=0})}
await b.close();
