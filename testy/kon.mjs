import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};


await run(()=>__pych.startQuest(13));await p.waitForTimeout(500);console.log(await run(()=>{const P=__pych;P.G.v.set(0,0,0);P.wysiadz();return JSON.stringify([P.KO.c,P.LA.on,P.LA.x,P.LA.z,P.G.p.x,document.getElementById('goal').textContent])}));
console.log(await run(()=>{const P=__pych,L=P.LA,c=P.KO.c;let n=0;P.KD.KeyW=1;P.KD.ShiftLeft=1;let bl=0;for(;n<120*200&&Math.hypot(L.x-c.x,L.z-c.z)>c.r-2;n++){L.yaw=Math.atan2(-(c.x-L.x),-(c.z-L.z))+bl;const x=L.x,z=L.z;P.step(1/120);if(Math.hypot(L.x-x,L.z-z)<.004)bl=bl?0:1;else if(n%240===0)bl=0}P.KD.KeyW=P.KD.ShiftLeft=0;return 'doszedł po '+(n/120|0)+' s '+L.x.toFixed(0)+' '+L.z.toFixed(0)}));
await run(()=>{const P=__pych;P.LA.p=-.3;P.TG.w=5});await p.waitForTimeout(1500);await shot('a.png');
await run(()=>{const P=__pych,L=P.LA,k=P.KO.l.find(k=>k.ok);L.x=k.x+.55;L.z=k.z+.35;L.y=P.grunt(L.x,L.z);L.v=0;L.yaw=Math.atan2(-(k.x-L.x),-(k.z-L.z));L.p=-1.05;P.TG.x=L.x+4});await p.waitForTimeout(250);await shot('b.png');
await run(()=>{const P=__pych;P.koLap();P.KO.rk=.5;window.iv=setInterval(()=>{P.KO.rk=.5},10)});await p.waitForTimeout(500);await shot('c.png');await run(()=>clearInterval(iv));
console.log(await run(()=>{const P=__pych,L=P.LA;let pr=0;while(P.KO.n<5&&pr<60){pr++;const k=P.KO.l.find(k=>k.ok&&!k.v);if(k){L.x=k.x+.6;L.z=k.z;L.v=0;L.yaw=Math.PI/2;P.KO.rk=0;P.koLap()}for(let i=0;i<60;i++)P.step(1/120)}return 'próby '+pr+' koniki '+P.KO.n}));
console.log(await run(()=>{const P=__pych,g=P.G;P.LA.on=0;const o=[];for(const[x,z]of[[-80,62],[-58,2],[-82,90],[-62,24]]){let n=0,kl=0,T=0;for(let c=0;c<40;c++){g.p.set(x,0,z);g.v.set(0,0,0);P.FI.m='w';P.FI.pr=3;P.FI.st='splyw';P.FI.t=0;P.FI.x=x-1;P.FI.z=z-4;P.FI.gr=.4;P.FI.czek=1;P.FI.hold=1;P.KO.n=9;P.FI.ry=null;for(let i=0;i<120*40&&P.FI.st==='splyw';i++){P.key.p=(i%600)>480?1:0;P.step(1/120);T+=1/120}if(P.FI.st==='branie'){n++;if(P.FI.ry.id==='klen')kl++}}P.key.p=0;o.push([x,z,'brań',n,'kleni',kl,'min',(T/60).toFixed(0)].join(' '))}return o.join('\n')}));
await run(()=>{const P=__pych,g=P.G;g.p.set(-62,0,24);g.yaw=.2;g.v.set(0,0,0);P.FI.m='';P.fiStart('w');P.FI.pr=3;P.FI.hold=1;P.FI.st='splyw';P.FI.t=1;P.FI.x=-64;P.FI.z=17;P.FI.gr=.4;P.KO.n=5;P.key.p=0});await p.waitForTimeout(700);await shot('d.png');await b.close();
