import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};


const S=(n)=>run(n=>{const P=__pych;for(let i=0;i<n*120;i++)if(P.G.on)P.step(1/120)},n);
await run(()=>{__pych.startQuest(11)});
console.log('dab',await run(()=>{const P=__pych,I=P.INT,g=P.G;let b=null;for(let r=5;r<16&&!b;r++)for(let a=0;a<6.3;a+=.3){const x=I.x+Math.sin(a)*r,z=I.z+Math.cos(a)*r;if(P.depth(x,z)>.5){b=[x,z,r];break}}g.p.set(b[0],0,b[1]);g.v.set(0,0,0);P.wysiadz();return JSON.stringify([b,P.LA.on,I.x,I.z])}));
await run(()=>{const P=__pych,I=P.INT,L=P.LA;L.x=I.x+1;L.z=I.z+1;P.fiKey;});await S(.5);await run(()=>__pych.intE());await S(16);await run(()=>__pych.intE());await S(9);console.log(await run(()=>{const P=__pych;const k=P.INT.kop;const e=P.INT.et;P.LA.x=P.G.p.x+2;P.LA.z=P.G.p.z;P.wysiadz();return JSON.stringify([k,e,P.LA.on,document.getElementById('msg').textContent])}));
await run(()=>{const P=__pych;P.G.p.set(P.FAR.x-6,0,P.FAR.z);});await S(.3);console.log(await run(()=>document.getElementById('h').textContent+' | '+document.getElementById('lead').textContent));
await run(()=>{__pych.startQuest(12)});for(let i=0;i<2;i++){console.log(await run(()=>{const P=__pych,I=P.INT,L=P.LA,g=P.G;if(!L.on){Object.assign(L,{on:1,y:0})}L.x=I.x+1;L.z=I.z;const r=P.intE();L.x=g.p.x+2;L.z=g.p.z;P.wysiadz();return JSON.stringify([r,L.wl,I.zost,L.on,I.but,I.x,I.z])}))}
await S(.3);await run(()=>{const P=__pych;P.G.p.set(P.FAR.x-6,0,P.FAR.z);});await S(.3);console.log(await run(()=>document.getElementById('h').textContent+' | '+document.getElementById('lead').textContent));await b.close();
