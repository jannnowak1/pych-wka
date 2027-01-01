import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};


const S=n=>run(n=>{const P=__pych;for(let i=0;i<n*120;i++)if(P.G.on)P.step(1/120)},n);
const zam=()=>run(()=>{__pych.G.on=false});const od=()=>run(()=>{__pych.G.on=true});
// wylewanie
await run(()=>{const P=__pych,g=P.G;g.p.set(-30,0,60);g.v.set(0,0,0);P.SA.water=.3;P.SA.wd=.3;P.wylej()});
for(const [t,f] of [[.45,'fa'],[.62,'fb'],[.25,'fc'],[.5,'fd']]){await od();await S(t);await zam();await run(()=>{__pych.draw(.1);__pych.draw(.05)});await p.screenshot({path:f+'.png',timeout:90000})}
console.log('woda',await run(()=>__pych.SA.water));
// dąb
await run(()=>{__pych.startQuest(11)});await run(()=>{const P=__pych,I=P.INT,g=P.G,L=P.LA;let b=null;for(let r=6;r<16&&!b;r++)for(let a=0;a<6.3;a+=.3){const x=I.x+Math.sin(a)*r,z=I.z+Math.cos(a)*r;if(P.depth(x,z)>.5){b=[x,z];break}}g.p.set(b[0],0,b[1]);g.yaw=Math.atan2(-(I.z-b[1]),(I.x-b[0]));g.v.set(0,0,0);const a=Math.atan2(b[0]-I.x,b[1]-I.z);Object.assign(L,{on:1,x:I.x-Math.sin(a)*2.0,z:I.z-Math.cos(a)*2.0,y:0,yaw:0,p:-.42});L.y=P.grunt(L.x,L.z);L.yaw=Math.atan2(-(I.x-L.x),-(I.z-L.z));P.TG.x=I.x+2;P.TG.z=I.z+2;P.intE()});
for(const [t,f] of [[2.2,'fe'],[4.45,'ff'],[8,'fg']]){await od();await S(t);await zam();await run(()=>{__pych.draw(.1);__pych.draw(.05)});await p.screenshot({path:f+'.png',timeout:90000})}
console.log(await run(()=>JSON.stringify([__pych.INT.kop,__pych.LA.kop,document.getElementById('msg').textContent])));await run(()=>{__pych.G.on=true;__pych.intE()});
for(const [t,f] of [[1.0,'fh'],[3.4,'fi'],[1.7,'fj'],[2,'fk']]){await od();await S(t);await zam();await run(()=>{const P=__pych;P.LA.yaw=Math.atan2(-(P.dab.position.x-P.LA.x),-(P.dab.position.z-P.LA.z));P.draw(.1);P.draw(.05)});await p.screenshot({path:f+'.png',timeout:90000})}
console.log('et',await run(()=>__pych.INT.et+' '+__pych.INT.tw));
await run(()=>{const P=__pych;P.reset();P.PI_=1;P.G.on=false;const g=P.polG;g.visible=true;g.position.set(-20,0,40);g.rotation.y=.9;P.G.p.set(-20,0,50);P.cam.position.set(-20,2.2,48)});await cam([0,1.9,0],[0,.6,-10]);await run(()=>{const P=__pych;P.draw(.05);P.polG.visible=true;P.polG.position.set(-20.5,0,41.5);P.polG.rotation.y=.9});await p.waitForTimeout(300);await run(()=>{const P=__pych;setInterval(()=>{P.polG.visible=true},1)});await p.waitForTimeout(600);await p.screenshot({path:'fl.png',timeout:90000});await b.close();
