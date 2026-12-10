"""Bereinigung des April-Exports.

Aufruf:   python clean_bestellungen.py
Liest:    data/raw/bestellungen_april_roh.csv    (nur lesen)
Schreibt: data/clean/bestellungen_april_clean.csv
"""
import hashlib
from pathlib import Path

import pandas as pd

# 1 · Parameter oben: alles Feste hat einen Namen
RAW = Path("data/raw/bestellungen_april_roh.csv")
CLEAN = Path("data/clean/bestellungen_april_clean.csv")
ZEITRAUM_VON = pd.Timestamp("2026-04-01")
ZEITRAUM_BIS = pd.Timestamp("2026-04-30")
LAND_MAPPING = {"DE": "DE", "de": "DE", "Deutschland": "DE",
                "AT": "AT", "at": "AT", "Österreich": "AT"}


# 2 · Eine Funktion mit Belegen (Befund -> Regel -> Beleg)
def bereinige(roh):
    df = roh.copy()

    # Befunde an der rohen Tabelle prüfen, bevor eine Regel etwas ändert
    assert df.duplicated().sum() == 6
    assert df["datum"].str.match(r"\d{2}\.\d{2}\.\d{4}").sum() == 17
    assert df["preis_eur"].str.contains(",").sum() == 23
    assert df["rabatt_pct"].str.contains("%").sum() == 9
    assert df["land"].nunique() == 5
    assert df["kunde_email"].isna().sum() == 4

    # Regel 1: vollständige Duplikate entfernen
    df = df.drop_duplicates()

    # Regel 2: beide Datumsformate explizit parsen
    iso = pd.to_datetime(df["datum"], format="%Y-%m-%d", errors="coerce")
    de = pd.to_datetime(df["datum"], format="%d.%m.%Y", errors="coerce")
    df["datum"] = iso.fillna(de)
    assert df["datum"].isna().sum() == 0

    # Regel 3: fester Zeitraum April 2026
    ausserhalb = (df["datum"] < ZEITRAUM_VON) | (df["datum"] > ZEITRAUM_BIS)
    assert ausserhalb.sum() == 3
    df = df[~ausserhalb]

    # Regel 4: Dezimalkomma -> Punkt, dann Zahl
    df["preis_eur"] = df["preis_eur"].str.replace(",", ".").astype(float)

    # Regel 5: %-Zeichen im Rabatt entfernen, dann Zahl
    df["rabatt_pct"] = df["rabatt_pct"].str.replace("%", "").astype(int)

    # Regel 6: Länder vereinheitlichen
    df["land"] = df["land"].map(LAND_MAPPING)
    assert set(df["land"]) == {"DE", "AT"}

    # Regel 7: fehlende E-Mails bleiben drin (gültige Bestellungen)
    assert df["kunde_email"].isna().sum() == 4

    # Sortieren nach einer Spalte, in der jeder Wert nur einmal vorkommt
    assert df["bestell_id"].is_unique
    df = df.sort_values("bestell_id").reset_index(drop=True)
    assert len(df) == 80 - 6 - 3
    return df


# 3 · main(): raw lesen -> clean schreiben -> Beleg und Prüfsumme drucken
def main():
    roh = pd.read_csv(RAW)
    df = bereinige(roh)

    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)

    print("Zeilen:", len(roh), "->", len(df))
    print("Zeitraum:", df["datum"].min().date(), "bis", df["datum"].max().date())
    print("Umsatz (menge x preis_eur):", round((df["menge"] * df["preis_eur"]).sum(), 2))
    print("Länder:", df["land"].value_counts().to_dict())
    print("Fehlende kunde_email:", df["kunde_email"].isna().sum())
    print("SHA-256:", hashlib.sha256(CLEAN.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
