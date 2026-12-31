# Pychówka: Kłudzie

Symulator pływania pychówką po Wiśle, w przeglądarce. Stoisz na rufie i odpychasz się wiosłem pychowym od dna, a gdy go nie sięgasz, wiosłujesz „na ruma”. Nurt znosi i obraca łódź, a głębokość poznajesz dopiero, gdy zagruntujesz. Złota polska jesień, stary port w Kłudziu.

**Graj:** https://jannnowak1.github.io/pych-wka/

## Sterowanie
| Klawisz | Działanie |
| --- | --- |
| Spacja lub W | przytrzymaj: pych. Puść, gdy pasek jest na żółtym polu |
| A, D | zaparcie wiosła za tył burty: skręt. Puść na żółtym polu i powtórz |
| S | przytrzymaj: odepchnięcie w tył |
| Mysz | przeciągnij, żeby się rozejrzeć |

### Silnik
Na pawęży wisi stary dwusuw 8 KM. **M** przełącza wiosło i silnik.

| Klawisz | Działanie |
| --- | --- |
| P | gruszka: podpompuj benzynę |
| C | ssanie, potrzebne na zimnym |
| Spacja | linka: nawiń na koło, potem naciśnij i puść na żółtym |
| G | bieg. Tylko na małym gazie, inaczej zetnie klin |
| W, S | gaz. Zimny odpala na zielonym polu START, ciepły z gazem prawie zdjętym |
| A, D | ster |
| X | stop |
| R | naprawa: klin, pływak, iglica, świece |
| I | instrukcja: budowa, odpalanie, jazda, objawy, naprawy |
| Esc | przerwa, powrót albo od nowa |

W menu „Silnik: zlecenia” czeka sześć zadań z silnikiem, cztery z żaglem i trzy poziomy: **Nauka** prowadzi krok po kroku, **Pomocnik** podpowiada na żądanie, **Majster** zostawia cię z instrukcją. W regatach jest tylko wiosło.

### Żagiel
**Z** stawia i zwija żagiel rozprzowy z fokiem. **S** wybiera szot, **W** luzuje, **A** i **D** to wiosło jako ster, **spacja** podwiosłowuje, **B** wylewa wodę wylewką. Zwiniesz tylko łopoczący żagiel. Kierunek wiatru i porę dnia ustawiasz w menu.

## Telefon
Na telefonie gra włącza lżejszy obraz i sterowanie dotykiem: strzałki pod lewym kciukiem, pych, linka i suwak gazu pod prawym. Najwygodniej w poziomie. Android przechodzi na pełny ekran sam. Na iPhonie otwórz link w Safari i wybierz Udostępnij, potem „Do ekranu początkowego”.

„Grafika” w menu przełącza jakość; tryb auto sam ją obniża, gdy gra zwalnia.

## Gdy chodzi wolno
W menu na dole widać liczbę klatek i nazwę karty. Jeśli to karta zintegrowana albo jej brak, włącz w przeglądarce przyspieszenie sprzętowe i ustaw dla niej w Windows „Wysoka wydajność”. Pomaga też „Lekka grafika”.

## Uruchomienie u siebie
Gra wczytuje pliki obok siebie, więc potrzebuje prostego serwera:
```
python -m http.server 8000
```
i adres http://localhost:8000

## Co jest w środku
- `index.html`: cała gra. Najważniejsze części: silnik rzeki, fizyka łodzi, regaty, potok obrazu
- `dane/`: łódź, wiosło i dłonie (siatki i tekstury z Blendera), faktury liści i trawy
- `blender/`: skrypty, które to wszystko budują
- `testy/`: bot przepływający trasę i pomiar kosztu klatki
- `vendor/`: three.js 0.170 (MIT)

## Silnik rzeki
Dno nie jest narysowane. Po każdym wezbraniu symulacja liczy przepływ po dnie, nurt niesie piasek i buduje łachy, przykosy i przemiały, a opadająca woda je rozcina. Na stałe wpisane są: dół 3,5-4 m i bystrze przy końcu ostrogi, zatoka z łodziami i płycizna przy lewym brzegu. To nie jest mapa prawdziwych głębokości i nie nadaje się do żeglugi.
