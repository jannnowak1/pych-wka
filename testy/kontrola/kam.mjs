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
console.log(await run(()=>{const P=__pych,o=[];P.LA.on=1;const go=(x,z,y,sh,n)=>{P.LA.x=x;P.LA.z=z;P.LA.y=P.grunt(x,z);P.LA.yaw=y;P.LA.v=0;P.LA.chw=0;P.LA.kam=0;P.LA.pot=0;P.G.on=true;const K=(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));K('KeyW',1);if(sh)K('ShiftLeft',1);let t=0,mx=0,was=0,kk=0;for(let i=0;i<60*n;i++){P.step(1/60);P.draw&&i%30===0&&P.draw(1/60);if(P.LA.pot>0&&!was)t++;was=P.LA.pot>0;mx=Math.max(mx,P.LA.chw);kk+=P.LA.kam}K('KeyW',0);K('ShiftLeft',0);return [sh?'bieg':'krok','dr',Math.hypot(P.LA.x-x,P.LA.z-z).toFixed(1),'potkniec',t,'chwianie',mx.toFixed(2),'kamien',(kk/60/n).toFixed(2),'y',P.LA.y.toFixed(2),'x',P.LA.x.toFixed(0),'z',P.LA.z.toFixed(0)].join(' ')};
for(const sh of [0,1]){for(const dx of [0,2.5]){o.push(dx+' '+go(-100-dx+1.2,112,Math.PI-.19,sh,15))}}o.push('beton '+go(-172,-13,1.3,1,4));return o.join('\n')}));await b.close();