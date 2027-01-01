"""Ryby malowane liczbowo: zarys gatunku, łuski dachówkowo, kości głowy, płetwy z promieni.
   python3 ryby_art/ryby.py [gatunek...]  ->  dane/ryby/<id>.webp (kolor+alfa), <id>_w.webp (wypukłość), dane/ryby.json"""
import numpy as np, json, os, sys
from PIL import Image
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import gaussian_filter as gf, zoom
S=2; W=1024; L=800; X0=34          # L: długość ciała (pysk - nasada ogona) w pikselach obrazu
hx=lambda h: np.array([int(h[i:i+2],16) for i in (1,3,5)])/255.
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def noise(h,w,cell,rng):
    gy,gx=int(h/cell[1])+3,int(w/cell[0])+3; g=rng.random((gy,gx)); z=zoom(g,(h/(gy-2),w/(gx-2)),order=3)[:h,:w]; return z
# góra, dół: punkty (t, v); gl: tył pokrywy; oko (t, v, r); pysk (v, długość, opad); LL łusek na linii, R rzędów
# g: grzbietowa [t0,t1,[(dx,h)...]], a: odbytowa, br: brzuszna [t,dł,szer], pi: piersiowa [dł,szer,kąt], og: ogon (rozstaw góra, dół, długość, wcięcie, okrągły)
K={
'leszcz':dict(top=[(0,0),(.03,.042),(.10,.092),(.18,.143),(.27,.190),(.38,.218),(.49,.211),(.62,.165),(.78,.098),(.92,.053),(1,.052)],bot=[(0,-.012),(.05,-.055),(.13,-.105),(.25,-.155),(.40,-.178),(.55,-.165),(.70,-.110),(.86,-.058),(1,-.050)],gl=.225,oko=(.083,.030,.0185),pysk=(-.012,.040,.018),LL=54,R=21,
 kol=['#2d2d28','#514c3c','#8a7c5c','#b6a279','#c9b996','#dbd1b8','#e9e3d2'],pl='#3d4044',pd='#454749',g=(.50,.625,[(.10,.215),(.135,.15),(.15,.085),(.155,.05)]),a=(.60,.885,[(.075,.150),(.085,.095),(.07,.060),(.05,.042)]),br=(.40,.135,.06),pi=(.19,.05,-.35),og=(.175,.215,.235,.13,0),zl=.55),
'krap':dict(top=[(0,0),(.03,.045),(.10,.092),(.18,.135),(.27,.185),(.38,.210),(.48,.205),(.62,.150),(.78,.093),(.92,.058),(1,.056)],bot=[(0,-.012),(.05,-.052),(.14,-.105),(.26,-.150),(.40,-.168),(.55,-.152),(.70,-.105),(.86,-.062),(1,-.054)],gl=.225,oko=(.083,.030,.0250),pysk=(-.010,.036,.016),LL=47,R=18,
 kol=['#39463f','#66716a','#a4aca6','#cfd5d1','#dfe3df','#ebedea','#f4f4f0'],pl='#585c5a',pd='#a8654a',pj='#b9694a',g=(.47,.605,[(.09,.195),(.125,.14),(.14,.085),(.145,.05)]),a=(.60,.84,[(.065,.130),(.075,.085),(.06,.055),(.045,.040)]),br=(.42,.125,.055),pi=(.17,.045,-.35),og=(.165,.19,.225,.12,0),zl=.1),
'rozpior':dict(top=[(0,0),(.03,.038),(.10,.082),(.20,.130),(.32,.172),(.44,.178),(.60,.135),(.78,.080),(.92,.048),(1,.047)],bot=[(0,-.012),(.05,-.046),(.14,-.092),(.28,-.142),(.42,-.162),(.52,-.150),(.70,-.100),(.86,-.055),(1,-.046)],gl=.21,oko=(.078,.024,.0205),pysk=(-.008,.034,.014),LL=69,R=26,
 kol=['#33424c','#5f6f78','#9fadb3','#ccd5d8','#dde3e4','#e9edec','#f3f4f2'],pl='#4e565c',pd='#6e767b',g=(.44,.55,[(.10,.21),(.13,.14),(.145,.08),(.15,.045)]),a=(.53,.875,[(.07,.145),(.08,.09),(.06,.055),(.045,.035)]),br=(.38,.125,.05),pi=(.17,.045,-.35),og=(.17,.215,.235,.13,0),zl=.05),
'ploc':dict(top=[(0,0),(.03,.040),(.10,.082),(.18,.115),(.28,.150),(.40,.168),(.52,.155),(.68,.110),(.84,.066),(1,.054)],bot=[(0,-.010),(.05,-.048),(.14,-.095),(.27,-.134),(.42,-.148),(.58,-.130),(.74,-.084),(.88,-.056),(1,-.052)],gl=.225,oko=(.085,.026,.0225),pysk=(.000,.036,.016),LL=43,R=12,
 kol=['#26363b','#4d6064','#8fa09f','#c9d2cf','#dfe4e0','#ecede8','#f5f4ee'],pl='#8d5140',pd='#c23f20',pj='#c8603a',ok='#b9301a',g=(.44,.57,[(.07,.165),(.11,.13),(.135,.085),(.145,.055)]),a=(.69,.80,[(.06,.110),(.08,.08),(.085,.055),(.08,.040)]),br=(.44,.125,.06),pi=(.165,.045,-.35),og=(.155,.165,.22,.115,0),zl=.05),
'jaz':dict(top=[(0,0),(.03,.040),(.10,.078),(.19,.112),(.30,.140),(.42,.152),(.55,.138),(.70,.102),(.86,.064),(1,.056)],bot=[(0,-.014),(.05,-.050),(.14,-.092),(.28,-.128),(.44,-.140),(.60,-.120),(.76,-.082),(.90,-.056),(1,-.053)],gl=.225,oko=(.088,.022,.0190),pysk=(-.004,.046,.020),LL=57,R=14,
 kol=['#2b352f','#525c4c','#908e6b','#bfb68c','#d3cba8','#e4deC6'.lower(),'#f1ede0'],pl='#7a4a3c',pd='#b93a26',pj='#b9604a',g=(.47,.58,[(.07,.140),(.10,.115),(.12,.078),(.125,.050)]),a=(.69,.795,[(.055,.110),(.075,.085),(.08,.058),(.075,.040)]),br=(.45,.115,.055),pi=(.155,.045,-.35),og=(.155,.16,.215,.105,0),zl=.4),
'klen':dict(top=[(0,0),(.025,.042),(.08,.072),(.16,.098),(.27,.122),(.40,.132),(.55,.122),(.72,.092),(.87,.064),(1,.058)],bot=[(0,-.022),(.04,-.055),(.12,-.088),(.26,-.114),(.42,-.122),(.58,-.110),(.74,-.082),(.89,-.060),(1,-.055)],gl=.235,oko=(.096,.026,.0165),pysk=(-.006,.072,.016),LL=45,R=11,
 kol=['#2c3326','#4d5238','#85804f','#b9a96d','#d0c38e','#e3dab7','#f2ecd8'],pl='#4f463c',pd='#c04f28',pj='#c98a4a',g=(.49,.60,[(.06,.125),(.09,.115),(.115,.085),(.125,.055)]),a=(.69,.785,[(.04,.095),(.065,.100),(.085,.080),(.085,.050)]),br=(.46,.110,.055),pi=(.155,.045,-.35),og=(.145,.15,.205,.085,0),zl=.45,rant=.55),
'jelec':dict(top=[(0,0),(.03,.032),(.10,.064),(.20,.090),(.32,.110),(.45,.114),(.60,.098),(.76,.070),(.90,.050),(1,.046)],bot=[(0,-.012),(.05,-.040),(.14,-.074),(.28,-.100),(.44,-.106),(.60,-.092),(.76,-.066),(.90,-.048),(1,-.044)],gl=.215,oko=(.082,.018,.0215),pysk=(-.010,.036,.012),LL=50,R=12,
 kol=['#3c4b43','#6b7a70','#a7b0a5','#cfd5cd','#dfe3dc','#ebede7','#f4f4ef'],pl='#8a8a74',pd='#c9b074',g=(.48,.585,[(.065,.125),(.10,.10),(.12,.065),(.125,.040)]),a=(.70,.80,[(.05,.09),(.07,.07),(.075,.045),(.07,.030)]),br=(.46,.100,.045),pi=(.145,.04,-.3),og=(.14,.145,.21,.115,0),zl=.1),
'certa':dict(top=[(0,-.006),(.025,.030),(.08,.066),(.17,.100),(.28,.132),(.40,.140),(.55,.120),(.72,.084),(.88,.054),(1,.047)],bot=[(0,-.024),(.04,-.050),(.12,-.082),(.26,-.116),(.42,-.126),(.58,-.112),(.74,-.076),(.88,-.051),(1,-.045)],gl=.215,oko=(.092,.018,.0185),pysk=(-.038,.040,.006),LL=58,R=16,nos=1,
 kol=['#26343f','#4a5a64','#8f9b9f','#c4ccce','#d9dedd','#e9e6d6','#f4efdc'],pl='#454e55',pd='#d08a3c',pj='#cf9a55',g=(.46,.565,[(.08,.165),(.115,.11),(.135,.065),(.14,.038)]),a=(.63,.81,[(.055,.110),(.07,.075),(.065,.048),(.055,.032)]),br=(.42,.110,.05),pi=(.155,.042,-.33),og=(.15,.165,.22,.12,0),zl=.1),
'swinka':dict(top=[(0,-.004),(.025,.032),(.08,.062),(.17,.090),(.28,.112),(.42,.120),(.57,.106),(.74,.078),(.88,.054),(1,.048)],bot=[(0,-.026),(.04,-.050),(.12,-.078),(.26,-.106),(.42,-.114),(.58,-.102),(.74,-.073),(.88,-.051),(1,-.046)],gl=.20,oko=(.088,.018,.0165),pysk=(-.042,.030,.000),LL=59,R=14,nos=.6,
 kol=['#38443f','#626e66','#a0a89c','#cdd2c8','#dee1d8','#ebeae0','#f4f2e8'],pl='#5f5a50',pd='#c8643a',pj='#c9875a',g=(.46,.575,[(.07,.135),(.10,.10),(.125,.065),(.13,.042)]),a=(.67,.79,[(.05,.095),(.07,.07),(.07,.048),(.065,.034)]),br=(.45,.105,.05),pi=(.15,.04,-.3),og=(.15,.16,.22,.125,0),zl=.1),
'brzana':dict(top=[(0,-.018),(.03,.016),(.09,.050),(.18,.082),(.30,.104),(.43,.110),(.58,.094),(.74,.070),(.88,.052),(1,.048)],bot=[(0,-.040),(.04,-.054),(.12,-.070),(.26,-.088),(.42,-.094),(.58,-.086),(.74,-.068),(.88,-.052),(1,-.047)],gl=.235,oko=(.128,.020,.0120),pysk=(-.050,.045,.004),LL=58,R=24,nos=.8,wasy=[(.018,-.046,.030,-.050),(.055,-.056,.026,-.045)],
 kol=['#3f3a22','#665b32','#96824a','#b99f62','#cdb681','#e2d3ab','#f1e9d2'],pl='#74603c',pd='#b5683a',pj='#b98a50',g=(.44,.545,[(.065,.150),(.09,.105),(.115,.070),(.12,.045)]),a=(.74,.81,[(.045,.120),(.07,.110),(.075,.075),(.065,.045)]),br=(.45,.110,.05),pi=(.16,.05,-.25),og=(.155,.155,.215,.115,0),zl=.6),
'bolen':dict(top=[(0,.004),(.03,.030),(.10,.060),(.19,.090),(.30,.112),(.43,.122),(.58,.110),(.74,.078),(.88,.054),(1,.049)],bot=[(0,.000),(.025,-.034),(.10,-.072),(.24,-.108),(.42,-.122),(.57,-.112),(.74,-.073),(.88,-.051),(1,-.047)],gl=.245,oko=(.100,.024,.0135),pysk=(.002,.105,.030),LL=69,R=17,
 kol=['#223139','#48606a','#93a5ab','#c9d4d6','#dde4e4','#ebeeec','#f6f6f2'],pl='#4a575d',pd='#9a7a68',pj='#a89a8a',g=(.52,.615,[(.085,.165),(.115,.11),(.13,.065),(.135,.036)]),a=(.66,.81,[(.06,.130),(.075,.085),(.07,.052),(.06,.034)]),br=(.47,.120,.05),pi=(.165,.042,-.33),og=(.17,.185,.235,.14,0),zl=.05),
'okon':dict(top=[(0,0),(.03,.034),(.09,.070),(.17,.118),(.27,.158),(.37,.166),(.52,.145),(.68,.100),(.84,.060),(1,.050)],bot=[(0,-.014),(.04,-.046),(.12,-.088),(.24,-.126),(.40,-.140),(.56,-.126),(.72,-.086),(.87,-.053),(1,-.047)],gl=.30,oko=(.105,.034,.0205),pysk=(-.004,.098,.030),LL=62,R=24,kol=['#27301a','#454f24','#7d8038','#a9a452','#c3bb78','#e0dbb4','#f2efdc'],pl='#4d5238',pd='#cf3a1e',pj='#c9a04a',ok='#c8962e',
 g=(.28,.565,[(.02,.120),(.05,.150),(.05,.130),(.04,.030)],1),g2=(.585,.72,[(.04,.110),(.06,.095),(.065,.065),(.055,.035)]),a=(.675,.79,[(.045,.105),(.065,.095),(.07,.065),(.06,.038)]),br=(.33,.130,.06),pi=(.155,.055,-.3),og=(.135,.135,.19,.07,0),wz='okon',kolec=1,zl=.5),
'sandacz':dict(top=[(0,0),(.03,.024),(.10,.050),(.19,.078),(.30,.100),(.42,.104),(.57,.092),(.73,.066),(.88,.045),(1,.040)],bot=[(0,-.012),(.03,-.032),(.12,-.062),(.25,-.084),(.42,-.092),(.58,-.083),(.74,-.059),(.88,-.042),(1,-.038)],gl=.275,oko=(.098,.024,.0165),pysk=(-.004,.115,.028),LL=88,R=34,kol=['#2e3528','#565b43','#8b8a68','#b3b08f','#cfccb2','#e5e3d3','#f4f3ec'],pl='#5d614e',pd='#a49c7c',ok='#a8a49a',
 g=(.285,.51,[(.02,.095),(.045,.125),(.045,.105),(.035,.030)],1),g2=(.535,.735,[(.05,.110),(.065,.090),(.06,.060),(.05,.035)]),a=(.64,.745,[(.045,.095),(.065,.085),(.07,.058),(.06,.032)]),br=(.30,.115,.05),pi=(.145,.045,-.3),og=(.145,.145,.20,.09,0),wz='sandacz',kolec=.5,zl=.35),
'szczupak':dict(top=[(0,-.002),(.05,.010),(.12,.022),(.18,.044),(.26,.066),(.40,.082),(.58,.083),(.72,.076),(.84,.054),(.93,.038),(1,.036)],bot=[(0,-.014),(.04,-.030),(.12,-.050),(.22,-.068),(.38,-.086),(.56,-.086),(.72,-.074),(.84,-.050),(.93,-.036),(1,-.034)],gl=.305,oko=(.135,.016,.0135),pysk=(-.008,.130,.016),LL=118,R=36,dz=1,
 kol=['#262e18','#434e24','#6a7434','#8b9148','#a9ab6c','#d2d1a8','#efeddc'],pl='#6d5433',pd='#8f5a34',pj='#a5763e',ok='#c8a94a',g=(.735,.855,[(.05,.095),(.075,.100),(.085,.080),(.08,.045)]),a=(.755,.865,[(.045,.085),(.065,.090),(.075,.070),(.07,.040)]),br=(.52,.085,.045),pi=(.105,.045,-.35),og=(.125,.13,.18,.075,0),wz='szczupak',zl=.6),
'sum':dict(top=[(0,.012),(.03,.036),(.08,.054),(.15,.070),(.24,.084),(.34,.082),(.50,.066),(.68,.050),(.85,.035),(1,.022)],bot=[(0,-.006),(.02,-.030),(.07,-.056),(.15,-.078),(.26,-.092),(.36,-.090),(.50,-.066),(.68,-.050),(.85,-.034),(1,-.022)],gl=.205,oko=(.066,.034,.0062),pysk=(.000,.060,.010),bl=1,wasy=[(.022,.018,.215,.075,7),(.035,-.040,.050,-.050,3),(.055,-.052,.045,-.045,3)],
 kol=['#15170f','#26281b','#3f3f2b','#5d5a3e','#85805d','#b9b18c','#dcd5b8'],pl='#26271d',pd='#35342a',pj='#3a382b',ok='#b89b52',g=(.275,.315,[(.035,.060),(.045,.052),(.045,.035),(.035,.020)]),a=(.435,.965,[(.03,.062),(.035,.070),(.035,.066),(.02,.045)]),br=(.36,.085,.045),pi=(.115,.06,-.2),og=(.055,.055,.10,-.02,1),wz='marmur',zl=.4),
'mietus':dict(top=[(0,.006),(.03,.028),(.08,.045),(.16,.062),(.27,.076),(.40,.074),(.58,.060),(.76,.044),(.90,.030),(1,.020)],bot=[(0,-.010),(.03,-.034),(.09,-.056),(.18,-.076),(.30,-.090),(.42,-.082),(.58,-.060),(.76,-.043),(.90,-.029),(1,-.020)],gl=.20,oko=(.066,.028,.0110),pysk=(-.010,.060,.012),bl=1,wasy=[(.030,-.040,.010,-.036,4)],
 kol=['#2c2413','#4a3c1e','#6d5a2e','#8c7640','#ac9862','#d3c69a','#ebe4cb'],pl='#4a3d22',pd='#5d4d2c',ok='#a88c4a',g=(.33,.41,[(.03,.055),(.04,.060),(.045,.050),(.04,.030)]),g2=(.43,.955,[(.03,.058),(.035,.062),(.035,.060),(.02,.045)]),a=(.50,.95,[(.03,.050),(.035,.055),(.03,.052),(.02,.040)]),br=(.235,.085,.03),pi=(.11,.055,-.2),og=(.06,.06,.10,-.03,1),wz='marmur',zl=.5),
'wegorz':dict(top=[(0,.003),(.03,.012),(.08,.021),(.15,.027),(.30,.031),(.50,.031),(.70,.028),(.88,.019),(1,.008)],bot=[(0,-.004),(.03,-.014),(.08,-.023),(.15,-.030),(.30,-.035),(.50,-.034),(.70,-.028),(.88,-.018),(1,-.008)],gl=.125,oko=(.032,.0095,.0052),pysk=(-.002,.036,.004),bl=1,
 kol=['#1f2214','#34371f','#50502c','#6f6b3a','#9a9058','#cfc389','#e6ddb4'],pl='#33341f',pd='#5f5735',ok='#b99a4c',g=(.30,1.0,[(.01,.020),(.01,.024),(.012,.024),(.022,.010)]),a=(.43,1.0,[(.01,.018),(.01,.022),(.012,.022),(.022,.010)]),pi=(.05,.028,-.1),og=(.014,.014,.035,-.01,1),zl=.5),
'lin':dict(top=[(0,0),(.03,.042),(.09,.082),(.18,.120),(.30,.152),(.43,.162),(.57,.148),(.72,.115),(.86,.088),(1,.080)],bot=[(0,-.014),(.04,-.052),(.13,-.100),(.28,-.140),(.43,-.150),(.58,-.138),(.73,-.106),(.87,-.083),(1,-.076)],gl=.245,oko=(.092,.030,.0130),pysk=(-.006,.040,.012),LL=100,R=46,wasy=[(.040,-.022,.014,-.022,3)],
 kol=['#1e2410','#333a18','#555626','#7a7232','#9a8a3e','#b9a452','#cdb866'],pl='#2b2e1c',pd='#31331e',ok='#b5301a',g=(.46,.57,[(.03,.135),(.06,.145),(.085,.120),(.09,.075)],0),a=(.69,.77,[(.025,.105),(.055,.115),(.08,.095),(.08,.055)]),br=(.44,.140,.085),pi=(.155,.075,-.25),og=(.125,.125,.18,.018,0),zl=.7),
'karas':dict(top=[(0,0),(.03,.046),(.09,.092),(.17,.142),(.27,.195),(.38,.222),(.50,.212),(.66,.155),(.82,.095),(1,.074)],bot=[(0,-.014),(.04,-.056),(.13,-.112),(.26,-.164),(.41,-.186),(.56,-.170),(.72,-.118),(.87,-.078),(1,-.070)],gl=.255,oko=(.092,.030,.0200),pysk=(-.002,.038,.016),LL=30,R=13,
 kol=['#373c33','#5f6355','#96957c','#b9b59b','#cbc7b0','#dcd9c6','#ebe8da'],pl='#4c5049',pd='#6a655a',ok='#a89a72',g=(.40,.755,[(.04,.120),(.045,.095),(.05,.080),(.055,.050)]),a=(.72,.80,[(.04,.110),(.06,.095),(.07,.070),(.065,.045)]),br=(.43,.135,.07),pi=(.165,.055,-.3),og=(.15,.15,.205,.085,0),zl=.25,rant=.35),
'karp':dict(top=[(0,-.004),(.03,.040),(.09,.086),(.17,.128),(.27,.165),(.38,.178),(.52,.165),(.68,.125),(.84,.084),(1,.070)],bot=[(0,-.022),(.04,-.056),(.13,-.104),(.27,-.144),(.43,-.156),(.58,-.143),(.74,-.104),(.88,-.073),(1,-.066)],gl=.265,oko=(.112,.032,.0135),pysk=(-.018,.048,.010),LL=37,R=12,wasy=[(.030,-.032,.016,-.020,3),(.055,-.036,.024,-.034,4)],
 kol=['#33291a','#574527','#8a6c38','#b18d4c','#c9a968','#dcc790','#ece0bd'],pl='#4c4130',pd='#9a5a30',pj='#8d6a3e',ok='#b98c3a',g=(.40,.745,[(.04,.115),(.045,.085),(.05,.075),(.055,.048)]),a=(.72,.80,[(.04,.110),(.06,.095),(.07,.070),(.065,.045)]),br=(.43,.135,.07),pi=(.17,.06,-.3),og=(.155,.16,.215,.095,0),zl=.7,rant=.45),
'ukleja':dict(top=[(0,.008),(.03,.028),(.10,.052),(.20,.074),(.32,.088),(.46,.090),(.62,.076),(.78,.056),(.90,.043),(1,.039)],bot=[(0,.004),(.03,-.026),(.11,-.066),(.26,-.100),(.43,-.110),(.60,-.096),(.76,-.062),(.90,-.042),(1,-.038)],gl=.20,oko=(.074,.014,.0250),pysk=(.010,.036,.026),LL=50,R=11,
 kol=['#3c5a50','#6d8e84','#b4c5c2','#e0e8e8','#edf1f1','#f5f7f6','#fafaf8'],pl='#9aa093',pd='#bdbfae',g=(.55,.645,[(.07,.125),(.10,.09),(.115,.055),(.12,.032)]),a=(.64,.83,[(.055,.105),(.065,.07),(.06,.045),(.05,.030)]),br=(.44,.090,.04),pi=(.155,.038,-.25),og=(.135,.15,.21,.12,0),zl=0),
}
def gladko(P):
    a=np.array(P,float); f=Pch(np.sqrt(a[:,0]),a[:,1]); n=np.linspace(0,1,1201); y=f(np.sqrt(n)); z=np.concatenate([y[:1]*2-y[400:0:-1],y,y[-1:]*2-y[-2:-402:-1]]); g=gf(z,42)[400:1601]; w_=sm(.04,.14,n); y=y*(1-w_)+g*w_; return lambda x: np.interp(x,n,y)
