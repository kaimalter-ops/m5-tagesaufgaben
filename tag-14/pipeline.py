"""pipeline.py: die Bestell-Pipeline mit Gedächtnis.

Ein Lauf lädt nur neue Lieferungen, schreibt jede Bestellung per Upsert
und hält Zustand und Protokoll fest. Start im Notebook: %run pipeline.py
"""
import glob
import json
import sqlite3
from pathlib import Path

import pandas as pd

DB = "shop.db"
STATE = Path("state.json")
PROTOKOLL = Path("lauf_protokoll.txt")
MUSTER = "lieferung_*"   # Schritt 5: ohne Endung, findet CSV und JSON
spalten = ["bestell_id", "datum", "kunde_email", "land", "produkt", "menge", "preis_eur"]


def lade_lieferung(pfad):
    """Liest eine Lieferung als Tabelle."""
    if pfad.endswith(".json"):
        return pd.read_json(pfad)
    return pd.read_csv(pfad)


def upsert(df, con):
    """Schreibt jede Bestellung über ihren Schlüssel: einfügen oder ersetzen."""
    # LÜCKE 1
    platzhalter = ", ".join("?" for _ in spalten)
    con.executemany(
        f"INSERT OR REPLACE INTO bestellungen ({', '.join(spalten)}) VALUES ({platzhalter})",
        df[spalten].astype(object).values.tolist(),
    )
    con.commit()


def lauf():
    """Ein Lauf der Pipeline."""
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS bestellungen (
        bestell_id INTEGER PRIMARY KEY,
        datum TEXT, kunde_email TEXT, land TEXT,
        produkt TEXT, menge INTEGER, preis_eur REAL)""")

    # LÜCKE 2
    state = json.loads(STATE.read_text()) if STATE.exists() else {"verarbeitet": [], "lauf_id": 0}
    state["lauf_id"] += 1

    # LÜCKE 3
    neue = [d for d in sorted(glob.glob(MUSTER)) if d not in state["verarbeitet"]]

    zeilen = 0
    for pfad in neue:
        df = lade_lieferung(pfad)
        upsert(df, con)
        zeilen += len(df)
        # LÜCKE 4
        state["verarbeitet"].append(pfad)

    # LÜCKE 5
    STATE.write_text(json.dumps(state, indent=2))

    bestand = con.execute("SELECT COUNT(*) FROM bestellungen").fetchone()[0]
    con.close()

    # LÜCKE 6
    zeile = f"Lauf {state['lauf_id']}: {len(neue)} neue Dateien, {zeilen} Zeilen verarbeitet, Tabelle: {bestand} Bestellungen"
    print(zeile)
    with PROTOKOLL.open("a", encoding="utf-8") as f:
        f.write(zeile + "\n")


lauf()
