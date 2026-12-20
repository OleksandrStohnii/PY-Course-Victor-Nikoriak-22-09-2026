"""Знімок телеграм → база SQLite для основного уроку 33 (stations_api.py і ноутбук).

    python -m meteo_api.fetch_snapshot --days 3      # 1) справжні телеграми з ogimet.com → meteo_api/data/synop_ua.csv
    python -m meteo_api.prepare_lesson_data          # 2) розкодувати → meteo_snapshot/meteo.db

Результат (папка meteo_snapshot/ поруч із ноутбуком):
    synop.csv  — сирі телеграми, як їх віддав ogimet.com (джерело)
    meteo.db   — база SQLite з двома таблицями: stations і observations

Телеграми без температури відкидаємо.
"""
import sqlite3

from .decoder import decode_synop
from .fetch_snapshot import STATIONS_UA
from .storage import DATA_DIR

OUT_DIR = DATA_DIR.parent.parent / "meteo_snapshot"

REGIONS = {
    "Київ": "Київська", "Харків": "Харківська", "Дніпро": "Дніпропетровська", "Львів": "Львівська",
    "Полтава": "Полтавська", "Одеса": "Одеська", "Чернігів": "Чернігівська", "Суми": "Сумська",
    "Рівне": "Рівненська", "Житомир": "Житомирська", "Тернопіль": "Тернопільська", "Хмельницький": "Хмельницька",
}

SCHEMA = """
CREATE TABLE stations (
    id      INTEGER PRIMARY KEY,   -- номер станції WMO
    name    TEXT NOT NULL,
    region  TEXT NOT NULL
);
CREATE TABLE observations (
    station_id   INTEGER NOT NULL REFERENCES stations(id),
    time         TEXT NOT NULL,     -- строк спостереження, UTC: 2026-12-01T12:00Z
    temperature  REAL NOT NULL,     -- °C
    pressure     REAL,              -- гПа на рівні станції
    wind_speed   REAL,              -- м/с
    humidity     REAL,              -- %
    PRIMARY KEY (station_id, time)
);
"""


def main():
    OUT_DIR.mkdir(exist_ok=True)
    telegrams = (DATA_DIR / "synop_ua.csv").read_text(encoding="utf-8")
    (OUT_DIR / "synop.csv").write_text(telegrams, encoding="utf-8")

    rows = []
    for line in telegrams.splitlines():
        wmo, year, month, day, hour, minute, telegram = line.split(",", 6)
        decoded = decode_synop(telegram)
        if not decoded or decoded["temperature"] is None:
            continue
        rows.append((int(wmo), f"{year}-{month}-{day}T{hour}:{minute}Z", decoded["temperature"],
                     decoded["pressure"], decoded["wind_speed"], decoded["relative_humidity"]))

    db_path = OUT_DIR / "meteo.db"
    db_path.unlink(missing_ok=True)
    connection = sqlite3.connect(db_path)
    connection.executescript(SCHEMA)
    connection.executemany("INSERT INTO stations (id, name, region) VALUES (?, ?, ?)",
                           [(int(wmo), name, REGIONS[name]) for name, wmo in STATIONS_UA.items()])
    connection.executemany("INSERT OR IGNORE INTO observations VALUES (?, ?, ?, ?, ?, ?)", rows)
    connection.commit()
    count = connection.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
    connection.close()
    print(f"станцій: {len(STATIONS_UA)}, спостережень: {count} → {db_path}")


if __name__ == "__main__":
    main()
