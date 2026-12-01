import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


brent = pd.read_csv(DATA_DIR / "DCOILBRENTEU.csv", na_values=".", parse_dates=[0])
brent.columns = ["date", "brent_usd"]


print("Head", brent.head())

print("Empty values", brent.isna().sum()) #sprawdzenie ilości braków: 5
print(brent[brent["brent_usd"].isna()]) #sprawdzenie, które rekordy są puste:
#Brak notowań Brent w weekendy i brytyjskie święta (03.04, 06.04, 04.05, 25.05, 31.08); 01.01 też pominięty

kursy = pd.read_csv(DATA_DIR / "kursy_clean.csv", parse_dates = ["effectiveDate"])
kursy = kursy.rename(columns={"effectiveDate" : "date"})
brent_kursy = brent.merge(kursy, on="date", how = "inner") #inner merge

#sprawdzenie, ile wierszy odpada
check = brent.merge(kursy, on ="date", how = "outer", indicator=True)
print(check["_merge"].value_counts())
print(check[check["_merge"] != "both"])
print(brent_kursy.head())
#odpadają wiersze z polskimi świętami, o których była mowa wcześniej
#w kolumnie bren_usd nadal pozostają braki w postaci NaN, wynikające z braku notowań (związek z kalendarzem brytyjskim)

brent_kursy = brent_kursy.dropna(subset =["brent_usd"]) #usunięcie wierszy, w których brakuje notowań brent
brent_kursy = brent_kursy.reset_index(drop=True) #zachowanie indeksu ciągłego


print(len(brent_kursy)) #ile wierszy zostało po czyszczniu 

print(brent_kursy.isna().sum()) #kontrola braków - 0 w każdej kolumnie

brent_kursy["brent_PLN"] = (brent_kursy["brent_usd"] * brent_kursy["USD_PLN"]).round(2)
brent_kursy["brent_EUR"] = ((brent_kursy["brent_usd"] * brent_kursy["USD_PLN"]) / brent_kursy["EUR_PLN"]).round(2)

print(brent_kursy[["date", "brent_usd", "USD_PLN", "brent_PLN"]].head())


#zmiana procentowa względem poprzedniego notowania

brent_kursy["zmiana_procentowa"] = brent_kursy["brent_usd"].pct_change()
print(brent_kursy.head(10))

#korelacja

dane = brent_kursy.set_index("date")[["brent_usd", "EUR_PLN", "USD_PLN", "brent_PLN"]]
zmiany = dane.pct_change().dropna()
print(zmiany.corr())




#korelacja poziomów: 0,494
print("Korelacja poziomów \n", brent_kursy["brent_usd"].corr(brent_kursy["USD_PLN"]))

#korelacja zmian: 0,148
print("Korelacja zmian \n", zmiany["brent_usd"].corr(zmiany["USD_PLN"]))

#korelacja poziomów: 0,494, umiarkowana, dodatnia. Częściowo może wynikać ze wspólnego dryfu obu serii w badanym okresie.
#korelacja zmian: 0,148, słaba, dodatnia. Codzienne wahania ceny Brent i kursu USD/PLN są ze sobą powiązane w niewielkim stopniu
#wniosek: dane nie wskazują na silny związek dzień po dniu. Korelacja nie dowodzi zależności przyczynowej. Wynik dotyczy okresu 02-01-2026 - 10-11-2026.

#wykres porównawczy

skala = dane/dane.iloc[0] * 100 #każda seria zaczyna od 100

nazwy = {
    "brent_usd": "Brent (USD)",
    "EUR_PLN": "EUR/PLN",
    "USD_PLN": "USD/PLN",
}

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), sharex=True,
                               gridspec_kw={"height_ratios": [2, 1]})

# wykres górny: Brent
ax1.plot(skala.index, skala["brent_usd"], color="tab:blue",
         linewidth=1.5, label=nazwy["brent_usd"])
ax1.axhline(100, color="gray", linewidth=0.8, linestyle="--")
ax1.set_ylabel("Brent (start = 100)")
ax1.legend(loc="upper right")
ax1.grid(alpha=0.3)

# wykres dolny: waluty
for kolumna in ["EUR_PLN", "USD_PLN"]:
    ax2.plot(skala.index, skala[kolumna], linewidth=1.5, label=nazwy[kolumna])
ax2.axhline(100, color="gray", linewidth=0.8, linestyle="--")
ax2.set_ylabel("Kursy (start = 100)")
ax2.set_xlabel("data")
ax2.legend(loc="upper left")
ax2.grid(alpha=0.3)

