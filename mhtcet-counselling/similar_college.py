# import pandas as pd
# import numpy as np
# from sklearn.preprocessing import StandardScaler
# from sklearn.cluster import KMeans
# import joblib

# # ==========================================================
# # LOAD STRUCTURED DATASET
# # ==========================================================

# df = pd.read_csv("CAP_MASTER_STRUCTURED.csv")

# print("Dataset Loaded:", df.shape)

# # ==========================================================
# # CREATE COLLEGE-LEVEL FEATURES
# # ==========================================================

# college_features = df.groupby("college_code").agg(
#     college_name=("college_name", "first"),
#     avg_percentile=("final_percentile", "mean"),
#     avg_rank=("final_rank", "mean"),
#     percentile_std=("final_percentile", "std"),
#     rank_std=("final_rank", "std"),
#     data_points=("year", "count")
# ).reset_index()

# # Fill missing std values
# college_features["percentile_std"] = college_features["percentile_std"].fillna(0)
# college_features["rank_std"] = college_features["rank_std"].fillna(0)

# # Stability score (lower std = more stable)
# college_features["stability_score"] = (
#     1 / (1 + college_features["percentile_std"])
# )

# print("College Feature Table Created:", college_features.shape)

# # ==========================================================
# # SELECT FEATURES FOR CLUSTERING
# # ==========================================================

# feature_columns = [
#     "avg_percentile",
#     "avg_rank",
#     "percentile_std",
#     "rank_std",
#     "data_points",
#     "stability_score"
# ]

# X = college_features[feature_columns].copy()

# # ==========================================================
# # SCALE FEATURES
# # ==========================================================

# scaler = StandardScaler()
# X_scaled = scaler.fit_transform(X)

# # ==========================================================
# # CLUSTER COLLEGES
# # ==========================================================

# n_clusters = 8  # You can tune this

# kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=20)
# college_features["cluster"] = kmeans.fit_predict(X_scaled)

# print("Clustering Completed")

# # ==========================================================
# # SAVE MODELS
# # ==========================================================

# joblib.dump(kmeans, "college_kmeans_model.pkl")
# joblib.dump(scaler, "college_scaler.pkl")
# college_features.to_csv("college_similarity_features.csv", index=False)

# print("Similarity Engine Saved Successfully")

# # ==========================================================
# # SIMILAR COLLEGE RECOMMENDER FUNCTION
# # ==========================================================

# def recommend_similar_colleges(college_code, top_n=5):

#     if college_code not in college_features["college_code"].values:
#         print("College code not found.")
#         return pd.DataFrame()

#     cluster_id = college_features[
#         college_features["college_code"] == college_code
#     ]["cluster"].values[0]

#     similar = college_features[
#         (college_features["cluster"] == cluster_id) &
#         (college_features["college_code"] != college_code)
#     ]

#     # Sort by closeness in avg_percentile
#     target_percentile = college_features[
#         college_features["college_code"] == college_code
#     ]["avg_percentile"].values[0]

#     similar["distance"] = abs(similar["avg_percentile"] - target_percentile)

#     similar = similar.sort_values("distance")

#     return similar[[
#         "college_code",
#         "college_name",
#         "avg_percentile",
#         "avg_rank",
#         "stability_score"
#     ]].head(top_n)


# # ==========================================================
# # TEST EXAMPLE
# # ==========================================================

# if __name__ == "__main__":

#     print("\n==== College Similarity Test ====\n")

#     code = int(input("Enter College Code: "))

#     result = recommend_similar_colleges(code)

#     if not result.empty:
#         print("\nSimilar Colleges:\n")
#         print(result.to_string(index=False))








# import pandas as pd
# import numpy as np
# from sklearn.preprocessing import StandardScaler
# from sklearn.cluster import KMeans
# import joblib

# # ==========================================================
# # LOAD STRUCTURED DATASET
# # ==========================================================

# df = pd.read_csv("CAP_MASTER_STRUCTURED.csv")
# print("Dataset Loaded:", df.shape)
# print("\nSample Data:")
# print(df.head())
# print("\nColumn Types:")
# print(df.dtypes)
# print("\nCollege Code Sample:", df["college_code"].unique()[:10])

