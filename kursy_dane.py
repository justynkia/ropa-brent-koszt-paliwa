# ===== wczytanie danych =====

from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

def wczytaj_kursy(nazwa_pliku, nazwa_kolumny):
    with open(DATA_DIR / nazwa_pliku, encoding="utf-8") as f:
        dane = json.load(f)
    df = pd.DataFrame(dane["rates"])
    df["effectiveDate"] = pd.to_datetime(df["effectiveDate"])
    return df[["effectiveDate","mid"]].rename(columns={"mid": nazwa_kolumny})

eur = wczytaj_kursy("eur_pln_2026-11-12.json", "EUR_PLN")
usd = wczytaj_kursy("usd_pln_2026-11-12.json", "USD_PLN")

kursy = eur.merge(usd, on="effectiveDate", how="inner")

print(kursy.shape)
print(kursy.head())
print(kursy.tail())

# ===== kalendarz =====

#sprawdzenie, czy dane z dni świątecznych w USA sa dostępne w kursach walutowych
swieta_us = pd.to_datetime(["2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-10-12"])
print(kursy[kursy["effectiveDate"].isin(swieta_us)]) 
#zgadza się, są

#sprawdzenie, czy dane z dni świątecznych w Polsce sa dostępne w kursach walutowych
swieta_pl = pd.to_datetime(["2026-01-01", "2026-01-06", "2026-04-06", "2026-05-01", "2026-06-04"])
print(kursy[kursy["effectiveDate"].isin(swieta_pl)])  
# zgadza się, puste pola

#sprawdzenie, które dni są puste w zestawieniu 
dni_robocze = pd.bdate_range("2026-01-01", "2026-11-11")
print(len(dni_robocze))
print(len(dni_robocze.difference(kursy["effectiveDate"])))
print(dni_robocze.difference(kursy["effectiveDate"]))

# są to Polskie dni świąteczne - nie są uwzględnione w kursach walutowych, ponieważ w te dni tabela nie jest publikowana
#2026-01-01, 2026-01-06, 2026-04-06, 2026-05-01, 2026-06-04, 2026-11-11


# ===== statystyki =====

#podstawowe statystyki kursów walutowych
#EUR/PLN
print("Maksymalny kurs EUR/PLN", kursy["EUR_PLN"].max())
print("Minimalny kurs EUR/PLN", kursy["EUR_PLN"].min())
print("Średni kurs EUR/PLN", kursy["EUR_PLN"].mean().round(4))

#USD/PLN
print("Maksymalny kurs USD/PLN", kursy["USD_PLN"].max())
print("Minimalny kurs USD/PLN", kursy["USD_PLN"].min())
print("Średni kurs USD/PLN", kursy["USD_PLN"].mean().round(4))



# ===== kontrola jakości =====

#sprawdzanie braków i weryfikacja typów danych
print("Puste rekordy: \n", kursy.isna().sum()) #0, brak pustych rekordów
print("Typy danych: \n", kursy.dtypes) #kolumna z datami: datetime64, kolumny z kursami: float64

#duplikaty dat
print("Występujące duplikaty dat:", kursy["effectiveDate"].duplicated().sum()) #0, brak duplikatów

#czy daty są posortowane prawidłowo
print("Czy daty są sortowane rosnąco:", kursy["effectiveDate"].is_monotonic_increasing)

#czy wszystkie kursy są liczbami dodatnimi
print("Czy wszystkie kursy są liczbami dodatnimi: \n", (kursy[["EUR_PLN", "USD_PLN"]] > 0).all()) #dla obu kolumn: True, wszystkie kursy są liczbami dodatnimi

#weekendy
print(kursy["effectiveDate"].dt.dayofweek.max()) #4, tydzień roboczy od 0 (poniedziałek) do 4 (piątek)


# ===== anomalie =====

#wykrywanie anomalii w kursach walutowych

#USD/PLN
kursy["USD_zmiany"] = kursy["USD_PLN"].pct_change() * 100
print(kursy["USD_zmiany"].describe())
print("Największe wzrosty w kursach walutowych USD/PLN \n", kursy.nlargest(3, "USD_zmiany")[["effectiveDate", "USD_PLN", "USD_zmiany"]])
print("Największe spadki w kursach walutowych USD/PLN \n", kursy.nsmallest(3, "USD_zmiany")[["effectiveDate", "USD_PLN", "USD_zmiany"]])
#największa zmiana w kursach USD/PLN: największy wzrost 03-03-2026: +2,12%, największy spadek 10-03-2026: -1,49%

#EUR/PLN
kursy["EUR_zmiany"] = kursy["EUR_PLN"].pct_change() * 100
print(kursy["EUR_zmiany"].describe())
print("Największe wzrosty w kursach walutowych EUR/PLN \n", kursy.nlargest(3, "EUR_zmiany")[["effectiveDate", "EUR_PLN", "EUR_zmiany"]])
print("Największe spadki w kursach walutowych EUR/PLN \n", kursy.nsmallest(3, "EUR_zmiany")[["effectiveDate", "EUR_PLN", "EUR_zmiany"]])

#największa zmiana w kursach EUR/PLN: największy wzrost 03-03-2026: +1,01%, największy spadek 10-03-2026: -0,66%

#te same daty największych zmian dla obu walut - sugeruje wspólny czynnik, wpływający na kurs walutowe w tym samym czasie. brak anomalii w kursach walutowych

# ===== średnie miesięczne =====

#średnia miesięczna kursów walutowych
print(kursy.groupby(kursy["effectiveDate"].dt.to_period("M"))[["EUR_PLN", "USD_PLN"]].mean().round(4))



#zapis do csv
#trzy kolumny: data, EUR/PLN i USD/PLN
kursy[["effectiveDate", "EUR_PLN", "USD_PLN"]].to_csv(DATA_DIR / "kursy_clean.csv", index=False)
#daty nie zapisują się jako datetime w csv, więc przy wczytywaniu pliku należy zrobić ponownie
#pd.read_csv(..., parse_dates=["effectiveDate"]) albo pd.to_datetime(kursy["effectiveDate"])

#zapis kolumn ze zmianami procentowymi do osobnego csv
kursy[["effectiveDate", "EUR_zmiany", "USD_zmiany"]].to_csv(DATA_DIR / "kursy_zmiany_procentowe.csv", index=False)
