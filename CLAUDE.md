# Pychówka: instrukcja dla agenta

Hobbystyczna gra przeglądarkowa 3D (Three.js, bez kroku budowania). Język gry i rozmowy z Janem: **polski**.

## Zasady
1. **Zdjęcia i Street View tylko do podglądu.** Nie wkładamy do repo zdjęć, kadrów z filmów ani tekstur z Google. Wyjątek: zdjęcia, które Jan sam da na tekstury.
2. **Realia mają znaczenie.** Technika pychu, „na ruma”, zaparcie o tył burty, budowa łodzi i nurt mają się zgadzać z tym, co mówi Jan. Zna to miejsce i te łodzie.
3. **Wydajność.** Gra ma działać też na słabszym sprzęcie. Przed zmianą i po niej uruchom `node testy/wydajnosc.mjs`. Punkt odniesienia przy jakości „wysoka”: ok. 0,8-1,1 mln trójkątów i 240-370 rysowań na klatkę.
4. **Po zmianie fizyki lub rzeki** uruchom `node testy/bot.mjs`. Bot ma dopłynąć na każdym układzie dna.
5. **Commity** małe, po polsku: `fizyka: ...`, `grafika: ...`, `rzeka: ...`.

## Układ współrzędnych
Metry. x na wschód, z na południe, nurt płynie na północ (-z). Dziób łodzi to -z. Port i ostroga są na lewym, zachodnim brzegu.

## Kłudzie: fakty od Jana
- Przy samym końcu ostrogi jest 3,5-4 m i tam płynie najszybciej.
- Przez port przepływa trochę wody, ale przy lewym brzegu jest za płytko dla łodzi i wystaje drzewo.
- Na południe od ostrogi biegnie **opaska rzeczna** (nie mówimy „tama”): niski pas białego wapienia, wysoka trawa za koroną, w środku tzw. kwadraty, czyli spokojna woda przedzielona poprzeczkami co ok. 190 m. W kodzie: `DIKE`.
- Pych: górna dłoń z góry na końcu wiosła, zapieramy się. Drąg w trakcie pchania kładzie się coraz ostrzej, to nie jest ruch jak przy wiosłowaniu.
- Burty: dwie dolne deski na zakładkę, trzecia („obszewka”) szersza, do czoła. Wszystkie mają się gładko schodzić z dziobnicą.
- Silnik: dwusuw 8 KM, ok. 19 km/h z prądem i 13-14 pod prąd, zależnie od nurtu, rusza szybko (10 km/h w ok. 3 s). Bieg na dużym gazie ścina klin. Na czapie napis „Kłudzie”, bez znaku firmowego producenta.

- Ryby: w Wiśle jest ich mało, więc zdarzenia są rzadkie (co kilka minut). Boleń uderza głośno na granicy nurtu, kleń cicho cmoka pod brzegiem, szczupak kręci koła w spokojnej wodzie. Żadnych skaczących co chwilę ryb.

## Pych: ruch wiosła
`down` prowadzi pióro nad wodą, potem w dół aż do dna (czas zależy od głębokości), dopiero potem `push`, na końcu `lift` wzdłuż drąga. Dłoń siedzi na końcu sztywnego drąga, ruch wygładza sprężyna `D`.

## Ptaki
Modele i pióra maluje `python ptaki_art/ptaki.py` do `dane/ptaki.json` i `dane/ptaki.webp` (15 postaci, jeden materiał `PM`). `pG()` daje siatkę, `pSied()` siedzącego z ruchem głowy, `nowePtaki()` pliszkę, brodźca, zimorodka, bielika i krzyżówki. Kormoran siedzi na opasce, nie na ostrodze. Śmieszki nurkują obok łodzi, nigdy do niej (`gSafe`). Ma ich być mało. Głosy: `gullVoice()` i `npGlos()`, rzadko.

