
from pathlib import Path
import sqlite3
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
DB_DIR = BASE_DIR / "data" / "processed"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "PharmaPulse.db"

# Connect to SQLite
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")

# Create relational tables
schema = """
CREATE TABLE IF NOT EXISTS physicians (
    physician_id TEXT PRIMARY KEY,
    specialty TEXT NOT NULL,
    market TEXT NOT NULL,
    physician_tier TEXT,
    experience_years INTEGER,
    monthly_rx_baseline REAL
);

CREATE TABLE IF NOT EXISTS products (
    brand_id TEXT PRIMARY KEY,
    brand_name TEXT NOT NULL,
    therapeutic_area TEXT,
    price_per_unit_inr REAL
);

CREATE TABLE IF NOT EXISTS prescriptions (
    physician_id TEXT NOT NULL,
    brand_id TEXT NOT NULL,
    month TEXT NOT NULL,
    trx_count INTEGER,
    nrx_count INTEGER,
    PRIMARY KEY (physician_id, brand_id, month),
    FOREIGN KEY (physician_id) REFERENCES physicians(physician_id),
    FOREIGN KEY (brand_id) REFERENCES products(brand_id)
);

CREATE TABLE IF NOT EXISTS sales (
    market TEXT NOT NULL,
    brand_id TEXT NOT NULL,
    month TEXT NOT NULL,
    trx_count INTEGER,
    nrx_count INTEGER,
    units_sold INTEGER,
    revenue_inr REAL,
    PRIMARY KEY (market, brand_id, month),
    FOREIGN KEY (brand_id) REFERENCES products(brand_id)
);

CREATE TABLE IF NOT EXISTS marketing (
    market TEXT NOT NULL,
    brand_id TEXT NOT NULL,
    month TEXT NOT NULL,
    channel TEXT NOT NULL,
    spend_inr REAL,
    PRIMARY KEY (market, brand_id, month, channel),
    FOREIGN KEY (brand_id) REFERENCES products(brand_id)
);

CREATE TABLE IF NOT EXISTS competitors (
    market TEXT NOT NULL,
    brand_id TEXT NOT NULL,
    month TEXT NOT NULL,
    competitor_brand TEXT,
    competitor_units_sold INTEGER,
    competitor_revenue_inr REAL,
    PRIMARY KEY (market, brand_id, month),
    FOREIGN KEY (brand_id) REFERENCES products(brand_id)
);

CREATE TABLE IF NOT EXISTS engagement (
    physician_id TEXT NOT NULL,
    month TEXT NOT NULL,
    field_visits INTEGER,
    digital_interactions INTEGER,
    conference_interactions INTEGER,
    PRIMARY KEY (physician_id, month),
    FOREIGN KEY (physician_id) REFERENCES physicians(physician_id)
);
"""

try:
    conn.executescript(schema)

    # Load CSV files in dependency order
    files = [
        ("physicians", "physicians.csv"),
        ("products", "products.csv"),
        ("prescriptions", "prescriptions.csv"),
        ("sales", "sales.csv"),
        ("marketing", "marketing.csv"),
        ("competitors", "competitors.csv"),
        ("engagement", "engagement.csv"),
    ]

    for table_name, file_name in files:
        file_path = RAW_DIR / file_name

        if not file_path.exists():
            raise FileNotFoundError(f"Missing file: {file_path}")

        df = pd.read_csv(file_path)

        # Rebuild tables cleanly on each run
        conn.execute(f"DELETE FROM {table_name}")

        df.to_sql(
            table_name,
            conn,
            if_exists="append",
            index=False
        )

        print(f"{table_name}: {len(df):,} records loaded")

    # Check foreign key integrity
    foreign_key_errors = conn.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if foreign_key_errors:
        raise RuntimeError(
            f"Foreign key errors found: {foreign_key_errors[:5]}"
        )

    print("\nDatabase created successfully!")
    print(f"Location: {DB_PATH}")

    print("\nFinal table counts:")
    for table_name, _ in files:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table_name}"
        ).fetchone()[0]

        print(f"{table_name}: {count:,}")

except Exception as error:
    conn.rollback()
    print(f"\nDatabase loading failed: {error}")

finally:
    conn.close()