def rob(id):
    k=K[id]; rng=np.random.default_rng(sum(map(ord,id))*7)
    T=gladko(k['top']); B=gladko(k['bot']); gmax=max([h for f in ('g','g2') if f in k for _,h in k[f][2]]+[0]); tt=np.linspace(0,1,200)
    upv=max(max(T(tt))+gmax*.92, k['og'][0])+.02; dov=max(-min(B(tt))+max(h for _,h in k['a'][2]), k['og'][1], -min(B(tt))+k.get('br',(0,0,0))[1]*.9)+.02
    H=int(np.ceil((upv+dov)*L/16)*16); Y0=int(upv*L); w,h=W*S,H*S; s_=L*S
    yy,xx=np.mgrid[0:h,0:w]; t=(xx/S-X0)/L; v=(Y0-yy/S)/L
    col=np.zeros((h,w,3)); al=np.zeros((h,w)); hb=np.full((h,w),.5)
    def over(c,a,b=None):
        nonlocal col,al,hb
        a=a[...,None]; A=al[...,None]; na=a+A*(1-a); col=np.where(na>1e-4,(c*a+col*A*(1-a))/np.maximum(na,1e-4),col); al=na[...,0]
        if b is not None: hb=hb*(1-a[...,0])+b*a[...,0]
    pl,pd=hx(k['pl']),hx(k['pd']); pj=hx(k.get('pj',k['pd']))
    # --- płetwa: pas promieni od nasady do brzegu
    def pletwa(base,edge,n,c,kol=0,mx=.80,bend=.0,out=False,ciemny=.35,okr=0):
        nu=int(1500*S/2+300); nr=int(700*S/2+100); u=np.linspace(0,1,nu); r=np.linspace(0,1,nr); bx,by=base(u); ex,ey=edge(u); U,R=np.meshgrid(u,r,indexing='ij')
        px=bx[:,None]+(ex-bx)[:,None]*R; py=by[:,None]+(ey-by)[:,None]*R; q=np.sin(R*np.pi)*bend; px=px+q*(ey-by)[:,None]*.5; py=py-q*(ex-bx)[:,None]*.5
        fr=U*n; f=fr-np.floor(fr)-.5; i=np.floor(fr).astype(int)
        if kol: ray=np.exp(-(f/(.10*(1.15-R*.7)))**2); lim=1-.20*(1-np.exp(-(np.abs(f)*2.6)**2)); seg=1
        else:
            sp=.25*sm(.30,.95,R); ray=np.maximum(np.exp(-((f-sp)/(.13*(1.1-R*.5)))**2),np.exp(-((f+sp)/(.13*(1.1-R*.5)))**2)); sp2=.10*sm(.6,1,R); ray=np.maximum(ray,.7*np.exp(-((np.abs(f)-sp-sp2)/.07)**2)*sm(.6,.8,R)); rg=rng.random(n*2+2); lim=1-.016*rg[np.clip((fr*2).astype(int),0,2*n+1)]-.008*np.cos(f*12.6); seg=.88+.12*np.cos(R*nr/ (7.5*S/2))*sm(.2,.5,R)
        nz=gf(rng.random((nu//12+2,nr//12+2)),1.2); nz=zoom((nz-nz.mean())/nz.std(),(nu/nz.shape[0],nr/nz.shape[1]),order=1)[:nu,:nr]; nz=np.pad(nz,((0,nu-nz.shape[0]),(0,nr-nz.shape[1])),'edge')
        C=c*(1.18-.30*R[...,None]*ciemny*2)*(1+.07*nz[...,None]); mem=C*.92+.05; ry=np.clip(C*.66,0,1); CC=mem*(1-ray[...,None]*.75*(seg if kol else seg[...,None]))+ry*ray[...,None]*.75*(seg if kol else seg[...,None]); CC=CC+.16*np.exp(-((f-.22)/.07)**2)[...,None]*(1-R[...,None])*.6
        A=(mx-.06-.34*sm(.1,1,R))*(1-ray)+(.96-.16*R)*ray; A=A*(R<lim)*(1-.25*sm(.9,1,R/np.maximum(lim,.1)))
        ix=((px*L+X0)*S).astype(int).ravel(); iy=((Y0-py*L)*S).astype(int).ravel(); ok=(ix>=0)&(ix<w)&(iy>=0)&(iy<h); id_=(iy*w+ix)[ok]
        cnt=np.bincount(id_,minlength=w*h); g=np.maximum(cnt,1); o=np.stack([np.bincount(id_,(CC[...,j].ravel())[ok],w*h)/g for j in range(3)],-1).reshape(h,w,3); a_=(np.bincount(id_,A.ravel()[ok],w*h)/g).reshape(h,w); b_=(np.bincount(id_,(.35+.4*ray).ravel()[ok],w*h)/g).reshape(h,w)
        m=(cnt.reshape(h,w)>0).astype(float); mm=gf(m,1.1); fil=mm>.25; o=np.where(m[...,None]>0,o,gf(o*m[...,None],(1.1,1.1,0))/np.maximum(mm,1e-3)[...,None]); a_=np.where(m>0,a_,gf(a_*m,1.1)/np.maximum(mm,1e-3)); over(np.clip(o,0,1),a_*fil,b_)
    def wzd(f,gora,n,c,**kw):
        t0,t1,pts=f[0],f[1],f[2]; E=T if gora else B; sg=1 if gora else -1; u_=np.linspace(0,1,len(pts)); DX=Pch(u_,[p[0] for p in pts]); HH=Pch(u_,[p[1] for p in pts])
        def base(u): q=t0+(t1-t0)*u; return q,E(np.clip(q,0,1))-sg*.014
        def edge(u): q=t0+(t1-t0)*u; x=q+DX(u)*(1-(1-u)**9*.0); y=E(np.clip(q,0,1))+sg*HH(u); z=sm(0,.06,u); return q*(1-z)+x*z*1.0+ (1-z)*DX(0)*.72, y*(.0+1)- (1-z)*sg*HH(0)*.10
        pletwa(base,edge,n,c,kol=len(f)>3 and f[3],**kw)
    # ogon
    a1,a2,ln,wc,ok_=k['og']; e1,e2=float(T(1)),float(B(1)); th=lambda u:(u-.5)*2
    def ob(u): return np.full_like(u,.965)+.012*np.cos(th(u)*1.5), e1*.93+(e2-e1)*.93*u
    def oe(u):
        q=th(u)
        if ok_: an=q*1.45; R_=ln; return 1+np.cos(an)*R_*.92, -np.sin(an)*(a1+.02)*1.02
        aq=np.abs(q); x=1+ln-wc*(1-aq**1.35)-.02*sm(.90,1,aq); y=np.where(q<0,a1,a2)*(-np.sign(q))*(aq**.92)*(1-.0*aq); return x,y
    pletwa(ob,oe,30 if not ok_ else 24,k.get('po') and hx(k['po']) or pl*.75+ (pd*.25 if id in('ploc','jaz','krap') else pl*.25),bend=.04,mx=.86)
    if 'g2' in k: wzd(k['g2'],1,int((k['g2'][1]-k['g2'][0])*110)+6,pl)
    wzd(k['g'],1,(13 if id=='okon' else 14) if len(k['g'])>3 and k['g'][3] else int((k['g'][1]-k['g'][0])*95)+4,pl); wzd(k['a'],0,int((k['a'][1]-k['a'][0])*95)+5,pd)
    def para(tb,ln_,sz,ang,c,E=None,vv=None,front=False):
        y0=float(E(tb))+.012 if E is not None else vv; ca,sa=np.cos(ang),np.sin(ang)
        def base(u): return tb+(u-.5)*sz*.55*(1 if E is not None else .1), y0+ (0 if E is not None else (.5-u)*-sz*.6)*1.0+0*u
        def edge(u): q=(u-.5)*2; l_=ln_*(1-.42*sm(-1,1,q)-.10*(q<-.9)); a=ang-q*-.30*(1 if E is not None else .8); return (tb+np.cos(a)*l_+ (u-.5)*sz*.4, y0+np.sin(a)*l_) if E is not None else (tb+np.cos(ang+q*.17)*l_[::-1]*1.0, y0+np.sin(ang+q*.17)*l_[::-1])
        pletwa(base,edge,11,c,mx=.82,bend=-.03,ciemny=.2)
    if 'br' in k: para(k['br'][0],k['br'][1],k['br'][2],-.86,pd,E=B)
    # --- ciało
    tc=np.clip(t,0,1); top,bot=T(tc),B(tc); mid=bot+(top-bot)*.50; hh=np.maximum((top-bot)/2,1e-3); s=(v-mid)/hh
    kon=sm(1.0,1.022,t+ .018*(s**2)); nos=np.where(t<0,9,0); d_edge=(1-np.abs(s))*hh*L*S; mask=np.clip(d_edge+.5,0,1)*(t>=0)*(t<1.03)*(1-kon); mask=np.where(t<.02,mask*1.,mask)
    sc=np.clip(s,-1,1); an=np.arcsin(sc); q=(1-sc)/2*6; cs=np.array([hx(c) for c in k['kol']]); st=np.array([0,.9,1.85,2.8,3.9,5.0,6.0]); C=np.stack([np.interp(q+.25*(noise(h,w,(150,70),rng)-.5),st,cs[:,j]) for j in range(3)],-1)
    big=noise(h,w,(260,120),rng); med=noise(h,w,(60,40),rng); C*=(.90+.14*big+.08*med)[...,None]
    gl=k['gl']; vc=float(B(gl))+.44*float(T(gl)-B(gl)); hg=float(T(gl)-B(gl))/2; tog=gl-.055*np.clip(np.abs(v-vc)/hg,0,1.3)**2.2*(1+.35*(v>vc)); dg=(t-tog)*L*S/2     # + za pokrywą
    body=sm(-1,2,dg); B_=np.full((h,w),.5)
    if not k.get('bl'):
        R=k['R']; LL=k['LL']; tg=np.linspace(gl*.75,1.03,600); hz=(T(np.clip(tg,0,1))-B(np.clip(tg,0,1)))/2; sz=.42+.58*hz/hz.max(); cu=np.concatenate([[0],np.cumsum(1/sz[:-1]*np.diff(tg))]); cu/=np.interp(1,tg,cu)-np.interp(gl,tg,cu); Uc=np.interp(t,tg,cu)*LL; R=k['R']*1.38; Vc=(an/np.pi+.5)*R+.18*np.sin(t*9)
        best=np.full((h,w),1e9); d_=np.zeros((h,w)); ru=np.zeros((h,w)); ci=np.zeros((h,w),int); j0=np.round(Vc)
        for dj in (-1,0,1):
            j=j0+dj; of=.5*(j%2)
            for di in (-1,0,1):
                i=np.round(Uc-of)+di; du=Uc-(i+of); dv=Vc-j; r=np.sqrt((du/1.02)**2+(dv/.98)**2); c=i+of; inn=(r<1)&(c<best); best=np.where(inn,c,best); d_=np.where(inn,1-r,d_); ru=np.where(inn,du,ru); ci=np.where(inn,(i*131+j*977).astype(int),ci)
        rt=rng.random(4096); rr=rt[ci%4096]; r2=rt[(ci*7+13)%4096]; px=L*S/LL*.9; aa=max(.05,1.6/px); vis=sm(3,7,px*1.0)
        ed=np.exp(-(d_/(.10+aa))**2); rim=np.exp(-((d_-.20-aa)/.10)**2); bs=np.exp(-((ru+.15)/.35)**2)
        bo=sm(.2,-.9,sc)   # brzuch: łuski słabiej widać
        C=C*(1+body[...,None]*((rr-.5)*.13*(1-.5*bo)+(.10*rim-.34*ed*(1+k.get('rant',0))*(1-.55*bo)-.10*bs*(sc>-.2)+.05*(ru>.5)))[...,None])
        ir=np.stack([.5+.5*np.cos(6.28*(r2*.5+t*2.2+p)) for p in (0,.33,.67)],-1); C+=body[...,None]*(ir-.5)*.034*(np.exp(-((sc-.15)/.45)**2))[...,None]*(1-.5*k['zl']); C+=body[...,None]*(np.exp(-((sc-.30-.05*np.sin(t*7))/.20)**2)*(.08+.20*rr**2)*(1-.6*ed))[...,None]*np.array([1,.99,.94])
        B_=.5+body*(.30*(ru*.6+.2)-.45*ed+.10*rim)
        # linia boczna: rurka na każdej łusce
        lv=mid+hh*(.16*np.exp(-((t-gl)/.16)) - (.16 if not k.get('dz') and 'wz' not in k else -.10)*np.sin(np.clip((t-gl)/(1-gl),0,1)*np.pi)**.9); dl=(v-lv)*L*S/2; fu=Uc-np.floor(Uc); ld=np.exp(-(dl/1.5)**2)*np.exp(-((fu-.5)/.24)**2)*body; C*=(1-.62*ld)[...,None]; C+=(.22*np.exp(-((dl+2.6)/1.2)**2)*np.exp(-((fu-.5)/.3)**2)*body)[...,None]
    else:
        fine=noise(h,w,(9,8),rng); C*=(.93+.14*fine)[...,None]; lv=mid+hh*.12; dl=(v-lv)*L*S/2; C*=(1-.25*np.exp(-(dl/1.6)**2)*(t>gl))[...,None]; C+=(np.exp(-((sc-.45)/.16)**2)*.13*(.6+.8*med))[...,None]*np.array([.95,1,.95]); B_=.5+.10*(fine-.5)
    wz=k.get('wz')
    if wz=='okon':
        for i,tb in enumerate([.23,.345,.455,.565,.68,.80,.905]): wd=(.022+.006*(i%2))*(1.15-.6*sm(.5,-.7,sc)); x_=t-tb-.012*np.sin(sc*3+i)-.012*(noise(h,w,(50,30),rng)-.5); m=np.exp(-(np.abs(x_)/wd)**2.6)*sm(-.62-.1*(i%2),.1,sc)*.66*body; C=C*(1-m[...,None])+hx('#1f2812')*m[...,None]
    if wz=='sandacz':
        for i in range(10): tb=.27+i*.074; x_=t-tb-.02*(noise(h,w,(40,24),rng)-.5); m=np.exp(-(np.abs(x_)/(.015+.006*rng.random()))**2)*sm(-.15,.55,sc)*(.25+.55*noise(h,w,(36,26),rng))*body; C=C*(1-m[...,None])+hx('#262b1c')*m[...,None]
    if wz=='szczupak':
        M=np.zeros((h,w))
        for i in range(210):
            tb=rng.uniform(.24,.99); sb=rng.uniform(-.55,.72); tv=float(mid[0,min(w-1,int((tb*L+X0)*S))]+hh[0,min(w-1,int((tb*L+X0)*S))]*sb); rx=rng.uniform(.006,.015); x0,x1=int(((tb-.03)*L+X0)*S),int(((tb+.03)*L+X0)*S); y0,y1=max(0,int((Y0-(tv+.015)*L)*S)),int((Y0-(tv-.015)*L)*S); tt_,vv_=t[y0:y1,x0:x1],v[y0:y1,x0:x1]; M[y0:y1,x0:x1]=np.maximum(M[y0:y1,x0:x1],np.exp(-(((tt_-tb)/rx)**2+((vv_-tv-.15*(tt_-tb))/(rx*.45))**2)**1.5))
        M*=.72*body; C=C*(1-M[...,None])+hx('#d3cf8a')*M[...,None]
    if wz=='marmur':
        m=noise(h,w,(70,44),rng)*.6+noise(h,w,(26,20),rng)*.4; d=sm(.50,.66,m)*sm(-.85,0,sc); g=sm(.52,.38,m)*sm(-.9,-.1,sc); C=C*(1-.55*d[...,None])+hx(k['kol'][0])*.55*d[...,None]; C=C*(1-.22*g[...,None])+hx(k['kol'][4])*.22*g[...,None]
    # --- głowa
    if not k.get('bl'):
        hd=1-body; cz=sm(.25,.85,sc); G=(cs[3]*.42+cs[4]*.40+cs[5]*.18)*(1-cz[...,None])+cs[0]*1.15*cz[...,None]; lo=sm(-.35,-.95,sc)[...,None]; G=G*(1-lo)+cs[6]*lo; G*=(.90+.20*med*.5+.10*big)[...,None]
        ang=np.arctan2(v-vc-.02,t-gl+.11); st_=.5+.5*np.sin(ang*46+6*med); op=sm(gl-.085,gl-.060,t+.05*np.clip((v-vc)/hg,-1,1)**2)*hd; G*=(1+op*(.07*(st_-.5)))[...,None]; G+=(op*np.exp(-(((t-gl+.045)/.030)**2+((v-vc-.02)/(hg*.55))**2))*.17)[...,None]*np.array([1,.97,.86])*(.7+.6*med)[...,None]; G+=(hd*np.exp(-(((t-k['oko'][0]-.015)/.040)**2+((v-vc+.004)/(hg*.30))**2))*.10)[...,None]
        po=gl-.082-.045*np.clip((v-vc+.03)/hg,-1.2,1.2)**2; dp=(t-po)*L*S/2; zs=sm(.55,.25,sc); G*=(1-.38*np.exp(-(dp/2.0)**2)*zs*hd)[...,None]; G+=(.10*np.exp(-((dp-3.6)/2.2)**2)*zs*hd)[...,None]; sub=vc-hg*.44+ (t-gl)*.5; G*=(1-.30*np.exp(-(((v-sub)*L*S/2)/1.8)**2)*sm(po,po+.02,t)*hd)[...,None]
        fine=noise(h,w,(6,6),rng); G*=(.955+.09*fine)[...,None]; C=C*body[...,None]+G*hd[...,None]; B_=B_*body+hd*(.56+.05*(fine-.5)-.25*np.exp(-(dp/2.2)**2)*zs)
    else: hd=1-body
    sh=np.exp(-np.clip(dg,0,99)/7)*(dg>0)*.50*sm(.95,.55,np.abs(sc)); C*=(1-sh)[...,None]; li=np.exp(-((dg+3.2)/2.4)**2)*sm(.95,.6,np.abs(sc)); C+=(.11*li)[...,None]; C*=(1-.75*np.exp(-(dg/1.4)**2)*sm(.97,.75,np.abs(sc)))[...,None]; B_-=.4*np.exp(-((dg-1.5)/2.5)**2)
    # czerwonawy odblask pod pokrywą
    C+=(np.exp(-((dg-3)/3)**2)*sm(.2,-.6,sc)*.10)[...,None]*np.array([1,.2,.1])
    # usta
    mv,ml,mo=k['pysk']; tm=np.clip(t/ml,0,1); cv=mv-mo*tm**1.4+.10*mo*np.sin(tm*6); dm=(v-cv)*L*S/2; im=(t<ml)*sm(1.02,.9,t/ml); C*=(1-.88*np.exp(-(dm/1.7)**2)*im)[...,None]; C+=(.13*np.exp(-((dm-4.2)/2.2)**2)*im)[...,None]*np.array([1,.94,.84]); C+=(.10*np.exp(-((dm+4.4)/2.4)**2)*im)[...,None]; C*=(1-.30*np.exp(-(((t-ml-.004)/.006)**2+((v-cv[0,0]*0-(mv-mo)+.006)/.014)**2)))[...,None]; B_-=.4*np.exp(-(dm/2.2)**2)*im
    ox,oy,orr=k['oko']
    nx=ox*.48; ny=float(T(nx))*.58+float(B(nx))*.0; rn=np.hypot((t-nx)/1.3,(v-ny)*1.1)/(.0052 if not k.get('bl') else .0038); C*=(1-.85*np.exp(-rn**4))[...,None]; C+=(.16*np.exp(-((np.hypot((t-nx)/1.3,(v-ny-.0022))/.0068)-1)**2*9))[...,None]*(rn>1)[...,None]
    # światło wypieczone lekko (reszta z silnika gry)
    nz=np.sqrt(np.clip(1-sc**2,0,1)); C*=(.80+.20*nz+.07*sc)[...,None]; C*=(1-.28*np.exp(-d_edge/5))[...,None]
    C*=(1-.10*sm(.9,1,t))[...,None]
    over(np.clip(C,0,1),mask,np.clip(B_,0,1))
    # oko
    r=np.hypot(t-ox,v-oy)/orr; a=np.arctan2(v-oy,t-ox); ok=hx(k.get('ok','#c2b27a')); px=orr*L*S; A=np.clip((1.20-r)*px,0,1); I=ok*(.78+.30*np.sin(a*2+.6)[...,None]*.5)*(1+.16*np.sin(a*37+np.sin(a*11)*3)[...,None]*sm(.45,.9,r)[...,None]); I*=(1-.50*sm(.3,1.0,(v-oy)/orr))[...,None]; I+=(.35*np.exp(-((r-.60)/.07)**2))[...,None]*np.array([1,.86,.5]); I*=(1-.75*sm(.86,1.08,r))[...,None]; I=np.where((r<.56)[...,None],np.array([.025,.025,.03])+.05*sm(-.6,.6,-(v-oy)/orr)[...,None],I); hl=np.exp(-(((t-ox+orr*.24)/(orr*.17))**2+((v-oy-orr*.36)/(orr*.13))**2)**1.5); I=I*(1-hl[...,None])+hl[...,None]; C2=np.where((r>1.0)[...,None],ok*.28,I); ringA=A*(t>-1); over(np.clip(C2,0,1),ringA,np.full((h,w),.75))
    col*=(1-.35*np.exp(-((r-1.30)/.14)**2)*al)[...,None]; col+=(.10*np.exp(-((r-1.52)/.12)**2)*(al>.5)*(v<oy))[...,None]
    # wąsy
    for m in k.get('wasy',[]):
        x0,y0,dx,dy=m[:4]; gr=(m[4] if len(m)>4 else 4)*S/2*.9; u=np.linspace(0,1,900); wx=x0+dx*(u+.15*np.sin(u*5)*u); wy=y0+dy*u+.16*dx*np.sin(u*3.1)*(1 if dy>0 else -.4); M=np.zeros((h,w))
        for x_,y_,q_ in zip(wx,wy,u):
            cx,cy=(x_*L+X0)*S,(Y0-y_*L)*S; rr_=gr*(1-.75*q_)+.7; x1,y1=int(cx),int(cy); z=int(rr_)+3; sl=np.s_[max(0,y1-z):y1+z+1,max(0,x1-z):x1+z+1]; M[sl]=np.maximum(M[sl],np.clip(rr_+.5-np.hypot(xx[sl]-cx,yy[sl]-cy),0,1))
        g=gf(M,1.6); cc=cs[2]*(.55+.75*np.clip(g,0,1))[...,None]; over(np.clip(cc,0,1),M,np.full((h,w),.7))
    # płetwa piersiowa na wierzchu, z cieniem
    if 'pi' in k:
        a0=al.copy(); c0=col.copy(); tb=gl-.012; vb=vc-hg*.50; l_,sz,ag=k['pi'][0],k['pi'][1],k['pi'][2]; col=np.zeros_like(col); al=np.zeros_like(al); hb0=hb.copy(); para(tb,l_,sz,ag,pj,vv=vb); cP,aP=col,al; col,al,hb=c0,a0,hb0; cien=np.roll(gf(aP,5*S/2),(int(5*S/2),int(3*S/2)),(0,1)); col=col*(1-.34*cien*(al>.5))[...,None]; over(cP,aP,np.full((h,w),.72))
    # zmniejszenie
    def dn(a): return a.reshape(H,S,W,S,-1).mean((1,3))
    A=dn(al); P=dn(col*al[...,None])/np.maximum(A,1e-3); fl=gf(P*(A>.02),(3,3,0))/np.maximum(gf((A>.02).astype(float),(3,3,0)),1e-3); P=np.where(A>.02,P,fl); im=np.dstack([np.clip(P,0,1),A]); os.makedirs('dane/ryby',exist_ok=True)
    Image.fromarray((im*255).astype(np.uint8),'RGBA').save(f'dane/ryby/{id}.webp',quality=86,method=6,alpha_quality=88)
    Image.fromarray((dn(hb)[...,0]*255).astype(np.uint8)).resize((W,H)).save(f'dane/ryby/{id}_w.webp',quality=70,method=6)
    n=np.linspace(0,1,41); return dict(W=W,H=H,X0=X0,Y0=Y0,L=L,top=[round(float(x),4) for x in T(n)],bot=[round(-float(x),4) for x in B(n)],oko=k['oko'],gl=gl,dl=round(1+k['og'][2],3),pd=k['pd'],pj=k.get('pj',k['pd']),ok=k.get('ok','#c2b27a'))
if __name__=='__main__':
    f='dane/ryby.json'; J=json.load(open(f)) if os.path.exists(f) else {}
    for i in (sys.argv[1:] or K): J[i]=rob(i); print(i,J[i]['H'],os.path.getsize(f'dane/ryby/{i}.webp')//1024,'KB',flush=True)
    json.dump(J,open(f,'w'),separators=(',',':'))
