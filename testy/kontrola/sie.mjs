import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });



const cam=(P,T)=>p.evaluate(([P,T])=>{const{cam,V}=__pych;if(!P){delete cam.updateMatrixWorld;cam.matrixAutoUpdate=true;return}__pych.armM.forEach(o=>o.scale.set(1e-4,1e-4,1e-4));cam.updateMatrixWorld=function(){this.matrixAutoUpdate=false;const b=__pych.G,L=(x,y,z)=>{const c=Math.cos(b.yaw),s=Math.sin(b.yaw);return V(b.p.x+x*c+z*s,y,b.p.z-x*s+z*c)};this.position.copy(L(...P));this.up.set(0,1,0);this.lookAt(L(...T));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}},[P,T]);
const run=(f,a)=>p.evaluate(f,a),shot=async f=>{await p.waitForTimeout(500);await p.screenshot({path:f,timeout:90000})};
await run(()=>{window.auto_=1});



const R=await run(()=>{const H_=1/60,P=__pych,{G,FI,key,step}=P,o=[];const krok=h=>{P.tick(h);step(h)};
// gdzie jest wolno i dość głęboko
const c=[];for(let z=-200;z<=200;z+=6)for(let x=-170;x<=120;x+=6){const M=P.miejsce(x,z);if(M.d>.9&&M.v<.2)c.push([x,z,+M.d.toFixed(1),+M.v.toFixed(2)])}o.push('wolne miejsca: '+c.length+' '+c.filter((_,i)=>i%Math.ceil(c.length/14)===0).map(q=>q.join('/')).join('  '));window.WOL=c;
// dryga w nurcie
G.on=true;G.p.set(-45,0,120);G.yaw=-1.5;G.v.set(0,0,0);P.siecT();let t=0;while(FI.n.st==='rzut'&&t<120){G.v.x=1.3+P.current(G.p.x,G.p.z,P.V()).x;G.yaw=-1.5;krok(H_);t+=H_}o.push('rzut '+t.toFixed(0)+' s, stan '+FI.n.st);t=0;let ro=0,k=0;while(FI.n.st==='pław'&&t<150&&G.p.z>-180){if(FI.n.roz<.7)G.v.x+=.5*H_;krok(H_);t+=H_;ro+=FI.n.roz||0;k++}o.push('pław '+t.toFixed(0)+' s, rozciągnięcie '+(ro/k).toFixed(2)+', ryb '+FI.n.p.reduce((a,q)=>a+q.f.length,0)+' z '+G.p.z.toFixed(0));P.siecT();key.p=1;t=0;while(FI.n&&t<120){krok(H_);t+=H_}key.p=0;o.push('wybieranie '+t.toFixed(0)+' s: '+document.getElementById('msg').textContent);return o.join('\n')});console.log(R);
await run(()=>{window.hist=1;__pych.startQuest(10)});await p.waitForTimeout(1500);console.log(await run(()=>document.getElementById('goal').innerText+' | '+[...document.querySelectorAll('#mrow button')].filter(b=>!b.hidden).map(b=>b.innerText.replace('\n',' ')).join(', ')+' PI '+__pych.PI_));await shot('a.png');
await run(()=>{const P=__pych,g=P.G,c=WOL.filter(q=>q[2]>1&&Math.hypot(q[0]-g.p.x,q[1]-g.p.z)>40)[0]||WOL[0];console.log(c);g.p.set(c[0],0,c[1]);g.yaw=0;g.v.set(0,0,0);P.siecT();for(let i=0;i<60*60&&P.FI.n.st==='rzut';i++){g.v.set(0,0,-.9);P.tick(1/60);P.step(1/60)}P.PAT.w=0;P.PAT.z=g.p.z-38;P.PAT.k=1;g.v.set(0,0,0)});await p.waitForTimeout(1200);await shot('b.png');console.log(await run(()=>document.getElementById('goal').innerText+' '+JSON.stringify([__pych.FI.n?.st,__pych.FI.n?.stoi,__pych.PAT.x|0,__pych.PAT.z|0,__pych.G.on])));
await run(()=>{const P=__pych,g=P.G;P.PAT.w=99;g.p.x+=34;P.step(1/60);P.doRana()});await p.waitForTimeout(4500);await shot('c.png');
await run(()=>{const P=__pych,g=P.G,e=P.FI.n.p[P.FI.n.p.length-1];g.p.set(e.x,0,e.z-3.6);g.yaw=0;P.siecT()});await p.waitForTimeout(500);await run(()=>{const P=__pych;P.key.p=1;for(let i=0;i<60*5;i++){P.tick(1/60);P.step(1/60)}const q=P.FI.n.p[P.FI.n.p.length-1];P.FI.poka={id:'szczupak',L:68,kg:2.4};P.FI.pt=1.5});await p.waitForTimeout(700);await shot('d.png');await run(()=>{const P=__pych;for(let i=0;i<60*60&&P.G.on;i++){P.tick(1/60);P.step(1/60)}P.key.p=0});await p.waitForTimeout(500);await shot('e.png');console.log(await run(()=>document.getElementById('h').textContent+' '+document.getElementById('lead').textContent));
await run(()=>{__pych.atlas('sum')});await p.waitForTimeout(500);await shot('f.png');await b.close();