import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};



await run(()=>{const P=__pych;P.LA.on=0;P.G.on=true;const c=P.KO.c;P.LA.on=1;P.LA.x=c.x;P.LA.z=c.z+3;P.LA.yaw=0;P.LA.p=-.5});await p.waitForTimeout(1500);
const do_=()=>run(()=>{const P=__pych,L=P.LA,[k,D]=P.koNaj();if(!k)return 'brak';k.v=null;const a=Math.atan2(L.x-k.x,L.z-k.z);L.x=k.x+Math.sin(a)*.9;L.z=k.z+Math.cos(a)*.9;L.yaw=a;L.p=-.75;L.v=0;return [k.x,k.z,D].map(q=>q.toFixed(1)).join(' ')});
await shot('a.png');console.log(await do_());await p.waitForTimeout(500);await shot('b.png');
await run(()=>{const P=__pych;P.step=P.step;window.T_=P.KOA;P.koLap();P.KOA.ok=1});
const at=async(t,f)=>{await run(t=>{const P=__pych;P.G.on=false;let i=0;while(P.KOA.t>=0&&P.KOA.t<t&&i++<400){P.koKrok?.(1/60);P.KOA.h=1/60;P.draw(1/60)}},t);await p.screenshot({path:f,timeout:90000})};
await at(.27,'c.png');await at(.44,'d.png');await at(1.15,'e.png');await at(1.66,'f.png');await at(3,'x.png');console.log(await run(()=>__pych.KO.n+' '+document.getElementById('msg').textContent));await b.close();
