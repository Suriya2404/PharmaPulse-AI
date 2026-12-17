
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "marketing_mix_dataset.csv"
)

df = pd.read_csv(DATA_PATH)

print("PROMOTIONAL ROI ANALYSIS")
print("Dataset shape:", df.shape)


# --------------------------------------------------
# 2. CALCULATE TOTAL SPENDING BY CHANNEL
# --------------------------------------------------

channels = {
    "Digital": "digital_spend",
    "Email": "email_spend",
    "Field Sales": "field_sales_spend",
    "Conferences": "conference_spend"
}

total_spend = df[list(channels.values())].sum()

channel_analysis = pd.DataFrame({
    "channel": channels.keys(),
    "total_spend_inr": total_spend.values
})


# --------------------------------------------------
# 3. CALCULATE SPENDING DISTRIBUTION
# --------------------------------------------------

overall_spend = channel_analysis["total_spend_inr"].sum()

channel_analysis["spend_share_pct"] = (
    channel_analysis["total_spend_inr"]
    / overall_spend * 100
)


# --------------------------------------------------
# 4. ESTIMATED REVENUE ASSOCIATION
# --------------------------------------------------

# Coefficients from our fixed-effects MMM model
coefficients = {
    "Digital": 5.7066,
    "Email": 8.0396,
    "Field Sales": 3.2722,
    "Conferences": 6.0444
}

channel_analysis["model_coefficient"] = (
    channel_analysis["channel"].map(coefficients)
)

# Descriptive model-based association proxy
channel_analysis["estimated_revenue_association_inr"] = (
    channel_analysis["total_spend_inr"]
    * channel_analysis["model_coefficient"]
)


# --------------------------------------------------
# 5. CALCULATE REVENUE ASSOCIATION PER SPEND
# --------------------------------------------------

channel_analysis["association_per_spend"] = (
    channel_analysis["estimated_revenue_association_inr"]
    / channel_analysis["total_spend_inr"]
)


# --------------------------------------------------
# 6. DISPLAY RESULTS
# --------------------------------------------------

print("\nCHANNEL-LEVEL PROMOTIONAL ANALYSIS")
print("-" * 100)

print(
    channel_analysis.round(2).to_string(index=False)
)

print("\nTOTAL MARKETING SPEND")
print("-" * 40)

print(f"Total spend: ₹{overall_spend:,.2f}")


# --------------------------------------------------
# 7. SAVE RESULTS
# --------------------------------------------------

OUTPUT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "promotional_roi_analysis.csv"
)

channel_analysis.to_csv(OUTPUT_PATH, index=False)

print("\nAnalysis saved successfully!")
print("Saved at:", OUTPUT_PATH)
