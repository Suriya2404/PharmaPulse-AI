
import sqlite3
from pathlib import Path

import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "processed" / "PharmaPulse.db"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "market_monthly_revenue.csv"

# Connect to SQLite
connection = sqlite3.connect(DB_PATH)

# Monthly revenue by market
query = """
SELECT
    market,
    month,
    SUM(revenue_inr) AS revenue_inr,
    SUM(units_sold) AS units_sold,
    SUM(trx_count) AS trx_count
FROM sales
GROUP BY market, month
ORDER BY market, month;
"""

df = pd.read_sql_query(query, connection)
connection.close()

# Save results
df.to_csv(OUTPUT_PATH, index=False)

print("Monthly market dataset generated successfully!")
print(f"Total records: {len(df)}")
print(df.head(10))
print(f"\nSaved to: {OUTPUT_PATH}")
