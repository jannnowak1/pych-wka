import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};


console.log(await run(()=>{const P=__pych;const g=P.gSit,k=P.kSit;return JSON.stringify([g.length,k.length,P.oyst.map(o=>o.visible),P.herons.length])}));
await run(()=>{const P=__pych,q=P.gSit[0].position,L=P.LA;P.reset();P.G.on=true;let b=null;for(let a=0;a<6.28&&!b;a+=.3){const x=q.x+Math.sin(a)*17,z=q.z+Math.cos(a)*17,y=P.grunt(x,z);if(y>-.6)b=[x,z,y]}window.B0=b;if(!b){return}Object.assign(L,{on:1,x:b[0],z:b[1],y:b[2],yaw:Math.atan2(-(q.x-b[0]),-(q.z-b[1])),p:0})});console.log(await run(()=>JSON.stringify(window.B0)));
await p.waitForTimeout(500);await shot('a.png');console.log('przed',await run(()=>__pych.PX.length));
await run(()=>{__pych.KD.KeyW=1});await p.waitForTimeout(5200);await run(()=>{__pych.KD.KeyW=0});await shot('b.png');console.log('po',await run(()=>JSON.stringify([__pych.PX.map(p=>p.rod+' '+p.t.toFixed(1)+' y'+p.y.toFixed(1)),__pych.gSit.map(g=>g.off|0)])));
await run(()=>{const P=__pych;P.LA.on=0;const h=P.herons[0][0].position;P.G.p.set(h.x+14,0,h.z);P.G.yaw=Math.PI/2;P.MO.on=0;P.tick(.01);P.zerwij('h',h.x,h.y,h.z,0,[h.x+14,h.z-4],null);for(let i=0;i<3;i++)P.zerwij('k',h.x+4,h.y,h.z-3+i*2,0,[h.x+14,h.z],null)});await p.waitForTimeout(1500);await shot('c.png');await p.waitForTimeout(1200);await shot('d.png');await b.close();