## Zderzenia
Kamienie ostrogi i opaski trafiają do `ROCKS` razem z siatką. `rocks()` liczy styk z obrysem kadłuba i impuls w punkcie uderzenia (odbicie, obrót, tarcie), `propRock()` sprawdza śrubę. Energia po uderzeniu nie może rosnąć.

## Płycizna na silniku
`sd` w `motor()` mówi, jak głęboko śruba siedzi w piachu (od 60 cm). Silnik podskakuje (`MO.tilt`), obroty skaczą, duży gaz zużywa klin (`MO.wear`), lekki gaz (10-45%) wypłukuje rowek (`G.wash`) i pozwala się wygrzebać.

## Żagiel
`sail()` liczy wiatr pozorny (wiatr minus prędkość łodzi nad dnem), nośność i opór żagla, przechył i dryf. Opór boczny jest pod żaglem o połowę mniejszy, bo dno jest płaskie: na wiatr wychodzi się tylko z pomocą nurtu. Tak ma zostać. Takielunek według zdjęć Jana: grot szerszy u góry, przywiązany linką do masztu, rozprza od dołu masztu do rogu. **Tylko jeden żagiel, bez foka** (życzenie Jana). Wiosło-ster przechodzi nad rufą na burtę skrętu (`SA.flip`). Woda idzie przez burtę dopiero przy ogromnym przechyle, poza tym łódź powoli podcieka do 7%. Zwinięty żagiel zostaje na maszcie w gnieździe, N kładzie maszt (`SA.mast`). Rejka (rozprza) leży po jednej stronie płótna (`SA.rej`); na złym halsie żagiel się o nią łamie i ciągnie o 20% słabiej, V ją przerzuca. Płótno: `zagiel/herb.svg` (własny rysunek według dawnego herbu Solca), faktury: `node zagiel/plotno.mjs`. Test: `testy/zagiel.mjs`.

## Pora roku, pora dnia, pogoda
`SEZ` i `season()` przebarwiają liście, trawę, ziemię i wodę (w marcu śnieg, gołe gałęzie i kra; od marca śmieszka ma ciemny kaptur). `sunAt()` liczy słońce dla 51,2 st. szerokości, nie wpisywać kierunku ręcznie. `PD` i `daytime()` ustawiają światło; po zmianie słońca trzeba wywołać `bakeShadow()`. `weather()`: burza po stronie przeciwnej do słońca, grzmot opóźniony o odległość/343 m/s, deszcz.

## Na ruma
`G.wr`: 0 to długi ruch z wysokim chwytem (szybkość), 1 to krótki, węższy, zaparty o burtę (skręt albo gdy nurt znosi).

## Wnętrze łodzi i łodzie regatowe
`loose()`: wylewka i kubek ślizgają się, zderzają z masztem i burtami. Łodzie regatowe kołyszą się z pociągnięć wioseł i fali (`b.q`), z bliska mają pełny kadłub.

## Dźwięki
Nagrania z ElevenLabs w `dane/dzwieki/`, spis w `dane/dzwieki.json` (`nazwa: [pliki]`; kilka plików = losowy głos). `loop(nazwa, głośność, tempo)` gra pętle (deszcz, wiatr, rzeka, żagiel, silnik_wolny, silnik_gaz), `smp()` pojedyncze. Gdy pliku brak, gra synteza. Silnik: `silnik_wolny` to nagranie wolnych obrotów, a `silnik_2/3/4/gaz` (2000-5000 obr.) są złożone z pojedynczych wybuchów prawdziwego dwusuwa (`pychowka/dwusuw.py`), długości pętli w `PETL`, przejścia w `moSound()`. Dwusuw to czysty, wysoki ton: stukot i szum brzmią jak diesel. Obroty mają narastać płynnie. Synteza tylko, gdy nagrań brak. **Na pełnym gazie idzie równo, bez przerywania.** Wietierok nie ma guzika STOP: gaśnie, gdy manetka zejdzie do oporu (`moOff()`).

