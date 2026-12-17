
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------
# PHARMAPULSE AI
# Synthetic Pharmaceutical Commercial Analytics Data
# --------------------------------------------------

# 1. Configuration
RANDOM_SEED = 42
rng = np.random.default_rng(RANDOM_SEED)

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

NUM_PHYSICIANS = 1200

months = pd.date_range(
    start="2024-01-01",
    periods=24,
    freq="MS"
)

markets = [
    "Bengaluru", "Chennai", "Hyderabad", "Mumbai",
    "Pune", "Delhi NCR", "Kolkata", "Ahmedabad",
    "Jaipur", "Kochi"
]

specialties = [
    "Cardiology", "Endocrinology", "Neurology",
    "Oncology", "Respiratory"
]

products = pd.DataFrame({
    "brand_id": ["B001", "B002", "B003", "B004", "B005"],
    "brand_name": [
        "Cardiozen", "Glycora", "Neurovia",
        "Oncora", "Respira"
    ],
    "therapeutic_area": specialties,
    "price_per_unit_inr": [120, 85, 150, 450, 95]
})

print("Generating PharmaPulse AI datasets...")


# --------------------------------------------------
# 2. PHYSICIAN DATASET
# --------------------------------------------------

physicians = pd.DataFrame({
    "physician_id": [
        f"HCP{i:04d}" for i in range(1, NUM_PHYSICIANS + 1)
    ],
    "specialty": rng.choice(
        specialties, NUM_PHYSICIANS
    ),
    "market": rng.choice(
        markets, NUM_PHYSICIANS
    ),
    "physician_tier": rng.choice(
        ["Tier 1", "Tier 2", "Tier 3"],
        NUM_PHYSICIANS,
        p=[0.20, 0.35, 0.45]
    ),
    "experience_years": rng.integers(
        2, 36, NUM_PHYSICIANS
    ),
    "monthly_rx_baseline": rng.uniform(
        3, 12, NUM_PHYSICIANS
    ).round(2)
})

physicians.to_csv(
    RAW_DIR / "physicians.csv", index=False
)


# --------------------------------------------------
# 3. PRODUCT DATASET
# --------------------------------------------------

products.to_csv(
    RAW_DIR / "products.csv", index=False
)


# --------------------------------------------------
# 4. MARKETING DATASET
# --------------------------------------------------

channels = [
    "Digital",
    "Field Sales",
    "Email",
    "Conferences"
]

marketing_rows = []

for market in markets:
    for brand in products["brand_id"]:
        for month in months:
            for channel in channels:

                marketing_rows.append({
                    "market": market,
                    "brand_id": brand,
                    "month": month,
                    "channel": channel,
                    "spend_inr": int(
                        rng.integers(5000, 20001)
                    )
                })

marketing = pd.DataFrame(marketing_rows)

marketing.to_csv(
    RAW_DIR / "marketing.csv", index=False
)

# Total marketing spend by market, brand and month
marketing_summary = (
    marketing.groupby(
        ["market", "brand_id", "month"]
    )["spend_inr"]
    .sum()
    .to_dict()
)


# --------------------------------------------------
# 5. PRESCRIPTION DATASET
# --------------------------------------------------

prescription_rows = []

specialty_multiplier = 1.35
other_specialty_multiplier = 0.45

for physician in physicians.itertuples(index=False):

    for product in products.itertuples(index=False):

        is_match = (
            physician.specialty == product.therapeutic_area
        )

        specialty_factor = (
            specialty_multiplier
            if is_match
            else other_specialty_multiplier
        )

        for month in months:

            marketing_spend = marketing_summary[
                (physician.market, product.brand_id, month)
            ]

            marketing_factor = (
                1 + 0.12 * (marketing_spend / 50000)
            )

            seasonality = (
                1 + 0.08 * np.sin(
                    2 * np.pi * month.month / 12
                )
            )

            expected_rx = (
                physician.monthly_rx_baseline
                * specialty_factor
                * marketing_factor
                * seasonality
            )

            trx = int(rng.poisson(expected_rx))

            nrx = int(
                rng.binomial(trx, 0.35)
            ) if trx > 0 else 0

            prescription_rows.append({
                "physician_id": physician.physician_id,
                "brand_id": product.brand_id,
                "month": month,
                "trx_count": trx,
                "nrx_count": nrx
            })

