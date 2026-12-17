
import pandas as pd
import numpy as np
from scipy.cluster.vq import kmeans2, whiten
from pathlib import Path
from scipy.spatial.distance import cdist


# Calculate Silhouette Score manually
def calculate_silhouette_score(data, labels):

    distances = cdist(data, data)

    scores = []

    for i in range(len(data)):

        same_cluster = labels == labels[i]
        same_cluster[i] = False

        if not np.any(same_cluster):
            continue

        a = distances[i, same_cluster].mean()

        other_clusters = [
            cluster for cluster in np.unique(labels)
            if cluster != labels[i]
        ]

        b = min(
            distances[i, labels == cluster].mean()
            for cluster in other_clusters
        )

        score = (b - a) / max(a, b)
        scores.append(score)

    return np.mean(scores)


# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "processed" / "physician_segmentation.csv"

# Load physician dataset
df = pd.read_csv(DATA_PATH)

print("Physician dataset loaded successfully!")
print("Dataset shape:", df.shape)

print("\nFirst 5 records:")
print(df.head().to_string(index=False))


# Select numerical features for clustering
features = df[
    [
        "avg_monthly_trx",
        "avg_monthly_nrx",
        "nrx_percentage",
        "experience_years"
    ]
].copy()

print("\nSelected clustering features:")
print(features.head().to_string(index=False))

print("\nFeature dataset shape:", features.shape)


# Scale features for K-Means clustering
scaled_features = whiten(features.to_numpy())

print("\nScaled features:")
print(scaled_features[:5])

print("\nScaled dataset shape:", scaled_features.shape)


# Apply K-Means clustering
centroids, labels = kmeans2(
    scaled_features,
    3,
    minit="++",
    seed=42
)

# Add cluster labels to physician dataset
df["cluster"] = labels

print("\nK-Means clustering completed!")
print("\nCluster distribution:")
print(df["cluster"].value_counts().sort_index())

print("\nCluster centroids:")
print(centroids)


# Analyze physician segments
cluster_summary = df.groupby("cluster")[
    [
        "avg_monthly_trx",
        "avg_monthly_nrx",
        "nrx_percentage",
        "experience_years"
    ]
].mean().round(2)

print("\nPHYSICIAN CLUSTER ANALYSIS")
print(cluster_summary)


# Analyze physician segments
cluster_summary = df.groupby("cluster")[
    [
        "avg_monthly_trx",
        "avg_monthly_nrx",
        "nrx_percentage",
        "experience_years"
    ]
].mean().round(2)

print("\nPHYSICIAN CLUSTER ANALYSIS")
print(cluster_summary)


# Save physician segmentation results
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "physician_segments.csv"

df.to_csv(OUTPUT_PATH, index=False)

print("\nPhysician segmentation results saved!")
print("Saved at:", OUTPUT_PATH)

# Evaluate clustering quality
silhouette = calculate_silhouette_score(
    scaled_features,
    labels
)

print("\nSILHOUETTE SCORE")
print(round(silhouette, 4))


# Compare different numbers of clusters
print("\nCOMPARING K-MEANS CLUSTERS")

for k in [2, 3, 4, 5]:

    temp_centroids, temp_labels = kmeans2(
        scaled_features,
        k,
        minit="++",
        seed=42
    )

    score = calculate_silhouette_score(
        scaled_features,
        temp_labels
    )

    print(f"K = {k} | Silhouette Score = {score:.4f}")


# Analyze the 2-cluster solution
centroids_2, labels_2 = kmeans2(
    scaled_features,
    2,
    minit="++",
    seed=42
)

df["cluster_2"] = labels_2

summary_2 = df.groupby("cluster_2")[
    [
        "avg_monthly_trx",
        "avg_monthly_nrx",
        "nrx_percentage",
        "experience_years"
    ]
].mean().round(2)

print("\nTWO-CLUSTER BUSINESS ANALYSIS")
print(summary_2)

print("\nCluster sizes:")
print(df["cluster_2"].value_counts().sort_index())

# Save final two-cluster segmentation
df["cluster"] = labels_2

FINAL_OUTPUT = BASE_DIR / "data" / "processed" / "physician_segments.csv"

df.to_csv(FINAL_OUTPUT, index=False)

print("\nFinal two-cluster segmentation saved!")
print("Total physicians:", len(df))
print("Number of clusters:", df["cluster"].nunique())