## Woda i wiatr
Fale (`wind()` w shaderze, `falStep()` w JS) mają grzbiety w poprzek wiatru i suną zawsze w jedną stronę. Faza liczona jest narastająco: nigdy nie mnożyć czasu przez zmienną prędkość ani kierunek wiatru, bo cała woda zaczyna się bujać. Maszt ugina `mastBend()`. Żagiel układa się na rejce w `mainR()` i nie może jej przenikać; rejka jest stale przywiązana do górnego rogu. M pod żaglem zwija żagiel i przechodzi na silnik.

## Przedmioty na wodzie
`PLY` i `plywa()`: patyki, gałąź, trzcina, piana, liście, bardzo rzadko butelka i puszka. Niesie je `current()`, obraca różnica prądu na końcach, kadłub je odsuwa. `PLW.n` to najwięcej naraz. Jan: **nie przesadzać**. Piany tylko gdzieniegdzie, w głównym nurcie (drobna `flec` i kępki `pi` sprawdzają prędkość prądu); przy łodzi widać falę, a piany prawie wcale. `fuse()` pomija rzeczy niewidoczne i te, które przy starcie stoją w punkcie (0,0), a `RUCH()` chowa je przy liczeniu cienia; inaczej zostają na środku rzeki.

## Stan wody i siła wiatru
`WOD` (0-3 m) to wezbranie: lustro zostaje na y=0, a `stan(W)` opuszcza ziemię i wszystko, co na niej stoi, `depth()` dostaje +W, a `prad()` liczy prąd od nowa (`WF` mówi, ile razy szybciej). Zalany brzeg i krzaki hamują wodę, więc tamtędy da się iść pod prąd na wiośle. Łodzie na brzegu unosi woda, auta pod wodą znikają, zalane ognisko zastępuje latarnia (`LAT`). Zlecenia i regaty zawsze na stanie zwykłym (`naStan(0)`). Więcej śmieci: `PLW`, a pole `fl` w `PLY` mówi, od jakiego stanu rzecz płynie. Bot musi dopłynąć na każdym stanie. Siła wiatru: `WSI`, `WQ`.

## Śryż
`SRY`, `sryz()`: krążki i kasza lodowa, tylko zimą, smugami z nurtem, kadłub je odsuwa. Rysunek z canvasu na dwóch trójkątach; żadnych wielokątów na wodzie (Jan od razu je widzi).

## Woda a wnętrze łodzi
`lid` to niewidzialna pokrywa na otworze kadłuba (tylko głębia, `renderOrder` -1: po wnętrzu, przed wodą). Dzięki niej tafla nie wchodzi do łodzi także przy przechyle. Przezroczyste rzeczy w łodzi mają `renderOrder` -2. Szot puszcza do `SHM` (2 rad), żagiel może pójść przed maszt.

## Ręce
Ramię z dłonią to model MakeHuman (zasoby CC0), buduje go `python ramie/ramie.py <makehuman/data> <faktura skóry>` do `dane/ramie.json`: trzy pozy (`gruby`, `cienki`, `otwarta`), drugi kształt z napiętymi mięśniami, rękaw letni (podwinięty) i zimowy. W grze `dlon()` daje tylko uchwyt, a `ramie()` ustawia pięć kości. `ARe` to napięcie mięśni. `nadg()` pilnuje nadgarstka: chwyt odgięty ok. 15 st., na boki kilkanaście stopni, skręt przedramienia do ok. 75 st.; gdy się nie da, przestawia łokieć, potem kładzie drąg skosem w dłoni, na końcu odwraca chwyt. Kąty sprawdzisz w `__pych.kat`. Gdy brakuje zasięgu, wysuwa się bark (`lokiec()`). Nie wracać do rur i rąk z wzorów.

