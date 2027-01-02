# wyciąga z gry siatkę wsi (bez telefonu): /tmp/wies.json
s=open('ogl.mjs').read(); i=s.index("await p.evaluate(()=>{const s=document.createElement('style')")
s=s[:i]+r"""const o=await p.evaluate(()=>{const P=__pych,o=[];const b=a=>{let s='';const u=new Uint8Array(new Float32Array(a).buffer);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)};for(const m of P.WSI_)o.push([m.userData.k,b(m.geometry.attributes.position.array),!!m.geometry.index]);const T=[];for(let z=-205;z<=380;z+=2.5)for(let x=-375;x<=-140;x+=2.5)T.push(P.grunt(x,z));return {o,T:b(T)}});fs.writeFileSync('/tmp/wies.json',JSON.stringify(o));await b.close();"""
open('/home/claude/pychowka/eksport.mjs','w').write(s)
