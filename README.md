# Ropa Brent, złoty i koszt paliwa w 2026 r.

Projekt w dwóch częściach:

1. **Analiza w Pythonie** \- jak cena ropy Brent łączy się z kursami EUR/PLN i USD/PLN w 2026 r. (korelacje, korelacja krocząca, szoki geopolityczne, decyzje RPP jako dodatek).  
2. **Model w Excelu** \- projekt fikcyjnej firmy transportowej: w jaki sposób roczny koszt paliwa zależy od ceny ropy, kursu walutowego USD/PLN i skali floty.

Pierwsza część projektu dostarcza dane rynkowe i kontekst, a część 2 przekłada je na budżet firmy.

---

# Część 1\. Analiza Brent vs kursy walut (Python)

**Pytanie badawcze:** jak kurs złotego (EUR/PLN i USD/PLN) wiąże się z ceną ropy Brent i decyzjami RPP w 2026 roku?

Skrypt: kursy\_dane.py \- sprawdzenie danych.

Skrypt: brent.py \- właściwa analiza (pandas, matplotlib). Okres analizy: 02.01.2026 \- 10.11.2026.

Uruchomienie: pip install -r requirements.txt; najpierw kursy_dane.py (tworzy data/kursy_clean.csv), potem brent.py.

## Hipotezy

| \# | Hipoteza | Wynik |
| :---- | :---- | :---- |
| 1 | Dzienne zmiany Brent mają większy związek (większą wartość bezwzględną korelacji) z USD/PLN niż z EUR/PLN, bo ropa jest wyceniana w dolarach i zależy od sytuacji na świecie, a nie tylko w Europie. | Kierunek jest zgodny z hipotezą (0,148 vs 0,133), ale różnica jest bardzo mała. |
| 2 | Gdy zmienność jest niska, korelacja krocząca zmienia się w wąskim przedziale, a gdy jest wysoka, znacząco się waha. | Korelacja jest niestabilna (od \-0,16 do 0,59), ale w dużej części to szum statystyczny i pojedyncze skrajne dni. Zależność od poziomu zmienności nie była testowana w tej analizie. |
| 3 | W dni posiedzeń RPP średnia wartość bezwzględna zmiany EUR/PLN i USD/PLN jest większa niż w pozostałe dni, bo informacje z posiedzenia mogą być niespodzianką dla rynku. | Nie potwierdzona (patrz sekcja o RPP). |

&nbsp;

Przed analizą zakładałam też, że zależność zmienia się w czasie pod wpływem czynników politycznych, kryzysów i nieprzewidzianych zdarzeń na świecie, a reakcja na RPP zależy od tego, czy decyzja jest zaskoczeniem.

## Dane

| Źródło | Plik | Zawartość |
| :---- | :---- | :---- |
| FRED (DCOILBRENTEU) | data/DCOILBRENTEU.csv | dzienne ceny Brent (USD/baryłkę) |
| NBP, tabela A (API) | data/kursy\_clean.csv | kursy średnie EUR/PLN i USD/PLN |

&nbsp;

Kursy pobrane z API NBP dla zakresu 01.01.2026 \- 12.11.2026

USD/PLN:

[https\://api.nbp.pl/api/exchangerates/rates/a/usd/2026-01-01/2026-11-12/?format=json](https://api.nbp.pl/api/exchangerates/rates/a/usd/2026-01-01/2026-11-12/?format=json)

EUR/PLN:

[https\://api.nbp.pl/api/exchangerates/rates/a/eur/2026-01-01/2026-11-12/?format=json](https://api.nbp.pl/api/exchangerates/rates/a/eur/2026-01-01/2026-11-12/?format=json)

&nbsp;

**Przygotowanie danych**

- Połączenie po dacie (merge, how="inner"). Odpadają dni z polskimi świętami, w których nie ma kursu NBP.  
- Notowania Brent nie są publikowane w weekendy i brytyjskie dni świąteczne, bo seria jest powiązana z kalendarzem brytyjskim. Dlatego w serii jest 5 pustych wartości: 03.04 (Good Friday), 06.04 (Easter Monday), 04.05 (Early May Bank Holiday), 25.05 (Spring Bank Holiday) i 31.08 (Summer Bank Holiday). 01.01.2026 również jest pominięty.  
- Braków nie wypełniałam, tylko usunęłam te wiersze po sprawdzeniu przyczyny. Po czyszczeniu brak braków w każdej kolumnie.  
- Dodane kolumny: brent\_PLN (Brent × USD/PLN), brent\_EUR, dzienne zmiany procentowe (pct\_change).

**Brent w złotych \- przykład (10.11):** 90,16 USD/bbl × 3,9099 \= 352,52 zł za baryłkę. Ropa może tanieć w dolarach i kosztować w złotych tyle samo, jeśli dolar drożeje (przykładowo: 85,98 USD × 4,10 = 352,52 zł).

&nbsp;

## Metoda

1. **Korelacja poziomów** i **korelacja dziennych zmian**. Poziomy cen mogą dawać pozorną korelację przez wspólny trend, dlatego główne wnioski opierane są na zmianach.  
2. **Korelacja krocząca** w oknie 30 notowań dla Brent vs USD/PLN i Brent vs EUR/PLN, ze strefą szumu ±2/√30 ≈ ±0,36.  
3. **Szoki geopolityczne** naniesione na wykres korelacji kroczącej (z oknem 30 notowań po szoku).  
4. **Test odporności:** jak zmienia się korelacja krocząca, gdy z danych usunie się 3 dni z największym ruchem Brent.  
5. **Decyzje RPP** (dodatek): porównanie wartości bezwzględnej kursów w dniach posiedzeń (d i d+1) ze zwykłymi dniami.

## Wyniki

### Korelacje w całym okresie

| Miara | Brent vs USD/PLN | Brent vs EUR/PLN |
| :---- | :---- | :---- |
| Poziomy cen (korelacja poziomów) | 0,494 | \- |
| Dzienne zmiany (korelacja zmian) | 0,148 | 0,133 |
| Brent w PLN vs kurs (zmiany) | 0,252 | 0,215 |

&nbsp;

- Korelacja poziomów jest umiarkowana i dodatnia, ale częściowo może wynikać ze wspólnego dryfu serii w badanym okresie.  
- Korelacja zmian jest słaba i dodatnia. Dzienne wahania Brent i kursów są ze sobą powiązane w niewielkim stopniu, a związek jest podobny dla obu walut.  
- Brent w PLN koreluje z kursami mocniej, ale nadal słabo. Wzrost wynika częściowo z konstrukcji (brent\_PLN \= brent\_usd × USD\_PLN, więc kurs jest w tej serii zawarty z definicji), więc nie jest to dodatkowy dowód powiązania.  
- Największe ruchy dzienne Brent: \+18,02% w dniu 02.10.2026 i \-15,43% w dniu 17.04.2026.  
- Korelacja nie dowodzi zależności przyczynowej. Wynik dotyczy okresu 02.01.2026 \- 10.11.2026.

### Wykres porównawczy:
![Brent, EUR/PLN i USD/PLN – serie przeskalowane do 100](data/wykres_porownawczy.png) 

*Opis: Wszystkie serie przeskalowano tak, by 1 stycznia \= 100\. Brent zmieniał się bardzo mocno: w kwietniu osiągnął ok. 220 (ponad dwukrotnie więcej niż na starcie), w czerwcu spadł do ok. 110, w październiku wrócił do ok. 210-220, a pod koniec okresu spadł do ok. 145\. Kursy walut zmieniały się znacznie mniej (USD/PLN w przedziale ok. 97-110, EUR/PLN ok. 100-105). Na wykresie widać też wspólny trend wzrostowy złotowych kursów w drugiej połowie roku, dlatego do analizy używam zmian dziennych, a nie poziomów.*

### Wykres zmian dziennych:
![Dzienne zmiany procentowe](data/wykres_zmian_dziennych.png)


*Opis: Brent zmienia się zwykle w granicach kilku procent dziennie, z pojedynczymi skrajnymi dniami (+18% w październiku, \-15% w kwietniu). Kursy walut ruszają się o rząd wielkości mniej (EUR/PLN zwykle poniżej ±0,5%, USD/PLN poniżej ±1%). Największe skoki kursów przypadają na początek marca, czyli ten sam moment, w którym mocno wzrósł Brent.*

### Wykres rozrzutu - zmiany dzienne Brent vs kursy:

![Zmiany dzienne Brent vs kursy walut](data/scatter\_zmian.png)
*Opis: Punkty tworzą chmurę wokół zera bez wyraźnej linii trendu, co odpowiada słabej korelacji (0,148 dla USD/PLN i 0,133 dla EUR/PLN). Kilka skrajnych punktów, np. 03.03 (USD/PLN ok. \+2,1% przy Brent \+7,8%), ma duży wpływ na wynik. Wzór jest podobny dla obu walut.*

### Korelacja krocząca (30 notowań)

![Korelacja krocząca zmian dziennych Brent vs kursy walut](data/korelacja_kroczaca.png)

*Opis:  Korelacja Brent z kursami zmienia się w czasie: jest wysoka (ok. 0,4-0,6) w marcu oraz od maja do połowy czerwca, a od lipca do października oscyluje blisko zera. Szare pasmo oznacza strefę szumu (±0,36), w której wartości trudno odróżnić od zera. Pomarańczowe linie i pasy to szoki geopolityczne oraz okna 30 notowań po nich, a szare linie przerywane to posiedzenia RPP. Obie pary walutowe zmieniają się bardzo podobnie.*

**Wydarzenia w tle** (źródła: PolskieRadio24, TVN24, XTB, Reuters, Oninvest):

| Data | Wydarzenie | Brent | USD/PLN |
| :---- | :---- | :---- | :---- |
| 02-03.03 | Pierwsze sesje po ataku USA i Izraela na Iran (28.02) | \+8,3% i \+7,8% | \+0,7% i \+2,1% |
| 08.04 | Zawieszenie broni USA-Iran | \-11,65% | \-1,08% |
| 17.04 | Iran: Ormuz otwarty | \-15,43% | \-0,20% |
| 05-06.05 | Deeskalacja konfliktu USA-Iran zmniejszyła ryzyko blokady Ormuzu \- obniżona premia za ryzyko w cenie Brent i osłabienie dolara. Utrzymanie stóp NBP (3,75%) dodatkowo wspierało złotego.&nbsp; | \-7,8% i \-9,4% | \-0,2% i \-1,1% |
| 13.07 | Doniesienia o wznowieniu starć USA-Iran (eskalacja od 08.07) | \+9,8% | \-0,47% (EUR/PLN \-0,42%) |
| 02.10 | Skok Brent na rynku fizycznym (Dated Brent \+18,02%), podczas gdy kontrakty futures taniały po doniesieniach o możliwym uwolnieniu rezerw przez Europę pod presją Waszyngtonu. | \+18,02% | \+0,31% |
| 05.10 | Poniedziałek po weekendzie (3-4.10) \- brak eskalacji w weekend; spadek paniki podażowej i realizacja zysków po piątkowym rajdzie; korekta notowań. | \-7,38% | \+0,60% |

&nbsp;

**Interpretacja okien wokół szoków**

- **Marzec:** skok korelacji zaczyna się 02.03 i 03.03, czyli na pierwszych sesjach po ataku z 28.02. Brent rósł wtedy o 8,3% i 7,8%, a USD/PLN o 0,7% i 2,1%. Ropa i dolar reagowały na ten sam szok w tym samym kierunku, więc korelacja rośnie.&nbsp;
  
- **Maj:** 05.05 i 06.05 Brent spadł o 7,8% i 9,4%, a USD/PLN o 0,2% i 1,1%. Ruchy były zgodne, więc korelacja wzrosła z 0,14 (05.05) do 0,59 (12.05), głównie dzięki nowym dniom wchodzącym do okna. Dodatkowo 08.05 z okna wypadł 23.03 (Brent \-12,4%, USD/PLN \+0,7%, ruchy przeciwne), co podniosło korelację z 0,33 do 0,48. Po usunięciu trzech największych dni z okna (17.04, 23.03, 08.04) skok w dniu 06.05 jest nawet większy (0,13 → 0,40), więc wychodzenie dużych dni z okna nie tłumaczy początku wzrostu.&nbsp;
  
- **Lipiec:** 13.07 Brent wzrósł o 9,8%, a USD/PLN spadł o 0,47% (EUR/PLN o 0,42%). Duży ruch ropy w przeciwną stronę niż kurs obniża korelację. Dodatkowo 10.07 kurs ruszył się bez udziału ropy (USD/PLN \+0,88%), więc przyczyn spadku korelacji w tym okresie trzeba szukać w dniach ok. 09-13.07.&nbsp;
  
- **Październik:** 02.10 Brent wzrósł o 18,02%, a USD/PLN tylko o 0,31%, więc złoty niemal nie zareagował i korelacja zostaje przy zerze. 05.10 Brent spadł o 7,38% przy USD/PLN \+0,60%.&nbsp;

**Wniosek końcowy \- korelacja krocząca**

- Korelacja jest niestabilna: USD/PLN od \-0,16 (08.09.2026) do 0,59 (12.05.2026), EUR/PLN od \-0,13 do 0,59. Obie pary walutowe zmieniają się podobnie.  
- Przy oknie 30 notowań błąd standardowy korelacji to ok. 0,18, więc wartości w przedziale ±0,36 są trudne do odróżnienia od zera. Minimum (-0,16) mieści się w tej strefie, więc ujemna korelacja nie jest odróżnialna od zera. Tylko okres wokół maksimum (0,59) wyraźnie wychodzi ponad strefę szumu.  
- Wahania to więc w dużej części szum statystyczny  i pojedyncze skrajne dni, a nie zmiana reżimu. Strefa jest orientacyjna, bo zwroty mają grube ogony.  
- Zbieżność z posiedzeniami RPP jest widoczna (duże zmiany blisko posiedzeń w marcu i maju oraz po posiedzeniu w lipcu, ale też w terminach bez posiedzeń, np. w drugiej połowie marca i w połowie czerwca), ale nie dowodzi wpływu RPP. RPP zbiera się co miesiąc, więc prawie każda zmiana wypada blisko jakiegoś posiedzenia, a w marcu skok korelacji poprzedza posiedzenie.

### Rola decyzji RPP

Początkowo zakładałam, że decyzje RPP będą jednym z głównych czynników wyjaśniających ruchy złotego. Po wstępnej analizie skupiłam się jednak na szokach geopolitycznych, bo to one wyraźniej zmieniały korelację Brenta z kursami. Reakcję na RPP sprawdziłam jako dodatek (10 posiedzeń; sierpniowe, niedecyzyjne z 25.08 pominęłam). W 2026 r. (do 10.11) stopy zmieniono raz: obniżka o 0,25 pkt proc. 04.03. Pozostałe posiedzenia zakończyły się bez zmian. Przy jednej zmianie stóp nie da się osobno ocenić reakcji na decyzje zaskakujące.

&nbsp;

| Grupa | USD/PLN średnia | USD/PLN mediana | EUR/PLN średnia | EUR/PLN mediana |
| :---- | :---- | :---- | :---- | :---- |
| Dzień RPP (d) | 0,397% | 0,154% | 0,183% | 0,106% |
| Dzień po (d+1) | 0,149% | 0,088% | 0,124% | 0,140% |
| Zwykły dzień (194) | 0,393% | 0,318% | 0,162% | 0,120% |

Ruchy USD/PLN w dniu posiedzenia były podobne do zwykłych w ujęciu średniej (0,40% vs 0,39%) i mniejsze w ujęciu mediany (0,15% vs 0,32%), a w dniu następnym mniejsze w obu miarach. Dla EUR/PLN różnice są niewielkie. Największe ruchy w dniach RPP (06.05 i 04.11) zbiegły się z gwałtownymi zmianami ceny Brenta, więc trudno je przypisać samej decyzji. Próbka to tylko 10 posiedzeń, dlatego traktuję wynik ostrożnie, jako brak dowodów na szczególną reakcję, a nie dowód jej braku.

## Wnioski z części 1

- Dzień po dniu Brent i kursy są powiązane słabo (ok. 0,15).
- W 2026 r. ruchy złotego wydają się bardziej związane z wydarzeniami globalnymi niż z decyzjami RPP.  
- Ropa i kurs USD/PLN nie są niezależne. W scenariuszach Excela wysoki Brent warto łączyć ze słabszym złotym, tak jak w październiku 2026.

## Ograniczenia części 1

- `pct_change()` po usunięciu świąt liczy zmianę względem „poprzedniego wiersza", który bywa sprzed kilku dni. Część zmian dziennych obejmuje więc więcej niż jeden dzień.  
- Brent z FRED to cena z innej godziny niż fixing NBP, więc część zależności dzień w dzień jest niesynchroniczna.  
- Kurs NBP (tabela A) jest ustalany przed ogłoszeniem decyzji RPP, więc reakcję widać dopiero w d+1.  
- Jeden rok danych i mała próbka dni RPP. Opis szoków geopolitycznych jest kontekstem do wykresu, a nie testem przyczynowości.

## Pliki wynikowe

Wykres porównawczy \- wykres\_porownawczy.png (serie przeskalowane do 100),  
Wykres zmian dziennych \- wykres\_zmian\_dziennych.png,&nbsp;  
Wykres rozrzutu \- scatter\_zmian.png,&nbsp;  
Korelacja krocząca \- korelacja\_kroczaca.png.

---

# Część 2\. Model kosztu paliwa \- fikcyjna firma transportowa (Excel)

Model w Excelu, który pokazuje, **jak roczny koszt paliwa firmy transportowej zależy od ceny ropy Brent i kursu USD/PLN** \- oraz jak ta zależność wypada na tle innych źródeł niepewności (przebieg, zużycie paliwa).

**Plik:** model\_kosztu\_paliwa.xlsx

## Główny wniosek
Przy założeniach modelu roczny koszt paliwa wynosi ok. 11,3 mln zł. Wykres tornado pokazuje, że:

| Zmienna (jedna naraz) | Zmiana kosztu rocznego |
| :---- | :---- |
| Przebieg miesięczny ±20% (8-12 tys. km) | ok. ±2,26 mln zł |
| **Zużycie paliwa ±10%** | **ok. ±1,13 mln zł** |
| Cena ropy Brent: zakres średnich miesięcznych z 2026 r. (ok. −26% … +37%) | od ok. −0,91 do +1,32 mln zł |
| Kurs USD/PLN: zakres średnich miesięcznych z 2026 r. (ok. −9% … 0%) | od ok. −0,31 do +0,01 mln zł |

**Największy wpływ na koszt ma skala floty: przebieg (±2,26 mln zł). Wahania Brenta z 2026 r. dają rozstęp (ok. 2,2 mln zł) zbliżony do zmiany zużycia o ±10%, a kurs USD/PLN ma najmniejszy wpływ. Wniosek dotyczy modelu ze stałą marżą rafineryjną i pass-through = 1 (patrz Ograniczenia): gdyby marża rosła razem z ropą, wpływ Brenta byłby większy.**

Dwa scenariusze oparte na danych rynkowych z 2026 r.: ropa w górę 12,64 mln zł (+11,6%) i ropa w dół 10,20 mln zł (−9,9%).

## Założenia firmy transportowej

| Parametr | Wartość | Uwagi |
| :---- | :---- | :---- |
| Liczba pojazdów | 40 |  |
| Przebieg miesięczny na pojazd | 10 000 km | uśrednione wypowiedzi kierowców (zwykle 8-12 tys. km, zależnie od tras lokalnych i międzynarodowych); założenie |
| Zużycie paliwa | 33 l/100 km | logifie.com (zużycie ciągników siodłowych w Europie) |
| Cena bazowa diesla | 7,72 zł/l brutto | stan na 10.11.2026, czyli koniec okresu danych |
| Brent bazowy | 90,16 USD/bbl | z analizy (10.11.2026) |
| USD/PLN bazowy | 3,9099 | z analizy (10.11.2026) |
| Litry na baryłkę | 159 |  |

&nbsp;

Jak to działa

```
Brent w zł/l        = Brent (USD/bbl) × USD/PLN ÷ 159
Cena netto w mies. t = cena bazowa netto + pass-through × (Brent zł/l w mies. t - Brent zł/l bazowy)
Koszt                = litry × cena netto
```

Brent bazowy w zł/l (10.11.2026): 90,16 × 3,9099 ÷ 159 = 2,2171 zł/l.

- Cena bazowa netto \= średnia cena detaliczna diesla z 10.11.2026 (7,72 zł/l brutto) ÷ 1,08 \= ok. 7,148 zł/l. Firma odlicza VAT, więc budżet liczy ceny netto.  
- Koszt roczny \= 12 × litry miesięczne × (cena bazowa netto \+ pass-through × (Brent zł/l w scenariuszu \- Brent zł/l bazowy)).  
- **Pass-through \= 1**: akcyza, opłata paliwowa i opłata emisyjna są stałe w zł/l, a VAT jest odliczany, więc zmiana kosztu ropy w zł/l przenosi się na cenę netto w całości. Wartości poniżej 1 oznaczałyby opóźnienia i zmiany marży rafineryjnej. To założenie, a nie wynik estymacji.  
- Litry miesięcznie \= 40 pojazdów × 10 000 km × 33 l/100 km \= 132 000 l.

**Struktura ceny diesla (10.11.2026, 7,72 zł/l brutto)**

| Składnik | zł/l | Reaguje na ropę? |
| :---- | :---- | :---- |
| Cena produktu bez podatków (ok. 70%) | 5,375 | tak (zależy od ropy i marży rafinerii) |
| Akcyza | 0,880 | nie (stała w zł/l) |
| Opłata paliwowa | 0,454 | nie (stała w zł/l) |
| Opłata emisyjna | 0,080 | nie (stała w zł/l) |
| Marża stacji | 0,359 | nie (założona jako stała) |
| VAT 8% | 0,572 | odliczany przez firmę |

### Składniki ceny detalicznej na podstawie danych oraz wykresu. 
![Wykres składowych ceny detalicznej](data/e_petrol_on_skladowe.png)

Źródło: [https\://www\.e-petrol.pl/notowania/pomocne-informacje/podzial-skladnikow-cen-paliw](https://www.e-petrol.pl/notowania/pomocne-informacje/podzial-skladnikow-cen-paliw)

&nbsp;


## Arkusze

| Arkusz | Co zawiera |
| :---- | :---- |
| `Założenia` | wszystkie dane wejściowe, struktura ceny diesla, źródła |
| `Dane_rynkowe` | średnie miesięczne Brent i USD/PLN z 2026 r. (kontekst do scenariuszy) |
| `Budżet` | koszt paliwa w 12 miesiącach, test kontrolny |
| `Scenariusze` | scenariusz bazowy, ropa w górę, ropa w dół (lista rozwijana steruje Budżetem) |
| `Tabela wrażliwości` | roczny koszt przy zmianie Brent i USD/PLN o ±30% / ±9% |
| `Tornado` | porównanie wpływu czterech zmiennych \+ wykres |

&nbsp;

**Tabela wrażliwości:** roczny koszt paliwa (zł) przy zmianie Brent (wiersze) i USD/PLN (kolumny) względem bazy z 10.11.2026. Kurs USD/PLN w 2026 r. (średnie miesięczne) mieścił się w przedziale ok. \-9% … 0% względem bazy, więc prawa część tabeli to scenariusze spoza doświadczenia 2026\. Brent w 2026 r.: ok. \-26% … \+37%. Pass-through \= 1,0.

## Kontrole poprawności

- Założenia\!B30: suma składników ceny \= cena detaliczna brutto.  
- Budżet\!C12: w scenariuszu bazowym cena w modelu \= cena bazowa.  
- Scenariusze\!B13: koszt w Budżecie \= koszt wybranego scenariusza.  
- Tornado\!B4: koszt bazowy w Tornado \= koszt roczny w Budżecie (scenariusz bazowy).

## Ograniczenia

- Przebieg (8-12 tys. km) pochodzi z wypowiedzi kierowców w internecie \- nie da się go dokładnie zweryfikować,  dlatego jest przyjęty w modelu jako założenie.  
- Pominięty crack spread: Brent to ok. 41% (2,22 z 5,375 zł/l) ceny hurtowej bez podatków, a reszta zależy od marży rafineryjnej, której model nie zmienia.  
- Marża stacji jest wyliczona jako reszta i stała w zł/l. Pass-through jest stały i bez opóźnień.  
- Obniżona akcyza na diesel (880 zamiast 1160 zł/1000 l) i VAT 8% obowiązują od 3.10.2026 do końca 2026 r. (wg Interii). Budżet obejmuje 12 miesięcy, więc po powrocie akcyzy do poprzedniego poziomu cena netto wzrosłaby o ok. 0,28 zł/l, czyli o ok. 0,44 mln zł rocznie (+3,9%). Model tego nie uwzględnia.
- Brak sezonowości: zużycie paliwa jest uznane jako stałe w ciągu roku.  
- Cena bazowa to średnia ze stacji. Flota może kupować taniej (rabaty, karty paliwowe), więc koszt może być lekko zawyżony.  
- Dane z listopada 2026 w `Dane_rynkowe` są niepełne (7 notowań). Dane od 02.01.2026 do 10.11.2026.

## Możliwe rozszerzenia

- Estymacja pass-through z historycznych cen hurtowych (z odjęciem akcyzy i opłaty paliwowej obowiązujących w danym dniu \- w serii jest skok 3.10.2026).  
- Scenariusz powrotu akcyzy po 2026 r.  
- Miesięczna ścieżka Brent i kursu zamiast stałych wartości w 12 miesiącach.

---

## Źródła

- FRED (DCOILBRENTEU) i NBP (tabela A, API) \- notowania Brent, EUR/PLN i USD/PLN (części 1 i 2).  
- NBP \- harmonogram posiedzeń RPP z 2026 r. i komunikaty po posiedzeniach.  
- PolskieRadio24, TVN24, XTB, Reuters, Oninvest \- wydarzenia geopolityczne w tle.  
- Orlen \- archiwum hurtowych cen paliw, olej napędowy Ekodiesel (cena z 10.11.2026).  
- e-petrol \- podział składników cen paliw, wykres podziału składników cen paliw.  
- autokatalog.pl \- średnie ceny paliw na stacjach 10.11.2026.  
- Interia \- obniżka VAT na paliwa do końca 2026\.  
- Zużycie paliwa: logifie.com (zużycie ciągników siodłowych w Europie).  
- Przebieg miesięczny: komentarze kierowców.

*Firma i dane o flocie są fikcyjne, stworzone na potrzeby projektu. Model ma charakter edukacyjny i nie jest prognozą cen paliw.*