## Ryby i łowienie
`RY`: 20 gatunków, które dziś się łowi (bez jesiotra i łososia, życzenie Jana), z wymiarami i okresami z rozporządzenia Dz.U. 2023 poz. 1373. `szansa()` liczy gatunek z głębokości, nurtu, kamieni, pory roku i dnia. Obrazy i wypukłość 21 gatunków maluje `python ryby_art/ryby.py [gatunek]` do `dane/ryby/` i `dane/ryby.json` (zarys, łuski według liczby na linii bocznej, płetwy z promieni), `rModel()` robi z tego bryłę, `rUg` ją wygina. `FI.m`: `w` wędka bambusowa z kołowrotkiem o ruchomej szpuli, `s` sum na kwok (seria 3-5 równych uderzeń, potem cisza, przynęta w pół wody, nie zacinać od razu), `n` wybieranie sieci. Drygawica `FI.n`: w nurcie drugi koniec trzyma „kaczor” (beczułka), w wolnej wodzie stoi na kołkach i czeka do rana (`doRana()`). Opis sieci według Bolesława Ślaskiego, „Rybołówstwo i rybołówcy na Wiśle”. Ryb ma być mało: w sieci kilka do kilkunastu, na wędkę branie co 30-75 s w dobrym miejscu.

## Noc i straż
`PD[4]` to noc przy księżycu (`uNo` w niebie: gwiazdy, księżyc, ciemne chmury). Zlecenie „Nocna dryga”: patrol `PAT` ze szperaczem. W nocy pływa się tylko na pychu (silnik zablokowany). Kłusowanie jest tylko w zleceniach i gra mówi wprost, że to nielegalne.

## Dno i wiosło
`slp` to dopuszczalny spadek dna: większość przykos łagodna, miejscami stroma. Na wiośle kreski co 0,5 m od kolców (czerwone co metr) i mokry ślad `MOK`.

## Zima, burza, rzadkie ptaki
Zima to osobna pora roku, przedwiośnie jest bez śniegu. Grzmot przychodzi kilka sekund po błysku. Para ostrygojadów na łasze, bocian czarny w oddali, rzadko. Telefon wczytuje lżejszy silnik `dane/tel_silnik*`. Osady składają wiosła, gdy mijają pychówkę (`b.sh`); wiosłowanie jedną burtą skręca łódź (`b.yr`). Sternik stoi bokiem do drążka, obie dłonie na nim. Kubek jest aluminiowy i opiera się o ucho. Rejka przechodzi razem z żaglem i szotem.

## Schematy napraw
`fixArt(zakładka, krok)` rysuje SVG, części przesuwają się z krokami naprawy.

## Telefon
`COARSE` (dotyk) wczytuje `dane/tel.json` (bez pełnej łodzi), liczy odbicie co drugą klatkę i ma własną drabinkę jakości `QT`. Po zmianie w `dane/lodz.json` zrób na nowo `tel.json`: to ten sam plik bez części `boat`. Teksty z nazwami klawiszy przechodzą przez `kt()`.

## Silnik: podpowiedzi
`moNext()` zwraca następny krok i steruje panelem „Co teraz?”. Po każdej zmianie w logice silnika sprawdź, czy da się skończyć zlecenia, robiąc tylko to, co podpowiada (na poziomie Nauka).

## Modele
`python blender/lodz.py pelny` (pip install bpy pillow, kilka minut), potem `python blender/lekka.py`. Faktury liści: `python blender/liscie.py`. Silnik: `python blender/silnik.py`.

## Pomysły na później
- baty według kroniki budowy, pod żaglami
- droga dalej na południe, do Kłudzie 72 (ok. 600 m od rozwidlenia, teraz poza mapą)
- cofki za ostrogą, dno zmieniające się w trakcie rejsu

## Dno: co mówi Jan
Mapa Deeper od Jana pokazuje tylko trasę, którą pływał z sondą, niebieskie to miejsca niezbadane. **Nie robić wykopanego kanału.** Dno układa `erode()`: plosa i łachy na przemian, między nimi skośne przemiały (`PRZE`, ok. 1,2 m; w nurcie Wisły bywa 0,6-1,3 m), a doły (`DOLY`) są małe: wybój przy końcu ostrogi i pod prawym brzegiem. `RYN` tylko lekko ustawia start nurtu. Przy płaskim piasku płytko, chyba że przykosa.

