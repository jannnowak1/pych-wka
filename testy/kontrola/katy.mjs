import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 200, height: 120 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { window.wLodzi_ = 1; try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.mp3') ? 'audio/mpeg' : u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/?grafika=mini'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.evaluate(()=>{window.LG={};const o=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){const d=this.buffer?.duration?.toFixed(2);LG[d]=(LG[d]||0)+1;return o.apply(this,a)}});await p.evaluate(()=>document.getElementById('go').click());



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};



await p.waitForTimeout(3500);
const LIM={w:38,b:30,s:95};const zb=async(n,f)=>{const r=await run(([f])=>{const P=__pych,m=[[0,0,0],[0,0,0]],zly=[];let TT=0;const z=()=>P.kat.forEach((k,i)=>{if(!P.armM[i].visible)return;m[i][0]=Math.max(m[i][0],Math.abs(k[0]));m[i][1]=Math.max(m[i][1],Math.abs(k[1]));m[i][2]=Math.max(m[i][2],Math.abs(k[2]));if(Math.abs(k[0])>38||Math.abs(k[1])>30||Math.abs(k[2])>95)zly.push([TT.toFixed(1),i,...k,P.armM[i].st,P.armM[i].fi.toFixed(2),P.armM[i].od,P.G.st].join('/'))});window.auto_=1;const go=(s,g)=>{for(let i=0;i<s*30;i++){g&&g(i/30);P.step(1/60);P.step(1/60);P.draw(1/30);TT=i/30;if(i%3===0&&i>24)z()}};const K=(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));new Function('P','go','K','z',f)(P,go,K,z);return [...m,zly]},[f]);const ok=r.slice(0,2).every(q=>q[0]<=LIM.w&&q[1]<=LIM.b&&q[2]<=LIM.s);console.log('kat '+n+' '+JSON.stringify(r)+(ok?'':' ZLE'))};
const pl="P.reset();P.G.on=true;let b=[0,40];for(let x=-40;x<60;x+=4)for(let z=0;z<120;z+=4)if(Math.abs(P.depth(x,z)-1.5)<.2){b=[x,z]}P.G.p.set(b[0],0,b[1]);";
await zb('pych prawa',pl+"P.G.side=1;go(6,t=>{P.key.p=(t%3)<2.4?1:0});P.key.p=0");
await zb('pych lewa',pl+"P.G.side=-1;go(6,t=>{P.key.p=(t%3)<2.4?1:0});P.key.p=0");
await zb('ruma',"P.reset();P.G.on=true;P.G.p.set(-50,0,20);go(6,t=>{P.key.p=(t%2.4)<1.5?1:0});P.key.p=0");
await zb('zaparcie',pl+"go(5,t=>{P.key.l=(t%2)<1.2?1:0});P.key.l=0");
await zb('wędka',pl+"P.fiStart('w');go(1);K('Space',1);go(.7);K('Space',0);go(5)");
await zb('hol',pl+"P.fiStart('w');go(.5);P.branie('leszcz');P.FI.ry.t=P.FI.ry.ok[0]+.15;P.zatnij&&P.zatnij();go(5,t=>K('Space',(t%2)<1.2))");
await zb('podbierak',pl+"P.fiStart('w');go(.5);P.branie('szczupak');P.FI.ry.kg=3;P.FI.ry.t=P.FI.ry.ok[0]+.15;P.zatnij();P.FI.sta=.1;P.FI.r=1.6;go(.6,()=>{P.FI.sta=.1;K('Space',0)});P.podbierz();go(1.45)");
await zb('nęta',pl+"P.fiStart('w');go(1);P.neta();go(1.5)");
await zb('kwok',"P.reset();P.G.on=true;P.G.p.set(-46,0,26);P.fiStart('s');go(1);go(4,t=>K('Space',(t%.8)<.3));K('Space',0)");
await zb('silnik',"P.startQuest(0);go(6)");
await zb('żagiel',"P.startQuest(6);go(8)");
await zb('wylewka',pl+"P.SA.water=.06;P.wylej();go(6)");
await zb('lina kotwicy',`P.reset();P.G.on=true;P.G.p.set(-20,0,110);P.G.yaw=0;P.step(1/60);P.kotU();for(let i=0;i<2400;i++)P.step(1/60);P.kotU();go(14)`);await zb('sieć',"P.reset();P.G.on=true;P.G.p.set(-20,0,110);P.G.yaw=0;P.siecT();for(let i=0;i<2400&&P.FI.n&&P.FI.n.st==='rzut';i++){P.G.v.set(1,0,0);P.step(1/60)}for(let i=0;i<30;i++){P.step(1/60);const q=P.FI.n.p[P.FI.n.p.length-1];P.G.p.set(q.x,0,q.z-3.8);P.G.v.set(0,0,0);P.G.yaw=0}P.siecT();P.key.p=1;go(6);P.key.p=0;if(P.FI.m!=='n')throw new Error('siec nie wybierana')");
await b.close();