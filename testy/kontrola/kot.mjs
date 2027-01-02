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
await p.evaluate(()=>{const s=document.createElement('style');s.textContent='#menu{display:none!important}';document.head.append(s)});
const sh=async n=>{if(!process.argv[3])return;await p.waitForTimeout(1500);for(let i=0;i<2;i++)try{await p.screenshot({path:n,timeout:40000});break}catch{console.log('zdjecie '+n+' sie nie udalo')}};
const kl=c=>p.evaluate(c=>{dispatchEvent(new KeyboardEvent('keydown',{code:c}));dispatchEvent(new KeyboardEvent('keyup',{code:c}))},c);
const tip=()=>p.evaluate(()=>{const P=__pych;P.draw(1/60);return document.getElementById('tip').innerText.replace(/\n/g,' / ')+' | KT '+P.KT.t+P.KT.faz+' LA '+P.LA.on+' G.on '+P.G.on});
if(process.argv[2]!=='2'){await sh('a.png');console.log('1 start:',await tip());
await p.evaluate(()=>{const P=__pych,L=P.LA,x=L.x,z=L.z;console.log('odleglosc',Math.hypot(P.G.p.x-x,P.G.p.z-z))});
await kl('KeyE');console.log('2 po E:',await tip(),await p.evaluate(()=>__pych.G.p.x.toFixed(1)+' '+__pych.G.p.z.toFixed(1)));
console.log('3 pych na cumie przez 20 s:',await run(()=>{const P=__pych,x=P.G.p.x,z=P.G.p.z;for(let i=0;i<1200;i++){P.key.p=(i%130)<90?1:0;P.step(1/60)}P.key.p=0;return 'przesunal sie '+Math.hypot(P.G.p.x-x,P.G.p.z-z).toFixed(2)+' m'}));
await sh('b.png');await kl('KeyU');console.log('4 po U:',await tip());
console.log('5 kotwica w nurcie',await run(()=>{const P=__pych,o=[];for(const [x,z,yw] of [[-20,110,0],[-20,110,2.6],[-82,70,1.5],[-50,20,3]]){P.reset();P.G.on=true;P.G.p.set(x,0,z);P.G.yaw=yw;P.G.v.set(0,0,0);P.step(1/60);P.kotU();let t=0;for(;t<90;t+=1/60)P.step(1/60);const c=P.current(P.G.p.x,P.G.p.z,P.V()),f=[-Math.sin(P.G.yaw),-Math.cos(P.G.yaw)],ka=Math.acos(-(f[0]*c.x+f[1]*c.z)/c.length())*57.3,x1=P.G.p.x,z1=P.G.p.z;for(let i=0;i<1200;i++)P.step(1/60);const ruch=Math.hypot(P.G.p.x-x1,P.G.p.z-z1);const K=P.KT,L=K.L,g=P.depth(K.x,K.z);P.kotU();let w=0;while(K.t&&w<120){P.step(1/60);w+=1/60}o.push(`prad ${(c.length()*3.6).toFixed(1)} km/h, gleb ${g.toFixed(1)}, lina ${L.toFixed(1)}, dziob od kierunku pod prad ${ka.toFixed(0)} st., w 20 s ruszyla ${ruch.toFixed(2)} m, naprezenie ${K.T.toFixed(2)}, wyciaganie ${w.toFixed(0)} s, NaN ${isNaN(P.G.p.x)}`)}return o.join('\n  ')}));
}
await run(()=>{const P=__pych;P.reset();P.G.on=true;P.G.p.set(-20,0,110);P.G.yaw=0;P.step(1/60);P.kotU();for(let i=0;i<2400;i++)P.step(1/60)});await sh('c.png');
console.log('6 kąty',await run(()=>{const P=__pych;P.kotU();const m=[[0,0,0],[0,0,0]];for(let i=0;i<150;i++){P.step(1/60);P.step(1/60);P.draw(1/30);if(i>20)P.kat.forEach((k,j)=>k.forEach((v,q)=>m[j][q]=Math.max(m[j][q],Math.abs(v)|0)))}return JSON.stringify(m)+' faza '+P.KT.faz+' L '+P.KT.L.toFixed(1)}));await sh('d.png');
for(const q of [0,10,12,13,15])console.log('zl',q,await run(q=>{const P=__pych;P.startQuest(q);P.draw(1/60);const a=[JSON.stringify(P.zNext())];if(P.LA.on){P.wysE();P.draw(1/60);a.push('wsiadl '+!P.LA.on,JSON.stringify(P.zNext()));P.KT.t==='c'&&P.kotU();P.draw(1/60);a.push(JSON.stringify(P.zNext()),'silnik '+P.MO.seat)}return a.join(' > ')},q));
await p.evaluate(()=>0);
console.log('szczatki w (0,0):',await run(()=>{const P=__pych;P.reset();P.G.on=true;P.draw(1/60);let n=0;P.S.traverse(m=>{if(!m.isInstancedMesh||!m.visible)return;const a=m.instanceMatrix.array;let q=m;while(q){if(!q.visible)return;q=q.parent}m.updateWorldMatrix(true,false);const w_=P.V();for(let i=0;i<m.count;i++)if(w_.set(a[i*16+12],a[i*16+13],a[i*16+14]).applyMatrix4(m.matrixWorld)&&Math.abs(w_.x)<2&&Math.abs(w_.z)<2&&Math.abs(a[i*16])>.01&&a[i*16+13]>-.9)n++});return n}));
await p.evaluate(()=>{const P=__pych;P.G.p.set(-25,0,12);P.G.yaw=-2.1;P.G.v.set(0,0,0)});await sh('f.png');
console.log('PIORO',await run(()=>{const P=__pych,o=[];for(const [n,x,z] of [['pych',0,0],['ruma',-50,20]]){P.reset();P.G.on=true;let b=[x,z];if(n==='pych')for(let x=-40;x<60;x+=4)for(let z=0;z<120;z+=4)if(Math.abs(P.depth(x,z)-1.5)<.2)b=[x,z];P.G.p.set(b[0],0,b[1]);P.key.p=1;for(let i=0;i<70;i++){P.step(1/60);P.draw(1/60)}P.key.p=0;const X=P.V(1,0,0).applyQuaternion(P.pole.quaternion),f=P.V(-Math.sin(P.G.yaw),0,-Math.cos(P.G.yaw));X.y=0;X.normalize();o.push(n+' '+(Math.acos(Math.min(1,Math.abs(X.dot(f))))*57.3).toFixed(0))}return o.join(' st. od burty, ')}));
await b.close();