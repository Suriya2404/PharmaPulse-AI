
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data" / "processed" / "monthly_sales.csv"
COMPARISON_PATH = BASE_DIR / "data" / "processed" / "sales_forecast_comparison.csv"
FORECAST_PATH = BASE_DIR / "data" / "processed" / "six_month_sales_forecast.csv"

df = pd.read_csv(DATA_PATH)
df["month"] = pd.to_datetime(df["month"])

df = df.sort_values(["brand_name", "month"]).copy()

print("SALES FORECASTING MODEL")
print("Dataset shape:", df.shape)


# --------------------------------------------------
# 2. SIMPLE MOVING AVERAGE (SMA)
# --------------------------------------------------

df["sma_forecast"] = (
    df.groupby("brand_name")["monthly_revenue"]
    .transform(lambda s: s.shift(1).rolling(3).mean())
)


# --------------------------------------------------
# 3. WEIGHTED MOVING AVERAGE (WMA)
# --------------------------------------------------

def weighted_moving_average(series):
    return (
        0.5 * series.shift(1)
        + 0.3 * series.shift(2)
        + 0.2 * series.shift(3)
    )


df["wma_forecast"] = (
    df.groupby("brand_name")["monthly_revenue"]
    .transform(weighted_moving_average)
)


# --------------------------------------------------
# 4. MODEL COMPARISON
# --------------------------------------------------

results = []

for brand, group in df.groupby("brand_name"):

    sma = group.dropna(subset=["sma_forecast"])
    wma = group.dropna(subset=["wma_forecast"])

    sma_mae = (
        group["monthly_revenue"] - group["sma_forecast"]
    ).abs().mean()

    wma_mae = (
        group["monthly_revenue"] - group["wma_forecast"]
    ).abs().mean()

    sma_rmse = np.sqrt(
        ((sma["monthly_revenue"] - sma["sma_forecast"]) ** 2).mean()
    )

    wma_rmse = np.sqrt(
        ((wma["monthly_revenue"] - wma["wma_forecast"]) ** 2).mean()
    )

    results.append({
        "brand_name": brand,
        "SMA_MAE": sma_mae,
        "SMA_RMSE": sma_rmse,
        "WMA_MAE": wma_mae,
        "WMA_RMSE": wma_rmse,
        "better_model": "WMA" if wma_mae < sma_mae else "SMA"
    })


comparison = pd.DataFrame(results)

print("\nSMA VS WMA FORECAST COMPARISON")
print("-" * 75)
print(comparison.round(2).to_string(index=False))

print("\nOVERALL MODEL PERFORMANCE")
print("-" * 50)

print("Average SMA MAE:", round(comparison["SMA_MAE"].mean(), 2))
print("Average WMA MAE:", round(comparison["WMA_MAE"].mean(), 2))

comparison.to_csv(COMPARISON_PATH, index=False)


# --------------------------------------------------
# 5. SIX-MONTH FUTURE FORECAST
# --------------------------------------------------

forecast_results = []

for brand, group in df.groupby("brand_name"):

    history = group["monthly_revenue"].tolist()
    last_month = group["month"].max()

    for i in range(1, 7):

        previous_1 = history[-1]
        previous_2 = history[-2]
        previous_3 = history[-3]

        predicted_revenue = (
            0.5 * previous_1
            + 0.3 * previous_2
            + 0.2 * previous_3
        )

        forecast_month = last_month + pd.DateOffset(months=i)

        forecast_results.append({
            "brand_name": brand,
            "month": forecast_month,
            "forecast_revenue": predicted_revenue
        })

        # Use prediction for the next month's forecast
        history.append(predicted_revenue)


# --------------------------------------------------
# 6. DISPLAY FUTURE FORECAST
# --------------------------------------------------

forecast_df = pd.DataFrame(forecast_results)

print("\nSIX-MONTH PHARMACEUTICAL SALES FORECAST")
print("-" * 75)

display_df = forecast_df.copy()
display_df["forecast_revenue"] = display_df["forecast_revenue"].round(2)

print(display_df.to_string(index=False))
print("\nFORECAST SUMMARY BY BRAND")

summary = (
    forecast_df.groupby("brand_name")["forecast_revenue"]
    .sum()
    .reset_index(name="six_month_forecast_total")
)

print(summary.round(2).to_string(index=False))


# --------------------------------------------------
# 7. SAVE RESULTS
# --------------------------------------------------

forecast_df.to_csv(FORECAST_PATH, index=False)

print("\nSix-month forecast saved successfully!")
print("Location:", FORECAST_PATH)

print("\nTotal forecast records:", len(forecast_df))
