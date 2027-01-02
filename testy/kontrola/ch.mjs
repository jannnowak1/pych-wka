import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.mp3') ? 'audio/mpeg' : u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.evaluate(()=>{window.LG={};const o=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){const d=this.buffer?.duration?.toFixed(2);LG[d]=(LG[d]||0)+1;return o.apply(this,a)}});await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};



await p.mouse.click(300,300);await p.waitForTimeout(3500);
const L=f=>run(f=>{const o=JSON.stringify(window.LG);window.LG={};return f+': '+o},f);console.log(await run(()=>{const P=__pych,o=[];for(const [x,z,y] of [[-172,-13,1.3],[-190,-15,1.5],[-150,-10,-1],[-165,-35,0],[-130,-5,1.57],[-160,40,3]]){P.LA.on=1;P.LA.x=x;P.LA.z=z;P.LA.yaw=y;P.LA.v=0;P.G.on=true;P.G.lookX=0;dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'}));for(let i=0;i<240;i++)P.step(1/60);const a=P.LA.x-x,b=P.LA.z-z,f=-a*Math.sin(y)-b*Math.cos(y),s=a*Math.cos(y)-b*Math.sin(y);dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW'}));const q=[P.LA.x,P.LA.z];for(let i=0;i<120;i++)P.step(1/60);o.push([f.toFixed(2),s.toFixed(2),'yaw',(P.LA.yaw-y).toFixed(3),'po puszczeniu',Math.hypot(P.LA.x-q[0],P.LA.z-q[1]).toFixed(2)].join(' '))}return o.join(' | ')}));await b.close();