## Na brzegu i Tigre
E wysiada i wsiada (`LA`, `laStep()`, `grunt()`, `przesz()`), do wody można wejść do pasa. Tigre (`TG`, `tigre/tigre.py`): duży czarny pies Jana, siwa pierś i łapy, biały koniuszek ogona. W łodzi stoi, siedzi albo leży na dziobie, na brzegu biega za Janem, wywęszy czarny dąb. `tigre/` korzysta z funkcji z `dlonie/dlonie.py`.

## Lewe interesy
`INT`: czarny dąb i bimber, tylko jako zlecenia. Gra zawsze mówi, że to nielegalne. Żadnych przepisów na bimber. Kasa w `localStorage.pychowka_kasa`.

## Noc
Osady nie pływają w nocy. `NW` to wędkarz na silniku, który może przeciąć sieć. Gwiazdy z katalogu Hipparcos (`dane/gwiazdy.json`, przez d3-celestial, BSD-3-Clause, © 2015 Olaf Frohn), ustawia je `gwiazdy()` dla 51,2 st. i pory roku, księżyc w pełni stoi naprzeciw słońca. Nie rysować gwiazd losowo.

## Błystka
Przynęta `w`: spacja zwija, puszczona opada (`blystka()`), biją tylko drapieżniki z `BLY`.

## Koniki i przepływanka
`KO`: koniki łapie się na łące (`KO.c`, wybierana sama: z dala od domów, drzew i drogi), zapas w `localStorage.pychowka_koniki`. Przynęta `k` to przepływanka (`przepl()`): gęsie pióro (`piorko`), spływ do 30 m, kleń bierze dopiero dalej od łodzi, krótkie przytrzymanie prowokuje.

## Wiosło i ręce
Wewnętrzna ręka trzyma poprzeczkę, zewnętrzna drąg, ręce się nie krzyżują. `zaBurta()` pilnuje, żeby drąg nie przechodził przez kadłub (`KADL`: połowa szerokości łodzi).

## Płoszenie ptaków
`ploszenie()`: każdy siedzący ptak zrywa się przed człowiekiem, psem i łodzią (odległości w `LOT[..].b`), odlatuje i wraca, gdy jest spokój.

## Sierść Tigre
`futro()`: 9 warstw włosków nad skórą (na telefonie tylko faktura). Czarny, matowy, połysk mały.

## Policja i epilogi
Po kontroli policja odpływa (`PAT.spo`), nie znika. Patrol to policja (`polG`): biała łódź z kabiną i silnik **czterosuwowy** (`czterosuw()`), nigdy dźwięk Wietieroka. Gdy szperacz złapie, `dowody()` sprawdza, co jest w łodzi: bez sieci, ryb i skrzynek tylko pouczenie. Inaczej `epiStop()`: trzy wybory (przyznać się, kręcić, uciekać) i epilog zależny od liczby wpadek (`KART`). Każdy kończy się zdaniem, czym to grozi naprawdę.

## Wylewanie
B: `wylej()`. Połówka gretingu (`grat`, wycięta z siatki łodzi) idzie na przód, prawa ręka czerpie z zęzy i wylewa za burtę (`WB`, klatki w `wylDraw()`).

## Czarny dąb: animacje
`kopStep()` to jeden sztych łopatą (8 sztychów odkopuje), `dabDraw()` odsłania pień, sypie hałdy, wiąże liny i turla dąb do wody (`INT.tw` 0-1, 7,5 s).

## Dzienna dryga
Łatwe, legalne zlecenie bez policji, można na silniku (`FI.dz`).