# # ==========================================================
# # FIX COLLEGE CODE — use college_name if code is empty/zero
# # ==========================================================

# # Check if college_code is all zeros or empty
# if df["college_code"].astype(str).str.strip().isin(["0", "", "nan"]).all():
#     print("\n⚠️  college_code is empty — using college_name as grouping key instead")
#     df["college_code"] = df["college_name"].astype(str).str.strip()
#     use_name_as_code = True
# else:
#     df["college_code"] = pd.to_numeric(df["college_code"], errors="coerce").fillna(0).astype(int)
#     use_name_as_code = False

# # ==========================================================
# # CREATE COLLEGE-LEVEL FEATURES
# # ==========================================================

# college_features = df.groupby("college_code").agg(
#     college_name=("college_name", "first"),
#     avg_percentile=("final_percentile", "mean"),
#     avg_rank=("final_rank", "mean"),
#     percentile_std=("final_percentile", "std"),
#     rank_std=("final_rank", "std"),
#     data_points=("year", "count")
# ).reset_index()

# # Fill missing std values
# college_features["percentile_std"] = college_features["percentile_std"].fillna(0)
# college_features["rank_std"]       = college_features["rank_std"].fillna(0)

# # Stability score
# college_features["stability_score"] = 1 / (1 + college_features["percentile_std"])

# print("\nCollege Feature Table Created:", college_features.shape)
# print(college_features.head())

# if college_features.empty:
#     print("❌ Still empty — printing full debug info:")
#     print(df[["college_code","college_name","final_rank","final_percentile"]].head(20))
#     exit()

# # ==========================================================
# # SELECT FEATURES FOR CLUSTERING
# # ==========================================================

# feature_columns = [
#     "avg_percentile",
#     "avg_rank",
#     "percentile_std",
#     "rank_std",
#     "data_points",
#     "stability_score"
# ]

# X = college_features[feature_columns].copy()

# # Drop rows with NaN
# X = X.dropna()
# college_features = college_features.loc[X.index]

# print(f"\nClustering {len(X)} colleges...")

# # ==========================================================
# # SCALE FEATURES
# # ==========================================================

# scaler = StandardScaler()
# X_scaled = scaler.fit_transform(X)

# # ==========================================================
# # CLUSTER COLLEGES
# # ==========================================================

# # Auto-adjust clusters if fewer colleges than n_clusters
# n_colleges = len(X)
# n_clusters = min(8, n_colleges)
# print(f"Using {n_clusters} clusters for {n_colleges} colleges")

# kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=20)
# college_features = college_features.copy()
# college_features["cluster"] = kmeans.fit_predict(X_scaled)

# print("✅ Clustering Completed")

# # ==========================================================
# # SAVE MODELS
# # ==========================================================

# joblib.dump(kmeans, "college_kmeans_model.pkl")
# joblib.dump(scaler, "college_scaler.pkl")
# college_features.to_csv("college_similarity_features.csv", index=False)

# print("✅ Similarity Engine Saved Successfully")

# # ==========================================================
# # SIMILAR COLLEGE RECOMMENDER FUNCTION
# # ==========================================================

# def recommend_similar_colleges(college_code, top_n=5):
#     codes = college_features["college_code"].values

#     if college_code not in codes:
#         print(f"College code '{college_code}' not found.")
#         print("Available codes (first 10):", list(codes[:10]))
#         return pd.DataFrame()

#     cluster_id = college_features[
#         college_features["college_code"] == college_code
#     ]["cluster"].values[0]

#     similar = college_features[
#         (college_features["cluster"] == cluster_id) &
#         (college_features["college_code"] != college_code)
#     ].copy()

#     target_percentile = college_features[
#         college_features["college_code"] == college_code
#     ]["avg_percentile"].values[0]

#     similar["distance"] = abs(similar["avg_percentile"] - target_percentile)
#     similar = similar.sort_values("distance")

#     return similar[[
#         "college_code",
#         "college_name",
#         "avg_percentile",
#         "avg_rank",
#         "stability_score"
#     ]].head(top_n)


# # ==========================================================
# # TEST EXAMPLE
# # ==========================================================