fig.suptitle("Brent, EUR/PLN i USD/PLN w 2026 r. (1 stycznia = 100)", fontsize=14)
plt.tight_layout()
plt.savefig(DATA_DIR / "wykres_porownawczy.png", dpi=150)
plt.close()


#wykres zmian dziennych
fig, axes = plt.subplots(3, 1, figsize=(14, 8), sharex=True)
for ax, kol in zip(axes, ["brent_usd", "EUR_PLN", "USD_PLN"]):
    ax.plot(zmiany.index, zmiany[kol] * 100, linewidth=0.8)
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.set_ylabel(f"{nazwy[kol]} (%)")
    ax.grid(alpha=0.3)
axes[-1].set_xlabel("data")
fig.suptitle("Dzienne zmiany procentowe w 2026 r.", fontsize=14)
plt.tight_layout()
plt.savefig(DATA_DIR / "wykres_zmian_dziennych.png", dpi=150)
plt.close()


print("Największy wzrost Brent:", zmiany["brent_usd"].idxmax().date(), round(zmiany["brent_usd"].max() * 100, 2), "%")
print("Największy spadek Brent:", zmiany["brent_usd"].idxmin().date(), round(zmiany["brent_usd"].min() * 100, 2), "%")

#korelacje zmian - porównanie

print("Brent vs EUR/PLN:   ", zmiany["brent_usd"].corr(zmiany["EUR_PLN"]))
print("Brent vs USD/PLN:   ", zmiany["brent_usd"].corr(zmiany["USD_PLN"]))
print("Brent PLN vs USD/PLN:", zmiany["brent_PLN"].corr(zmiany["USD_PLN"]))
print("Brent PLN vs EUR/PLN:", zmiany["brent_PLN"].corr(zmiany["EUR_PLN"]))

#wykres rozrzutu - dzienne miany Brent vs kursy walut

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].scatter(zmiany["USD_PLN"] * 100, zmiany["brent_usd"] * 100, alpha=0.5)
axes[0].set_xlabel("USD/PLN - zmiana dzienna (%)")
axes[0].set_ylabel("Brent USD - zmiana dzienna (%)")
axes[1].scatter(zmiany["EUR_PLN"] * 100, zmiany["brent_usd"] * 100, alpha=0.5)
axes[1].set_xlabel("EUR/PLN - zmiana dzienna (%)")
for ax in axes:
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.axvline(0, color="gray", linewidth=0.8)
    ax.grid(alpha=0.3)
fig.suptitle("Wykres rozrzutu: zmiany dzienne Brent vs kursy")
plt.tight_layout()
plt.savefig(DATA_DIR / "scatter_zmian.png", dpi=150)
plt.close()

#Brent vs EUR/PLN: 0,133, vs USD/PLN: 0,148. Brent PLN: 0,215 / 0,252 - wyższe z konstrukcji (brent_PLN = brent_usd * USD_PLN).


#korelacja krocząca 
#daty posiedzeń RPP

daty_rpp = pd.to_datetime(["2026-01-14", "2026-02-04", "2026-03-04", "2026-04-09", "2026-05-06",
        "2026-06-02", "2026-07-08" , "2026-09-09", "2026-10-07", "2026-11-04"])

#w sierpniu odbywało się jednodniowe posiedzenie niedecyzyjne - 25-08-2026. z tego powodu, nie będzie uwzględniane na wykresie
#(źródło nbp.pl)

kroczaca_usd = zmiany["brent_usd"].rolling(30).corr(zmiany["USD_PLN"])
kroczaca_eur = zmiany["brent_usd"].rolling(30).corr(zmiany["EUR_PLN"])

kor = pd.concat([kroczaca_usd, kroczaca_eur], axis=1, keys=["usd", "eur"]).dropna()
rpp = daty_rpp[(daty_rpp >= kor.index.min()) & (daty_rpp <= kor.index.max())]

fig, ax = plt.subplots(figsize=(16,5))
ax.plot(kor.index, kor["usd"], linewidth=1.5, label="Brent vs USD/PLN")
ax.plot(kor.index, kor["eur"], linewidth=1.5, label="Brent vs EUR/PLN", alpha=0.7)

# RPP jako tło (szare)
for i, d in enumerate(rpp):
    ax.axvline(d, color="gray", linestyle="--", alpha=0.5,
               label="Posiedzenie RPP" if i == 0 else None)

# kontrola: największe dni Brent (do uzupełnienia opisów tła)
print(zmiany["brent_usd"].abs().nlargest(5).index.date)