## Sieć: oczko i pauza
Jadro ma 70 mm (`OCZ`). `oczko()` liczy, czy ryba tej długości zostaje (obwód ok. 1,25 obwodu oczka), `PLA` to gatunki, które plączą się większe, `WIS` to częstość w Wiśle (najwięcej leszcza, miętus prawie nigdy). Przy każdej rybie gra staje (`siecPokaz()`, `karta()` z wagą i opisem), spacja idzie dalej. W testach `window.auto_ = 1` wyłącza pauzę.

## Czołówka
O w nocy: 10 s światła, potem 8 s przerwy, policja ją widzi do 110 m (`CZO`, światło liczy `lit()` z `uCp`, `uCd`).

## Wieś
Układ domów, dróg, kapliczki i wiat według Street View (tylko podgląd). `DS` to domy, `RD` drogi, `KAPL` kapliczka, `WIAT` wiata turystyczna na skarpie. Faktury maluje `python wies_art/tekstury.py` do `dane/wies/`, nic z Google. Siatki są zlewane, nowy dom dokładać przez `dom()`. Okna świecą w nocy.

## Przeszkody
`PRZQ` to lista tego, przez co nie da się przejść (domy, płoty, wiaty, łodzie, auta). `przesz()` zatrzymuje człowieka, `tigreKrok()` prowadzi psa dookoła, `tigreSkok()` wskakuje do łodzi. Nowy przedmiot na brzegu trzeba tam dopisać.

## Pych według filmu Jana
Start ok. 25-30° od pionu z dłonią nad głową, koniec ok. 65° z dłonią przy pasie. Pchnięcie ok. 1,4 s, powrót 1,1 s. Dłoń startowa najwyżej 1,76 m, wyżej rękaw zasłania łódź.

## Koniki: pomoc
Strzałka z odległością (`#konk`) i dźwięk z właściwej strony. `koAnim()`: chwyt, obejrzenie w dłoni, pudełko.

## Wylewka
Rozcięty niebieski pojemnik po oleju, 3 l, bez znaku firmowego. Nie przechodzi przez maszt ani burty.

## Wybieranie sieci
`siecRece()`: ręka za ręką, nigdy jak korbą. Karta ryby: płaski rysunek, waga, długość, łacina, jak poznać (`OPR`).

## Dźwięki brzegu i Tigre
`hau()`, `warcz()`, `tigreGlos()`: szczeka na osady i dużą rybę, warczy na policję i obcych, po kąpieli się otrzepuje, rzadko. `tlo()` to odgłosy wsi, głośniejsze blisko. Kroki zależą od podłoża (`naPlycie()`).

## Drzewa
Osiem typów w `DGT`, gałązki i kora z `dane/drzewa*.webp` (`python drzewa_art/drzewa.py`). `zasiej()` nie może zmieniać liczby wywołań `rnd()`, bo przesunie cały świat.

## Opaska i nurt przy niej
`narzut()` to kanciasty łamany wapień, trawa kępami, wierzby tu i ówdzie, z umiarem. `przyOp()` i `NOP`: przy opasce woda niesie szybciej (4-5 km/h), w kwadratach stoi. `nurt(p)` w shaderze rysuje wiry i zmarszczki. Prawy brzeg to szeroka jasna plaża z lasem (według filmów Jana).

## Chodzenie
`grunt()` zna też płyty (`twarde()`), więc stopy i łapy się nie zapadają. Po kamieniach (`kamStep()`) idzie się wolniej, Shift grozi potknięciem, mokry kamień jest śliski. Łapy Tigre ustawia `psieLapy()`: stęp na cztery takty, kłus po przekątnej, łapa na ziemi stoi w miejscu.

## Podpowiedzi i atlas
Na poziomie Nauka każde zlecenie musi prowadzić krok po kroku: `qNext()`/`rqNext()` (panel), `CEL` (strzałka), `PRZ_` (przepis przed startem). Nowe zlecenie dopisać we wszystkich trzech miejscach. Atlas (`wiedza.js`): ryby, ptaki `PTK`, historie `HIS`. Fakty osobno, żart osobno (klasa `zart`).

## Zlecenia na ryby
Lista `RQ`, złowione w `FI.zlo`.

