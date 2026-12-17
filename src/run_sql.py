
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "processed" / "PharmaPulse.db"

query = """
SELECT
    s.market,
    s.brand_id,
    s.month,
    s.revenue_inr,

    SUM(CASE WHEN m.channel = 'Digital'
        THEN m.spend_inr ELSE 0 END) AS digital_spend,

    SUM(CASE WHEN m.channel = 'Email'
        THEN m.spend_inr ELSE 0 END) AS email_spend,

    SUM(CASE WHEN m.channel = 'Field Sales'
        THEN m.spend_inr ELSE 0 END) AS field_sales_spend,

    SUM(CASE WHEN m.channel = 'Conferences'
        THEN m.spend_inr ELSE 0 END) AS conference_spend

FROM sales s

JOIN marketing m
    ON s.market = m.market
    AND s.brand_id = m.brand_id
    AND s.month = m.month

GROUP BY
    s.market,
    s.brand_id,
    s.month,
    s.revenue_inr

ORDER BY s.month;
"""

with sqlite3.connect(DB_PATH) as conn:
    results = pd.read_sql_query(query, conn)

print("MARKETING MIX ANALYSIS DATASET")
print(results.head(10).to_string(index=False))

print("\nDataset shape:", results.shape)

OUTPUT_PATH = BASE_DIR / "data" / "processed" / "marketing_mix_dataset.csv"

results.to_csv(OUTPUT_PATH, index=False)

print("\nDataset saved successfully!")
print("Saved at:", OUTPUT_PATH)