#wydarzenia geopolityczne w tle - rozwinięcie opisu w readme
# szoki: data pierwszego dnia ruchu -> opis
szoki = {   # data: (opis, czy zacieniować okno 30 notowań)
    "2026-03-02": ("Atak USA i Izraela na Iran", True),
    "2026-04-08": ("Zawieszenie broni USA-Iran", False),
    "2026-04-17": ("Iran: Ormuz otwarty", False),
    "2026-05-05": ("Sygnały porozumienia USA-Iran", True),
    "2026-07-13": ("Eskalacja USA-Iran (od 08.07)", True),
    "2026-10-02": ("Dated Brent >120 USD (rynek fizyczny)", False),
}
for i_s, (d, (opis, okno)) in enumerate(szoki.items()):
    d = pd.to_datetime(d)
    i = zmiany.index.get_loc(d)
    koniec = zmiany.index[min(i + 29, len(zmiany) - 1)]   # ostatni dzień, w którym szok jest w oknie
    if okno:
        ax.axvspan(d, koniec, color="orange", alpha=0.10,
                   label="Okno 30 notowań po szoku" if i_s == 0 else None)
    ax.axvline(d, color="darkorange", linewidth=2,
               label="Szok geopolityczny" if i_s == 0 else None)
    ax.text(d, 0.97, opis, transform=ax.get_xaxis_transform(),
            rotation=90, va="top", ha="right", fontsize=8)

ax.set_xlim(kor.index.min(), kor.index.max())

ax.axhline(0, color="black", linewidth=0.8)
ax.axhspan(-0.36, 0.36, color="gray", alpha=0.12, label="strefa szumu (±2/√30)")
ax.set_ylabel("Korelacja (okno 30 notowań)")
ax.set_xlabel("data")
ax.set_title("Korelacja krocząca zmian dziennych Brent vs kursy walut w 2026 r.")
ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=9)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(DATA_DIR/"korelacja_kroczaca.png", dpi = 150)
plt.close()

#kontrola: 3 największe zmiany (wartość bezwzględna) Brent w oknie 30 notowań kończącym się w dniu RPP (+ USD/PLN tego dnia).

for d in ["2026-03-04", "2026-05-06", "2026-07-08"]:
    d = pd.to_datetime(d)
    okno = zmiany.loc[:d].tail(30)[["brent_usd", "USD_PLN"]] * 100
    print(d.date())
    print(okno.loc[okno["brent_usd"].abs().nlargest(3).index].round(2))


#reakcja kursu: dzień RPP (d) vs następny dzień (d+1)
wiersze = []
for d in daty_rpp:
    if d not in zmiany.index:
        print(d.date(), "- brak notowania w zmiany")
        continue
    i = zmiany.index.get_loc(d)
    if i + 1 >= len(zmiany):
        continue
    for przes, nazwa in [(0, "d"), (1, "d+1")]:
        dzien = zmiany.index[i + przes]
        wiersze.append({
            "rpp": d.date(), "dzien": nazwa, "data": dzien.date(),
            "brent_%": round(zmiany.loc[dzien, "brent_usd"] * 100, 2),
            "usd_pln_%": round(zmiany.loc[dzien, "USD_PLN"] * 100, 2),
            "eur_pln_%": round(zmiany.loc[dzien, "EUR_PLN"] * 100, 2),
            "kor_usd": round(kroczaca_usd.get(dzien, float("nan")), 3),
        })
print(pd.DataFrame(wiersze).to_string(index=False))

#sprawdzenie ruchu złotego w dniach posiedzenia RPP
grupa = pd.Series("zwykły dzień", index=zmiany.index)
for d in daty_rpp:
    if d in zmiany.index:
        i = zmiany.index.get_loc(d)
        grupa.iloc[i] = "RPP (d)"
        if i + 1 < len(zmiany):
            grupa.iloc[i + 1] = "RPP+1 (d+1)"

abs_zm = zmiany[["USD_PLN", "EUR_PLN"]].abs() * 100   # wartość bezwzględna zmiany w %
wynik_rpp = abs_zm.groupby(grupa).agg(["mean", "median", "count"]).round(3)
print(wynik_rpp)

# RPP: wątek dodatkowy, wniosek w README
# Wniosek: |zmiana| USD/PLN w dniu RPP (średnia 0,397%, mediana 0,154%) nie jest
# większa niż w zwykłe dni (0,393% / 0,318%), a w d+1 jest niższa (0,149% / 0,088%).
# Dla EUR/PLN różnice są nieznaczne. Przy 10 posiedzeniach próbka jest mała, ale dane
# nie wskazują, by decyzje RPP wyróżniały się na tle wydarzeń globalnych w 2026 r.