## Osady
Łodzie regatowe są tylko w regatach i w „Dniu regat” (`REG`), nigdy w zleceniach.

## Wiatr i żagiel
„Bezwietrznie” to osobna siła wiatru, zlecenia bez żagla są ciche (`CISZA`). `saBok` trzyma żagiel na burcie i ostrzega przed przerzuceniem. Zwinięty żagiel jest nawinięty na rejkę i stoi pionowo przy maszcie.

## Słaby sprzęt
`?grafika=mini|lekka|pelna` albo przycisk „Sprzęt”. `MINI` nie ma lustra wody i cieni ruchomych.

## Wiosło
Jesion (shader w `mo`), nigdy żółta sosna.

## Kontrola przed wysłaniem
`testy/kontrola/kontrola.sh` puszcza wszystkie testy i wypisuje OK albo BŁĄD: bot na 6 układach dna, zlecenia, telefon, liczba trójkątów, osady, konsola oraz `katy.mjs`, który mierzy nadgarstki i przedramiona w 13 scenach (nadgarstek do 38/30 st., skręt do 95). Ścieżki w skrypcie są z katalogu roboczego, w innym miejscu trzeba je poprawić. Nic nie wysyłać, gdy jest BŁĄD.

## Łokieć i dłonie
`lokiec()` zgina rękę (zasięg do ok. 0,86-0,93 długości), uniesiony łokieć idzie w bok. `osDo()` ustawia oś chwytu prostopadle do przedramienia (korbka, lina, podbierak). Na ruma górna dłoń zostaje przed twarzą, nigdy za głową.

## Auta
`python auta_art/auta.py` robi nadwozia z przekrojów i faktury (`dane/auta.*`), bez znaków firmowych. Stoją pochylone zgodnie z terenem.

## Działki
`plac()` wyrównuje teren pod każdym domem z `DS` i dookoła. Nowy dom sam dostaje równy plac; domki i kapliczkę dopisać w `PLC`.

## Liny i dryga w łodzi
`lina()` to skręcana lina jako rura, `zwis()` daje zwis, `krag()` zwój, `cumy()` wiąże łodzie w zatoce. `kopa` to dryga składana w harmonijkę: pławy po jednej stronie, ciężarki po drugiej. Sieć wchodzi od wody, przechodzi przez dłonie i schodzi do łodzi, obok silnika.

## Szkwały
`szkw()` liczy ten sam szum co shader wody, więc ciemna łata i podmuch przychodzą razem. `naWiatr()` pcha łódź bez żagla (dryf ok. 3% prędkości wiatru); kto pracuje wiosłem, trzyma łódź.

## Nęta i podbierak
C: kula tonie 0,55 m/s, nurt ją znosi (`netaZnos()`), zapach ciągnie się z prądem (`netaW()`), więcej niż 4 kule szkodzą. Ryba powyżej 0,9 kg wymaga podbieraka (`podbierz()`), zbyt silna odjeżdża.

## Podłoże i woda z bliska
`python teren_art/teren.py` maluje `dane/teren.webp` (RGB trawa z liśćmi, A piasek). `ziemiaKadr()` rysuje tylko widoczne kawałki ziemi. W `nurt()` nie obracać układu według kierunku prądu: przy zmiennym kierunku robią się promieniste smugi.

## Telefon na brzegu
Po wyjściu z łodzi `brzegUI()` chowa przyciski łodzi i pokazuje gałkę (`GA`, lewy kciuk, płynna prędkość), „Biegnij” i duży przycisk akcji (`#ta`: do łodzi, łap konika, kop, weź skrzynkę). Prawy kciuk rozgląda się. Palce są rozróżniane po `pointerId`. Test prawdziwym dotykiem: `testy/kontrola/telb.mjs [pion]`.