prescriptions = pd.DataFrame(prescription_rows)

prescriptions.to_csv(
    RAW_DIR / "prescriptions.csv", index=False
)


# --------------------------------------------------
# 6. SALES DATASET
# --------------------------------------------------

prescription_sales = prescriptions.merge(
    physicians[["physician_id", "market"]],
    on="physician_id",
    how="left"
)

prescription_sales = prescription_sales.merge(
    products[["brand_id", "price_per_unit_inr"]],
    on="brand_id",
    how="left"
)

# Assume 30 units per prescription
prescription_sales["units_sold"] = (
    prescription_sales["trx_count"] * 30
)

prescription_sales["revenue_inr"] = (
    prescription_sales["units_sold"]
    * prescription_sales["price_per_unit_inr"]
)

sales = (
    prescription_sales.groupby(
        ["market", "brand_id", "month"],
        as_index=False
    )
    .agg(
        trx_count=("trx_count", "sum"),
        nrx_count=("nrx_count", "sum"),
        units_sold=("units_sold", "sum"),
        revenue_inr=("revenue_inr", "sum")
    )
)

sales.to_csv(
    RAW_DIR / "sales.csv", index=False
)


# --------------------------------------------------
# 7. COMPETITOR DATASET
# --------------------------------------------------

competitor_sales = sales[
    ["market", "brand_id", "month", "units_sold"]
].copy()

competitor_sales["competitor_brand"] = (
    competitor_sales["brand_id"] + "_COMP"
)

competitor_sales["competitor_units_sold"] = (
    np.maximum(
        0,
        np.round(
            competitor_sales["units_sold"]
            * rng.uniform(0.80, 1.30, len(competitor_sales))
        )
    ).astype(int)
)

competitor_sales["competitor_revenue_inr"] = (
    competitor_sales["competitor_units_sold"]
    * 100
)

competitor_sales = competitor_sales.drop(
    columns=["units_sold"]
)

competitor_sales.to_csv(
    RAW_DIR / "competitors.csv", index=False
)


# --------------------------------------------------
# 8. PHYSICIAN ENGAGEMENT DATASET
# --------------------------------------------------

engagement_rows = []

for physician in physicians.itertuples(index=False):

    for month in months:

        tier_multiplier = {
            "Tier 1": 1.8,
            "Tier 2": 1.2,
            "Tier 3": 0.7
        }[physician.physician_tier]

        field_visits = int(
            rng.poisson(2 * tier_multiplier)
        )

        digital_interactions = int(
            rng.poisson(4 * tier_multiplier)
        )

        conference_interactions = int(
            rng.poisson(0.5 * tier_multiplier)
        )

        engagement_rows.append({
            "physician_id": physician.physician_id,
            "month": month,
            "field_visits": field_visits,
            "digital_interactions": digital_interactions,
            "conference_interactions": conference_interactions
        })

engagement = pd.DataFrame(engagement_rows)

engagement.to_csv(
    RAW_DIR / "engagement.csv", index=False
)


# --------------------------------------------------
# 9. FINAL VALIDATION
# --------------------------------------------------

print("\nAll datasets generated successfully!")

datasets = {
    "Physicians": physicians,
    "Products": products,
    "Prescriptions": prescriptions,
    "Sales": sales,
    "Marketing": marketing,
    "Competitors": competitor_sales,
    "Engagement": engagement
}

for name, df in datasets.items():
    print(f"{name}: {len(df):,} records")

print(f"\nFiles saved in: {RAW_DIR}")

print("\nPharmaPulse AI data generation complete!")
