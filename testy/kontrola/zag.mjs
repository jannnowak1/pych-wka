import { chromium } from 'playwright'; import fs from 'fs';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 960, height: 560 } }); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => { console.log('ERR', e.message, e.stack?.slice(0, 300)); setTimeout(() => process.exit(1), 300); });
await p.addInitScript(() => { try { localStorage.pychowka_dno = '{"seed":3333}' } catch { } });
await p.route('**/three.module.min.js', r => r.fulfill({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync('node_modules/three/build/three.module.min.js') })); await p.route('**/fonts.googleapis.com/**', r => r.abort());
await p.route('http://t.local/**', r => { const u = new URL(r.request().url()).pathname; r.fulfill(u === '/' ? { contentType: 'text/html', body: fs.readFileSync('index.html') } : { contentType: u.endsWith('.js') ? 'text/javascript' : u.endsWith('webp') ? 'image/webp' : 'application/json', body: fs.readFileSync('.' + u) }); });
await p.goto('http://t.local/'); await p.waitForFunction(() => window.__pych, null, { timeout: 120000 }); await p.click('#go', { timeout: 60000 });


await p.evaluate(()=>{window.zdaj=(q,max,kurs)=>{const{SA,G,KD,key,step,startQuest,laneX,FAR,saKey,cam}=__pych,o=[];startQuest(q);if(!SA.on)saKey();let last='',tk=0,mxH=0,mxW=0,v=0,n=0;for(let t=0;t<max&&G.on;t+=1/60){for(const k in KD)KD[k]=0;key.l=key.r=0;const b=Math.abs(SA.b),bs=Math.min(1.45,Math.max(.12,b-.4)),w=kurs(t,SA,G);if(w.zwin&&SA.want)saKey();if(!SA.want){if(SA.sh<1.45)KD.KeyW=1}else if(Math.abs(SA.heel)>.17)KD.KeyW=1;else if(SA.al<.1||Math.abs(SA.ang)>bs+.12)KD.KeyS=1;else if(Math.abs(SA.ang)<bs-.12)KD.KeyW=1;
 let e=w.yaw-G.yaw;e=Math.atan2(Math.sin(e),Math.cos(e));e-=G.w*1.2;key.l=e>.05?1:0;key.r=e<-.05?1:0;if(Math.abs(e)>.35){tk=(tk+1/60)%1.9;KD.Space=tk<1.12?1:0}
 step(1/120);step(1/120);__pych.tick(1/60);mxH=Math.max(mxH,Math.abs(SA.heel));mxW=Math.max(mxW,SA.water);v+=G.v.length()*3.6;n++;if((t*60|0)%600===0)o.push(t.toFixed(0)+'s '+(G.p.x|0)+','+(G.p.z|0)+' b'+(SA.b*57|0)+' ag'+(SA.ang*57|0)+' v'+(G.v.length()*3.6).toFixed(1)+' up'+SA.up.toFixed(1))}
 const r=(G.on?'NIE ':'OK ')+(G.t|0)+'s sr '+(v/n).toFixed(1)+' km/h, przechyl max '+(mxH*57|0)+' st, woda '+(mxW*100|0)+'% | '+o.join(' | ');G.on=false;return r}});
const go=(q,m,f)=>p.evaluate(([q,m,f])=>zdaj(q,m,eval(f)),[q,m,f]).then(r=>console.log('['+(q+1)+'] '+r));
const W="(x)=>{const{laneX}=__pych;return laneX(x)}";
await go(6,200,"(t,S,G)=>{if(S.up<1)return{yaw:.3};const z=G.p.z+25,x=__pych.laneX(z);return{yaw:Math.atan2(-(x-G.p.x),-(z-G.p.z))}}");
await go(7,160,"(t,S,G)=>{const F=__pych.FAR;return{yaw:Math.atan2(-(F.x-G.p.x),-(F.z+14-G.p.z))}}");
await go(8,220,"(t,S,G)=>{window.H=window.H||1;const x=__pych.laneX(G.p.z);if(G.p.x>x+16)window.H=1;if(G.p.x<x-16)window.H=-1;return{yaw:window.H>0?1.0:-1.0}}");
await go(9,60,"(t,S,G)=>({zwin:t>3,yaw:t>3?.2:3.08})");
const sh=async(f,fn)=>{await p.evaluate(fn);await p.waitForTimeout(3500);await p.screenshot({path:f,timeout:90000})};
await sh('a.png',()=>{const{SA,G,startQuest}=__pych;startQuest(6);SA.on=SA.up=SA.want=1;SA.sh=1.3;document.getElementById('msg').style.opacity=0});
await sh('b.png',()=>{const{SA,G}=__pych;G.yaw=-1.3;G.v.set(1.2,0,0);SA.sh=.7});
await p.evaluate(()=>{const{cam,V,G,SA}=__pych;document.querySelectorAll('#hud,#mrow,#tip,#gas,#wia').forEach(e=>e.style.visibility='hidden');cam.updateMatrixWorld=function(){const y=G.yaw,f=(x,y0,z)=>V(x*Math.cos(y)+z*Math.sin(y)+G.p.x,y0,-x*Math.sin(y)+z*Math.cos(y)+G.p.z),q=window.Q||[[-7,2.6,-3],[0,2.3,-.8]];this.matrixAutoUpdate=false;this.position.copy(f(...q[0]));this.up.set(0,1,0);this.lookAt(f(...q[1]));this.updateMatrix();this.matrixWorld.copy(this.matrix);this.matrixWorldInverse.copy(this.matrixWorld).invert()}});
await sh('c.png',()=>{});await sh('d.png',()=>{window.Q=[[.35,.85,.55],[-.1,.2,-.25]];const{SA}=__pych;SA.water=.0});await b.close();