import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};


await run(()=>{const s=document.createElement('style');s.textContent='body>*:not(canvas):not(#epi){visibility:hidden!important}';document.head.append(s);const P=__pych;P.reset();const g=P.polG;P.S.remove(g);const d=g.clone();P.S.add(d);d.visible=true;d.position.set(-20,0,40);window.D=d;P.G.on=true;P.G.p.set(-20,0,60);P.G.yaw=0;P.NW.z=1e3});
const kam=(a,b)=>run(([a,b])=>{const c=__pych.cam;c.updateMatrixWorld=function(){this.matrixAutoUpdate=false;this.position.set(...a);this.up.set(0,1,0);this.lookAt(...b);this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[a,b]);
await kam([-27,2.2,36],[-20,.9,40]);await p.waitForTimeout(900);await shot('a.png');await kam([-15.5,2.6,47],[-20,.9,40.5]);await p.waitForTimeout(500);await shot('b.png');
await run(()=>{const P=__pych;P.S.remove(D);delete P.cam.updateMatrixWorld;P.cam.matrixAutoUpdate=true;P.startQuest(10);P.G.p.set(-20,0,40);P.G.yaw=.5;P.NW.z=1e3;const A=P.PAT;A.w=0;A.k=1;A.z=10;A.t=0;A.v=.4});await p.waitForTimeout(900);await shot('c.png');
console.log(await run(()=>{const P=__pych;P.FI.sad=[{id:'leszcz',L:44,kg:1},{id:'leszcz',L:40,kg:1}];P.epiStop('ryby',11);return document.getElementById('epi').textContent}));await shot('d.png');
for(let i=0;i<5;i++)console.log(await run(()=>{const P=__pych;P.startQuest(10);P.FI.sad=[{id:'leszcz',L:44,kg:1}];P.epiStop('ryby',11);document.querySelectorAll('#epi button')[0].click();const t=document.querySelector('#epi').textContent;document.querySelectorAll('#epi button')[1].click();return t+' ||| '+document.getElementById('h').textContent}));
console.log(await run(()=>{const P=__pych;P.startQuest(14);return [P.QUESTS[14][0],P.G.on,P.PI_,document.getElementById('epi').hidden].join()}));await b.close();