#funkcja zwracająca daty z największą zmianą w danym oknie (n = 3)
def top_dni(koniec, n=3, kol="brent_usd", okno=30):
    return zmiany.loc[:koniec].tail(okno)[kol].abs().nlargest(n).index

#3 dni z największym ruchem Brent w oknie 30 notowań kończącym się 04-05-2026 (tuż przed skokiem korelacji)
dni_skrajne = top_dni("2026-05-04")
print("dni skrajne:", [d.date() for d in dni_skrajne])
idx = zmiany.index

for d in dni_skrajne:
    i = idx.get_loc(d)
    przed, po = idx[i + 29], idx[i + 30]
    print(d.date(), "wypada z okna:", po.date(),
          "| korelacja USD/PLN:", round(kroczaca_usd[przed], 3), "->", round(kroczaca_usd[po], 3))

zmiany_bez_skrajnych = zmiany[["brent_usd", "USD_PLN"]].copy()
zmiany_bez_skrajnych.loc[dni_skrajne] = float("nan")

# obie serie z tym samym min_periods, żeby porównanie było uczciwe
kor_oryg = zmiany["brent_usd"].rolling(30, min_periods=25).corr(zmiany["USD_PLN"]) #oryginalne dane
kor_bez_skrajnych = zmiany_bez_skrajnych["brent_usd"].rolling(30, min_periods=25).corr(zmiany_bez_skrajnych["USD_PLN"]) #bez skrajnych dni



porownanie = pd.DataFrame({"oryginal": kor_oryg, "bez_3_dni": kor_bez_skrajnych})
print(porownanie.loc["2026-04-28":"2026-05-15"].round(3))

print((zmiany.loc["2026-05-04":"2026-05-12", ["brent_usd", "USD_PLN"]] * 100).round(2))

print(pd.concat([kroczaca_usd, kroczaca_eur], axis=1, keys=["usd", "eur"]).loc["2026-07-06":"2026-07-15"].round(3))
print(zmiany.loc["2026-07-06":"2026-07-15", ["brent_usd", "USD_PLN"]].mul(100).round(2))

print(kroczaca_usd.diff(5).nsmallest(5))
print(kroczaca_usd.loc["2026-09-28":"2026-10-08"].round(3))
print(zmiany.loc["2026-09-30":"2026-10-06", ["brent_usd", "USD_PLN"]].mul(100).round(2))
print(zmiany.index.min().date(), zmiany.index.max().date())



print("Kor min", kor.min().round(2))
print("Kor max", kor.max().round(2))
print("min USD:", kor["usd"].idxmin().date(), "| max USD:", kor["usd"].idxmax().date())





#średnie miesięczne - potrzebne do excela
miesieczne = (
    brent_kursy
    .set_index("date")[["brent_usd", "USD_PLN", "EUR_PLN"]]
    .resample("MS")                       # MS = początek miesiąca, ale agregacja po całym miesiącu
    .agg(["mean", "count"])
)

# uproszczenie nazw kolumn: brent_usd_mean, brent_usd_count, ...
miesieczne.columns = ["_".join(k) for k in miesieczne.columns]

# jedna kolumna z liczbą notowań zamiast trzech identycznych
miesieczne = miesieczne.drop(columns=["USD_PLN_count", "EUR_PLN_count"]).rename(
    columns={"brent_usd_count": "liczba_notowan"}
)

# Brent w PLN za litr (159 l w baryłce), liczone z pełnej precyzji
miesieczne["brent_PLN_l"] = (
    miesieczne["brent_usd_mean"] * miesieczne["USD_PLN_mean"] / 159
)

miesieczne = miesieczne.reset_index().rename(columns={"date": "miesiac"})
miesieczne["miesiac"] = miesieczne["miesiac"].dt.strftime("%Y-%m")

print(miesieczne.round(4))

# eksport (bez zaokrąglania, zaokrąglisz formatem komórek w Excelu)
miesieczne.to_csv(DATA_DIR / "srednie_miesieczne.csv", index=False, decimal=",", sep=";")
miesieczne.to_excel(DATA_DIR / "srednie_miesieczne.xlsx", index=False)

#dane z 10.11
print(kursy[kursy["date"] == "2026-11-10"])
print(brent[brent["date"] == "2026-11-10"])