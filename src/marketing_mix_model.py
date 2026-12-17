
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "processed" / "marketing_mix_dataset.csv"

df = pd.read_csv(DATA_PATH)

df["month"] = pd.to_datetime(df["month"]).dt.strftime("%Y-%m")

print("FIXED-EFFECTS MARKETING MIX MODEL")
print("Dataset shape:", df.shape)


# --------------------------------------------------
# 2. PREPARE INDEPENDENT VARIABLES
# --------------------------------------------------

marketing_features = [
    "digital_spend",
    "email_spend",
    "field_sales_spend",
    "conference_spend"
]

# Marketing spending variables
X_marketing = df[marketing_features].astype(float)

# Brand, market and month fixed effects
X_categories = pd.get_dummies(
    df[["brand_id", "market", "month"]],
    drop_first=True,
    dtype=float
)

# Combine all independent variables
X = pd.concat([X_marketing, X_categories], axis=1)

# Add intercept
X.insert(0, "intercept", 1.0)

y = df["revenue_inr"].to_numpy(dtype=float)
X_values = X.to_numpy(dtype=float)


# --------------------------------------------------
# 3. FIT OLS REGRESSION
# --------------------------------------------------

coefficients, residuals, rank, singular_values = np.linalg.lstsq(
    X_values, y, rcond=None
)

predictions = X_values @ coefficients
errors = y - predictions

n = len(y)
p = X_values.shape[1]

ss_res = np.sum(errors ** 2)
ss_total = np.sum((y - np.mean(y)) ** 2)

r_squared = 1 - (ss_res / ss_total)

adjusted_r_squared = 1 - (
    (1 - r_squared) * (n - 1) / (n - p)
)

rmse = np.sqrt(np.mean(errors ** 2))


# --------------------------------------------------
# 4. HC3 ROBUST STANDARD ERRORS
# --------------------------------------------------

degrees_freedom = n - rank

bread = np.linalg.pinv(X_values.T @ X_values)

leverage = np.sum((X_values @ bread) * X_values, axis=1)

adjusted_errors = errors / (1 - leverage)

meat = X_values.T @ (
    X_values * (adjusted_errors ** 2)[:, np.newaxis]
)

covariance = bread @ meat @ bread

standard_errors = np.sqrt(np.maximum(np.diag(covariance), 0))

t_statistics = coefficients / standard_errors

p_values = 2 * stats.t.sf(
    np.abs(t_statistics), degrees_freedom
)


# --------------------------------------------------
# 5. DISPLAY MARKETING CHANNEL RESULTS
# --------------------------------------------------

print("\nMARKETING CHANNEL COEFFICIENTS")
print("-" * 75)

print(
    f"{'Channel':<25}"
    f"{'Coefficient':>15}"
    f"{'Robust SE':>15}"
    f"{'P-value':>15}"
)

for i, name in enumerate(X.columns):
    if name in marketing_features:
        print(
            f"{name:<25}"
            f"{coefficients[i]:>15.4f}"
            f"{standard_errors[i]:>15.4f}"
            f"{p_values[i]:>15.6f}"
        )


# --------------------------------------------------
# 6. MODEL PERFORMANCE
# --------------------------------------------------

print("\nMODEL PERFORMANCE")
print("-" * 40)

print(f"R-squared:          {r_squared:.4f}")
print(f"Adjusted R-squared: {adjusted_r_squared:.4f}")
print(f"RMSE:               {rmse:.2f}")
print(f"Observations:       {n}")
print(f"Model parameters:   {p}")
print(f"Model rank:         {rank}")


# --------------------------------------------------
# 7. STATISTICAL SIGNIFICANCE
# --------------------------------------------------

print("\nSIGNIFICANCE CHECK")
print("-" * 40)

for i, name in enumerate(X.columns):
    if name in marketing_features:
        if p_values[i] < 0.05:
            print(name, ": Statistically significant")
        else:
            print(name, ": Not statistically significant")