## Cuma i kotwica
`KT` (`t`: '' wolna, 'c' cuma, 'k' kotwica), fizyka w `kotStep()`, rysunek i ręce w `kotDraw()`, klawisz U i przycisk. Kotwica trzyma za dziób, więc łódź sama staje pod prąd; lina to ok. 4 głębokości (5-24 m), krótsza orze dno, między kamieniami trzyma mocniej i trudniej puszcza. Cuma trzyma za rufę przy paliku. Wolne pływanie i zlecenia z portu zaczynają się na brzegu (`naBrzegStart()`), wysiadając łódź cumuje się sama. Nie dotyczy regat, żagla i dziennej drygi. Testy, które mają zacząć w łodzi, ustawiają `window.wLodzi_ = 1`. Testy: `kot.mjs`, na telefonie `telk.mjs [pion]`. Załogi osad (`ZAL`) muszą być niewidoczne razem z łodziami, inaczej stoją w punkcie (0,0) na środku rzeki.

## Ułożenie pióra
Jan: przy pychu pióro stoi **wzdłuż burty**, dopiero na ruma **w poprzek**. Pilnuje tego `PIO` (obrót drąga wokół osi, płynnie), poprzeczka obraca się razem z piórem. Kontrola mierzy oba kąty.

## Ciało przy wiośle
`cialo()` skręca tułów i podaje go za dłonią (`CIA`), a dłoń z drąga przesuwa się bliżej ciała. Ramię ma mieć ok. 30-40 cm; gdy rośnie, popraw postawę, nie rozciągaj ręki.

## Łowienie: metody i skrzynka
`lowienie.js`. Metody `MET` (`FI.met`): `p` przepływanka z gęsim piórem, `g` gruntówka z ciężarkiem i dzwonkiem, `z` żywiec, `w` błystka, `s` sum na kwok. Przynęty `PNE`, upodobania ryb w `RY[..].pr`. Menu z obrazkami: `skrzyn()` (L, w trakcie Q), rysunki SVG własne w `PNR`. Rzut: `rzutMoc()`, `rzutPusc()`. Branie: najpierw skubnięcia (`q.sk`, czas ujemny), potem wzięcie. Hol: `holW()` liczy napięcie w kg (żyłka jako sprężyna, szpula z hamulcem `FI.ham`, masa i siła ryby), stany `FI.stan`: ucieczka, na ciebie, muruje, trzepie, skok, opor, odpoczynek. Testy: `low.mjs` (automat na 6 zestawach), `lowt.mjs [pion]` (telefon).

## Łowienie z brzegu
`zbrzegu.js`: ten sam silnik co w łodzi. `nbW()` na czas obliczeń podstawia człowieka za łódź (`G.p`, `G.yaw`, `fw`, `rt`), `nadWoda()` szuka wody w zasięgu 8 m. Bez kwoka i drygi. Test: `brz.mjs`.

## Tor dłoni
W pychu dłoń idzie od ciała (`CIA.vt`): z wysokości oczu do biodra, najwyżej ok. 70 cm przed człowiekiem, a pióro wynika z długości drąga i głębokości. Na wędce prawa dłoń trzyma nad kołowrotkiem, lewa przy korbce. Po konika człowiek się schyla. Kadry ruchu: `film.sh` (w katalogu roboczym).

## Grafika z Blendera
Jak w dużych grach: gęsty model, render w Cycles, w grze prosta siatka z fakturą i mapą normalnych.
- Gałązki i świerk: `python drzewa_art/galazki.py`, potem `python drzewa_art/zloz.py` (składa atlas i korę). Telefon: `dane/tel_drzewa*.webp` bez map normalnych.
- Dachówka, eternit, tynk: `python wies_art/dachy.py`.
- Światło nieba na wsi (`aoMap`, drugi układ UV): `wies_art/eksport.py`, `node eksport.mjs`, `wies_art/swiatlo.py`. **Powtórzyć po każdej zmianie w domach, płotach i drogach**, inaczej gra je pominie (komunikat w konsoli).
- Cudze zasoby tylko CC0/MIT/BSD i wpis w `ZASOBY.md`.
