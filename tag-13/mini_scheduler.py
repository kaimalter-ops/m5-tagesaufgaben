"""Mini-Scheduler für den Frühdienst.

Startet einen kleinen Job mehrmals hintereinander, mit einer Pause dazwischen,
und schreibt für jeden Lauf eine Zeile ins Lauf-Protokoll.
Start im Notebook:  %run mini_scheduler.py      Im Terminal:  python mini_scheduler.py
"""
import time
from datetime import datetime
from pathlib import Path

PROTOKOLL = Path("mein_lauf_protokoll.csv")
PAUSE_SEKUNDEN = 5
ANZAHL_LAEUFE = 3


def job():
    """Der Job: tut so, als hole er neue Bestellungen. Dauert etwa eine Sekunde."""
    time.sleep(1)
    return 4  # so viele Bestellungen hat er "geholt"


def protokolliere(lauf_id, start, ende, status, zeilen):
    """Schreibt genau EINE Zeile ins Lauf-Protokoll, in derselben Form wie lauf_protokoll.csv."""
    # TODO 1: Kopfzeile nur, wenn es die Datei noch nicht gibt
    if not PROTOKOLL.exists():
        with PROTOKOLL.open("w", encoding="utf-8") as f:
            f.write("lauf_id,start,ende,status,zeilen\n")
    # TODO 2: eine Zeile anhängen
    with PROTOKOLL.open("a", encoding="utf-8") as f:
        f.write(f"{lauf_id},{start:%Y-%m-%d %H:%M:%S},{ende:%Y-%m-%d %H:%M:%S},{status},{zeilen}\n")


def main():
    for lauf_id in range(1, ANZAHL_LAEUFE + 1):
        start = datetime.now()
        status, zeilen = "nicht gelaufen", 0
        # TODO 3: job() aufrufen, bei Abbruch Status "fehler"
        try:
            zeilen = job()
            status = "ok"
        except Exception:
            status = "fehler"
        ende = datetime.now()
        protokolliere(lauf_id, start, ende, status, zeilen)
        print(f"Lauf {lauf_id}: Start {start:%H:%M:%S}, Status {status}, {zeilen} Zeilen")
        # TODO 4: Pause, aber nicht nach dem letzten Lauf
        if lauf_id < ANZAHL_LAEUFE:
            time.sleep(PAUSE_SEKUNDEN)


if __name__ == "__main__":
    main()
