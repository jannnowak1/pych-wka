# Kontrola całej gry: bash kontrola.sh  -> lista OK / BŁĄD. Uruchamiać po każdej większej zmianie.
cd /home/claude/pychowka; o=/tmp/kon; mkdir -p $o
(for t in t11:bot:290 mq:mq:250 lew:lew:200 tel:tel:150; do IFS=: read a b c <<<$t; timeout $c node ${a/kotk/kot}.mjs >$o/$b 2>&1; done) &
(for t in zag:zag:220 sie:sie:200 perf:perf:150 kam:kam:120 reg:reg:120 ch:ch:120 katy:katy:240 kotk:kot:330 telk:telk:200 low:low:420 lowt:lowt:150 brz:brz:200; do IFS=: read a b c <<<$t; timeout $c node ${a/kotk/kot}.mjs >$o/$b 2>&1; done) &
wait
python3 - <<'P'
import re,json
R=lambda n:open('/tmp/kon/'+n).read(); zle=0
def t(n,ok,op=''):
    global zle; zle+=not ok; print(('OK   ' if ok else 'BŁĄD ')+n,op)
b=[json.loads(l) for l in R('bot').splitlines() if l.startswith('{')]; t('bot dopływa na 6 układach dna',len(b)==6 and not any(q['on'] for q in b),[q['t'] for q in b])
z=re.findall(r'^\[(\d+)\] (\w+) (\d+)s',R('zag'),re.M); t('zlecenia pod żaglem',len(z)==4 and all(q[1]=='OK' for q in z),z)
m=R('mq'); m=m[m.find('lowi'):]; t('leszcz, boleń, sandacz',m.count(': OK')==3,re.findall(r'(\w+): (OK|NIE) (\d+)s',m))
l=R('lew'); t('czarny dąb i bimber','Zrobione: Czarny dąb' in l and 'Zrobione: Bimber' in l)
t('nocna dryga','Zrobione: Nocna dryga' in R('sie'))
p=[int(a) for a in re.findall(r'trójkątów (\d+)',R('perf'))]; t('trójkąty na ekranie do 1900 tys.',p and max(p)<1900,p)
k=R('tel'); t('telefon startuje','lvl' in k and 'ERR ' not in k,re.findall(r'(\d+) tys',k))
t('kamienie: krok pewny, bieg grozi upadkiem',R('kam').count('krok')==2 and all(' potkniec 0 ' in l for l in R('kam').splitlines() if 'krok' in l))
g=R('reg'); t('osady tylko w regatach','wolne false' in g and 'zlecenie false' in g and 'dzien regat true' in g and 'regaty true' in g)
h=[l for l in R('katy').splitlines() if l.startswith('kat ')]; bad=[l for l in h if 'ZLE' in l]; t('nadgarstki i przedramiona w granicach',bool(h) and not bad,f'{len(h)-len(bad)}/{len(h)} '+' | '.join(bad)[:900])
q=R('kot'); pr=re.findall(r'st\., w 20 s ruszyla ([\d.]+)',q); ka=re.findall(r'pod prad (\d+) st',q)
t('kotwica trzyma, dziób pod prąd, da się wyciągnąć',len(pr)==4 and max(map(float,pr))<2.5 and max(map(int,ka))<25 and 'NaN true' not in q,[pr,ka])
g_=re.search(r'PIORO pych (\d+).*ruma (\d+)',q); t('pióro: pych wzdłuż burty, na ruma w poprzek',bool(g_) and int(g_[1])<15 and int(g_[2])>75,g_ and g_.groups()); t('start na cumie i podpowiedzi','Wsiądź do łodzi: E' in q and q.count('wsiadl true')==5); t('nic nie stoi w punkcie (0,0)','(0,0): 0' in q)
q=R('telk'); t('telefon: wejście, cuma, kotwica dotykiem',all(a in q for a in ('START LA 1 KT c','PO WEJSCIU LA 0 KT c','PO ODCUMOWANIU LA 0 KT  ','KOTWICA LA 0 KT k','Wybierasz')))
q=R('low'); L_=[l for l in q.splitlines() if l.startswith('LOW ')]; t('wędkarstwo: 6 zestawów łowi i holuje',len(L_)==6 and all('"hole":["' in l for l in L_),[re.sub(r' \{.*?"zac":(\d+).*',r' \1',l) for l in L_]); q=R('lowt'); t('telefon: skrzynka, rzut i hol','"splyw","hol"' in q,'')
q=R('brz'); t('łowienie z brzegu',len([l for l in q.splitlines() if l.startswith('BRZEG ') and '"hole":["' in l])>=2,[l[:60] for l in q.splitlines() if l.startswith('BRZEG')])
e=[(n,l[:140]) for n in ('bot','zag','mq','lew','sie','tel','perf','kam','reg','ch','katy','kot','telk','low','lowt','brz') for l in R(n).splitlines() if re.search(r'^ERR |TypeError|ReferenceError|NaN(?! false)|THREE\.',l)]; t('brak błędów w konsoli',not e,e[:4])
print('RAZEM BŁĘDÓW:',zle)
P