# if __name__ == "__main__":
#     print("\n==== College Similarity Test ====\n")
#     print("Available college codes (first 10):")
#     print(college_features["college_code"].head(10).tolist())

#     code = input("\nEnter College Code: ").strip()

#     # Try numeric first, fallback to string
#     try:
#         code = int(code)
#     except ValueError:
#         pass

#     result = recommend_similar_colleges(code)

#     if not result.empty:
#         print("\nSimilar Colleges:\n")
#         print(result.to_string(index=False))





import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import joblib

# ==========================================================
# LOAD DATASET
# ==========================================================

df = pd.read_csv("CAP_MASTER_STRUCTURED.csv")
print("Dataset Loaded:", df.shape)

# ==========================================================
# USE college_name AS KEY (since college_code may be missing)
# ==========================================================

df["college_key"] = df["college_name"].astype(str).str.strip()

# ==========================================================
# CREATE COLLEGE-LEVEL FEATURES
# ==========================================================

college_features = df.groupby("college_key").agg(
    college_name=("college_name", "first"),
    college_code=("college_code", "first"),
    avg_percentile=("final_percentile", "mean"),
    avg_rank=("final_rank", "mean"),
    percentile_std=("final_percentile", "std"),
    rank_std=("final_rank", "std"),
    data_points=("year", "count")
).reset_index()

college_features["percentile_std"]  = college_features["percentile_std"].fillna(0)
college_features["rank_std"]        = college_features["rank_std"].fillna(0)
college_features["stability_score"] = 1 / (1 + college_features["percentile_std"])

# Remove UNKNOWN entries
college_features = college_features[college_features["college_key"] != "UNKNOWN"]

print("College Feature Table Created:", college_features.shape)
print("\nSample colleges:")
print(college_features[["college_key","avg_percentile","avg_rank"]].head(10))

if college_features.empty:
    print("❌ No college data found! Check CAP_MASTER_STRUCTURED.csv")
    exit()

# ==========================================================
# CLUSTERING
# ==========================================================

feature_columns = [
    "avg_percentile", "avg_rank",
    "percentile_std", "rank_std",
    "data_points", "stability_score"
]

X = college_features[feature_columns].dropna()
college_features = college_features.loc[X.index].copy()

n_clusters = min(8, len(X))
print(f"\nClustering {len(X)} colleges into {n_clusters} clusters...")

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=20)
college_features["cluster"] = kmeans.fit_predict(X_scaled)

print("✅ Clustering Completed")

# ==========================================================
# SAVE
# ==========================================================

joblib.dump(kmeans, "college_kmeans_model.pkl")
joblib.dump(scaler, "college_scaler.pkl")
college_features.to_csv("college_similarity_features.csv", index=False)

print("✅ Similarity Engine Saved!")
print("\nAvailable college keys (first 10):")
print(college_features["college_key"].head(10).tolist())

# ==========================================================
# RECOMMENDER FUNCTION
# ==========================================================

def recommend_similar_colleges(college_key, top_n=5):
    if college_key not in college_features["college_key"].values:
        print(f"❌ '{college_key}' not found.")
        print("Available (first 10):", college_features["college_key"].head(10).tolist())
        return pd.DataFrame()

    cluster_id = college_features[
        college_features["college_key"] == college_key
    ]["cluster"].values[0]

    similar = college_features[
        (college_features["cluster"] == cluster_id) &
        (college_features["college_key"] != college_key)
    ].copy()

    target_pct = college_features[
        college_features["college_key"] == college_key
    ]["avg_percentile"].values[0]

    similar["distance"] = abs(similar["avg_percentile"] - target_pct)
    similar = similar.sort_values("distance")

    return similar[[
        "college_key", "college_name",
        "avg_percentile", "avg_rank", "stability_score"
    ]].head(top_n)


# ==========================================================
# TEST
# ==========================================================

if __name__ == "__main__":
    print("\n==== College Similarity Test ====")
    print("\nAvailable colleges:")
    print(college_features["college_key"].tolist())

    key = input("\nEnter College Name (exactly as above): ").strip()
    result = recommend_similar_colleges(key)

    if not result.empty:
        print("\nSimilar Colleges:")
        print(result.to_string(index=False))