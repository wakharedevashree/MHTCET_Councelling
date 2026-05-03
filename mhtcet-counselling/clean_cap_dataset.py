# import pandas as pd
# import numpy as np
# import re

# # ==================================================
# # LOAD DATASET
# # ==================================================

# df = pd.read_csv("FINAL_CAP_MASTER_DATASET.csv", low_memory=False)

# print("Original Shape:", df.shape)

# # ==================================================
# # FIX COLUMN NAMES (HANDLE UNICODE HYPHEN)
# # ==================================================

# df.columns = (
#     df.columns
#       .str.replace("-", "_")   # Fix special hyphen
#       .str.replace("-", "_")
#       .str.strip()
#       .str.lower()
#       .str.replace(" ", "_")
# )

# print("\nColumns After Cleaning:\n", df.columns)

# # ==================================================
# # UNIFY RANK & PERCENTILE
# # ==================================================

# rank_col = None
# percentile_col = None

# for col in df.columns:
#     if "cut" in col and "rank" in col and "percentile" not in col:
#         rank_col = col
#     if "cut" in col and "percentile" in col:
#         percentile_col = col

# if rank_col is None:
#     rank_col = "rank"

# if percentile_col is None:
#     percentile_col = "percentile"

# df["final_rank"] = df[rank_col].combine_first(df.get("rank"))
# df["final_percentile"] = df[percentile_col].combine_first(df.get("percentile"))

# df["final_rank"] = pd.to_numeric(df["final_rank"], errors="coerce")
# df["final_percentile"] = pd.to_numeric(df["final_percentile"], errors="coerce")

# df = df.dropna(subset=["final_rank", "final_percentile"])

# df["final_rank"] = df["final_rank"].astype(int)
# df["final_percentile"] = df["final_percentile"].astype(float)

# # ==================================================
# # CLEAN STRING COLUMNS
# # ==================================================

# string_cols = [
#     "college_name",
#     "branch_name",
#     "course_name",
#     "category",
#     "status",
#     "stage",
#     "home_university"
# ]

# for col in string_cols:
#     if col in df.columns:
#         df[col] = df[col].astype(str).str.strip()

# # ==================================================
# # EXTRACT CATEGORY + GENDER + QUOTA
# # ==================================================

# def extract_details(cat):
#     cat = str(cat).upper()

#     # ----------------- CATEGORY -----------------
#     if "OPEN" in cat:
#         category = "OPEN"
#     elif "SC" in cat:
#         category = "SC"
#     elif "ST" in cat:
#         category = "ST"
#     elif "OBC" in cat:
#         category = "OBC"
#     elif "NT1" in cat:
#         category = "NT1"
#     elif "NT2" in cat:
#         category = "NT2"
#     elif "NT3" in cat:
#         category = "NT3"
#     elif "VJ" in cat:
#         category = "VJ"
#     elif "EWS" in cat:
#         category = "EWS"
#     else:
#         category = "OTHER"

#     # ----------------- GENDER -----------------
#     if cat.startswith("L"):  
#         gender = "FEMALE"
#     else:
#         gender = "GENERAL"

#     # ----------------- QUOTA TYPE -----------------
#     if "PWD" in cat:
#         quota_type = "PWD"
#     elif "DEF" in cat:
#         quota_type = "DEFENCE"
#     elif "TFWS" in cat:
#         quota_type = "TFWS"
#     elif "EWS" in cat:
#         quota_type = "EWS"
#     else:
#         quota_type = "REGULAR"

#     return pd.Series([category, gender, quota_type])


# df[["normalized_category", "gender", "quota_type"]] = df["category"].apply(extract_details)

# # ==================================================
# # FIX UNIVERSITY TYPE
# # ==================================================

# if "home_university" in df.columns:
#     df["university_type"] = df["home_university"].fillna("State")
# else:
#     df["university_type"] = "State"

# # ==================================================
# # ENCODE ROUND NUMBER
# # ==================================================

# round_map = {
#     "CAP1": 1,
#     "CAP2": 2,
#     "CAP3": 3,
#     "CAP4": 4
# }

# df["round_number"] = df["round"].map(round_map)

# # ==================================================
# # DROP USELESS COLUMNS
# # ==================================================

# drop_cols = [
#     "sr._no.",
#     "page",
#     "rank",
#     "percentile"
# ]

# df = df.drop(columns=[c for c in drop_cols if c in df.columns])

# # ==================================================
# # FINAL STRUCTURED COLUMNS
# # ==================================================

# final_columns = [
#     "year",
#     "round",
#     "round_number",
#     "college_code",
#     "college_name",
#     "branch_code",
#     "branch_name",
#     "normalized_category",
#     "gender",
#     "quota_type",
#     "stage",
#     "university_type",
#     "status",
#     "final_rank",
#     "final_percentile"
# ]

# df = df[[c for c in final_columns if c in df.columns]]

# df = df.drop_duplicates()

# print("\nFinal Shape:", df.shape)

# df.to_csv("CAP_MASTER_STRUCTURED.csv", index=False)

# print("\nCAP_MASTER_STRUCTURED.csv created successfully.")

# import pandas as pd
# import numpy as np
# import re

# # ==================================================
# # LOAD DATASET
# # ==================================================

# df = pd.read_csv("FINAL_CAP_MASTER_DATASET.csv", low_memory=False)
# print("Original Shape:", df.shape)

# # ==================================================
# # FIX COLUMN NAMES
# # ==================================================

# df.columns = (
#     df.columns
#       .str.strip()
#       .str.lower()
#       .str.replace(" ", "_")
#       .str.replace("/", "_")
#       .str.replace("-", "_")
#       .str.replace("\u2011", "_")
# )

# print("\nColumns After Cleaning:\n", df.columns.tolist())

# # ==================================================
# # DIRECTLY USE THE CORRECT COLUMNS
# # ==================================================

# # From your output we can see exact column names:
# # cut_off_rank        → final_rank
# # cut_off_percentile  → final_percentile
# # caste_category      → category
# # course_code         → branch_code
# # course_name         → branch_name

# df = df.rename(columns={
#     "cut_off_rank":        "final_rank",
#     "cut_off_percentile":  "final_percentile",
#     "caste_category":      "category",
#     "course_code":         "branch_code",
#     "course_name":         "branch_name",
# })

# # Drop duplicate/extra columns we don't need
# drop_cols = ["sr._no.", "page", "level", "cut_off_rank_rank", "cut_off_rank_percentile"]
# df = df.drop(columns=[c for c in drop_cols if c in df.columns])

# print("\nColumns After Rename:\n", df.columns.tolist())

# # ==================================================
# # CLEAN RANK AND PERCENTILE
# # ==================================================

# df["final_rank"]       = pd.to_numeric(df["final_rank"], errors="coerce")
# df["final_percentile"] = pd.to_numeric(df["final_percentile"], errors="coerce")

# df = df.dropna(subset=["final_rank", "final_percentile"])
# df["final_rank"]       = df["final_rank"].astype(int)
# df["final_percentile"] = df["final_percentile"].astype(float)

# print(f"\nRows after cleaning nulls: {len(df)}")

# # ==================================================
# # CLEAN STRING COLUMNS
# # ==================================================

# for col in ["college_name", "branch_name", "category", "status", "stage"]:
#     if col in df.columns:
#         df[col] = df[col].astype(str).str.strip()

# # ==================================================
# # ADD MISSING COLUMNS
# # ==================================================

# if "home_university" not in df.columns:
#     df["home_university"] = "State"

# if "college_code" not in df.columns:
#     df["college_code"] = 0

# if "branch_code" not in df.columns:
#     df["branch_code"] = 0

# # ==================================================
# # EXTRACT CATEGORY + GENDER + QUOTA
# # ==================================================

# def extract_details(cat):
#     cat = str(cat).upper()

#     if "OPEN" in cat:
#         category = "OPEN"
#     elif "SC" in cat:
#         category = "SC"
#     elif "ST" in cat:
#         category = "ST"
#     elif "OBC" in cat:
#         category = "OBC"
#     elif "NT1" in cat:
#         category = "NT1"
#     elif "NT2" in cat:
#         category = "NT2"
#     elif "NT3" in cat:
#         category = "NT3"
#     elif "VJ" in cat:
#         category = "VJ"
#     elif "EWS" in cat:
#         category = "EWS"
#     else:
#         category = "OTHER"

#     gender = "FEMALE" if cat.startswith("L") else "GENERAL"

#     if "PWD" in cat:
#         quota_type = "PWD"
#     elif "DEF" in cat:
#         quota_type = "DEFENCE"
#     elif "TFWS" in cat:
#         quota_type = "TFWS"
#     elif "EWS" in cat:
#         quota_type = "EWS"
#     else:
#         quota_type = "REGULAR"

#     return pd.Series([category, gender, quota_type])


# df[["normalized_category", "gender", "quota_type"]] = df["category"].apply(extract_details)

# # ==================================================
# # UNIVERSITY TYPE AND ROUND NUMBER
# # ==================================================

# df["university_type"] = df["home_university"].fillna("State")

# round_map = {"CAP1": 1, "CAP2": 2, "CAP3": 3, "CAP4": 4}
# df["round_number"] = df["round"].map(round_map).fillna(1).astype(int)

# # ==================================================
# # FINAL STRUCTURED COLUMNS
# # ==================================================

# final_columns = [
#     "year",
#     "round",
#     "round_number",
#     "college_code",
#     "college_name",
#     "branch_code",
#     "branch_name",
#     "normalized_category",
#     "gender",
#     "quota_type",
#     "stage",
#     "university_type",
#     "status",
#     "final_rank",
#     "final_percentile"
# ]

# df = df[[c for c in final_columns if c in df.columns]]
# df = df.drop_duplicates()

# print("\nFinal Shape:", df.shape)
# print("\nSample Data:")
# print(df.head())

# df.to_csv("CAP_MASTER_STRUCTURED.csv", index=False)
# print("\n✅ CAP_MASTER_STRUCTURED.csv created successfully.")







# import pandas as pd
# import numpy as np

# # ==================================================
# # LOAD DATASET
# # ==================================================

# df = pd.read_csv("FINAL_CAP_MASTER_DATASET.csv", low_memory=False)
# print("Original Shape:", df.shape)
# print("Columns:", df.columns.tolist())
# print("\nSample:")
# print(df.head(3))
# print("\nNull counts:")
# print(df.isnull().sum())

# # ==================================================
# # STANDARDIZE COLUMN NAMES
# # ==================================================

# df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# # ==================================================
# # RENAME TO STANDARD
# # ==================================================

# rename_map = {
#     "rank":       "final_rank",
#     "percentile": "final_percentile",
# }
# df = df.rename(columns=rename_map)

# # ==================================================
# # CLEAN RANK AND PERCENTILE
# # ==================================================

# df["final_rank"]       = pd.to_numeric(df["final_rank"], errors="coerce")
# df["final_percentile"] = pd.to_numeric(df["final_percentile"], errors="coerce")
# df = df.dropna(subset=["final_rank", "final_percentile"])
# df["final_rank"]       = df["final_rank"].astype(int)
# df["final_percentile"] = df["final_percentile"].astype(float)

# print(f"\nRows after dropping null rank/percentile: {len(df)}")

# # ==================================================
# # FILL MISSING COLLEGE/BRANCH INFO
# # ==================================================

# df["college_code"] = df["college_code"].fillna("UNKNOWN").astype(str).str.strip()
# df["college_name"] = df["college_name"].fillna("UNKNOWN").astype(str).str.strip()
# df["branch_code"]  = df["branch_code"].fillna("0").astype(str).str.strip()
# df["branch_name"]  = df["branch_name"].fillna("UNKNOWN").astype(str).str.strip()
# df["status"]       = df["status"].fillna("AI").astype(str).str.strip()
# df["stage"]        = df["stage"].fillna("I").astype(str).str.strip()
# df["home_university"] = df.get("home_university", pd.Series(["State"] * len(df))).fillna("State")

# # ==================================================
# # EXTRACT CATEGORY + GENDER + QUOTA
# # ==================================================

# def extract_details(cat):
#     cat = str(cat).upper().strip()

#     if "OPEN" in cat:      category = "OPEN"
#     elif "SC" in cat:      category = "SC"
#     elif "ST" in cat:      category = "ST"
#     elif "OBC" in cat:     category = "OBC"
#     elif "NT1" in cat:     category = "NT1"
#     elif "NT2" in cat:     category = "NT2"
#     elif "NT3" in cat:     category = "NT3"
#     elif "VJ" in cat:      category = "VJ"
#     elif "EWS" in cat:     category = "EWS"
#     else:                  category = "OTHER"

#     gender = "FEMALE" if cat.startswith("L") else "GENERAL"

#     if "PWD" in cat:       quota_type = "PWD"
#     elif "DEF" in cat:     quota_type = "DEFENCE"
#     elif "TFWS" in cat:    quota_type = "TFWS"
#     elif "EWS" in cat:     quota_type = "EWS"
#     else:                  quota_type = "REGULAR"

#     return pd.Series([category, gender, quota_type])

# df[["normalized_category", "gender", "quota_type"]] = df["category"].apply(extract_details)

# # ==================================================
# # UNIVERSITY TYPE AND ROUND NUMBER
# # ==================================================

# df["university_type"] = df["home_university"].astype(str).fillna("State")

# round_map = {"CAP1": 1, "CAP2": 2, "CAP3": 3, "CAP4": 4}
# df["round_number"] = df["round"].map(round_map).fillna(1).astype(int)

# # ==================================================
# # FINAL COLUMNS
# # ==================================================

# final_columns = [
#     "year", "round", "round_number",
#     "college_code", "college_name",
#     "branch_code", "branch_name",
#     "normalized_category", "gender", "quota_type",
#     "stage", "university_type", "status",
#     "final_rank", "final_percentile"
# ]

# df = df[[c for c in final_columns if c in df.columns]]
# df = df.drop_duplicates()

# print("\nFinal Shape:", df.shape)
# print("\nSample Output:")
# print(df.head())

# df.to_csv("CAP_MASTER_STRUCTURED.csv", index=False)
# print("\n✅ CAP_MASTER_STRUCTURED.csv created successfully!")





import pandas as pd
import numpy as np

# ==================================================
# LOAD DATASET
# ==================================================

df = pd.read_csv("FINAL_CAP_MASTER_DATASET.csv", low_memory=False)
print("Original Shape:", df.shape)
print("Columns:", df.columns.tolist())
print("\nFirst 3 rows:")
print(df.head(3))

# ==================================================
# CHECK IF CSV HAS HEADER OR NOT
# ==================================================

# If first column looks like a year (2023/2024), no header
# If first column is a string like "year", has header
first_col = str(df.columns[0]).strip()
if first_col.isdigit() or first_col in ["2023", "2024", "2025"]:
    print("\n⚠️  No header detected — assigning column names manually")
    df = pd.read_csv("FINAL_CAP_MASTER_DATASET.csv", low_memory=False, header=None)
    df.columns = [
        "year", "round", "college_code", "college_name",
        "branch_code", "branch_name", "category", "stage",
        "status", "home_university", "rank", "percentile"
    ]
else:
    print("\n✅ Header detected — using existing column names")
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    # Rename rank/percentile if needed
    rename_map = {}
    for col in df.columns:
        if col == "rank":       rename_map[col] = "rank"
        if col == "percentile": rename_map[col] = "percentile"
    df = df.rename(columns=rename_map)

print("\nColumns after fix:", df.columns.tolist())
print("\nSample data:")
print(df[["college_name", "branch_name", "category"]].head(5))

# ==================================================
# CLEAN RANK AND PERCENTILE
# ==================================================

df["final_rank"]       = pd.to_numeric(df["rank"],       errors="coerce")
df["final_percentile"] = pd.to_numeric(df["percentile"], errors="coerce")

df = df.dropna(subset=["final_rank", "final_percentile"])
df["final_rank"]       = df["final_rank"].astype(int)
df["final_percentile"] = df["final_percentile"].astype(float)
print(f"\nRows after cleaning: {len(df)}")

# ==================================================
# CLEAN COLLEGE CODE AND BRANCH CODE
# ==================================================

df["college_code"] = pd.to_numeric(df["college_code"], errors="coerce").fillna(0).astype(int)
df["branch_code"]  = pd.to_numeric(df["branch_code"],  errors="coerce").fillna(0).astype(int)

# ==================================================
# CLEAN STRING COLUMNS
# ==================================================

for col in ["college_name", "branch_name", "category", "status", "stage", "home_university"]:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

# Verify college names are real
print("\nCollege names (first 10):")
print(df["college_name"].unique()[:10])
print("\nBranch names (first 10):")
print(df["branch_name"].unique()[:10])
print("\nCollege codes (first 10):")
print(df["college_code"].unique()[:10])

# ==================================================
# EXTRACT CATEGORY + GENDER + QUOTA
# ==================================================

def extract_details(cat):
    cat = str(cat).upper().strip()

    if "OPEN" in cat:      category = "OPEN"
    elif "SC" in cat:      category = "SC"
    elif "ST" in cat:      category = "ST"
    elif "OBC" in cat:     category = "OBC"
    elif "NT1" in cat:     category = "NT1"
    elif "NT2" in cat:     category = "NT2"
    elif "NT3" in cat:     category = "NT3"
    elif "VJ" in cat:      category = "VJ"
    elif "EWS" in cat:     category = "EWS"
    elif "TFWS" in cat:    category = "OPEN"
    else:                  category = "OTHER"

    gender = "FEMALE" if cat.startswith("L") else "GENERAL"

    if "PWD" in cat:       quota_type = "PWD"
    elif "DEF" in cat:     quota_type = "DEFENCE"
    elif "TFWS" in cat:    quota_type = "TFWS"
    elif "EWS" in cat:     quota_type = "EWS"
    else:                  quota_type = "REGULAR"

    return pd.Series([category, gender, quota_type])

df[["normalized_category", "gender", "quota_type"]] = df["category"].apply(extract_details)

# ==================================================
# UNIVERSITY TYPE AND ROUND NUMBER
# ==================================================

df["university_type"] = df["home_university"].fillna("State").astype(str)

round_map = {"CAP1": 1, "CAP2": 2, "CAP3": 3, "CAP4": 4}
df["round_number"] = df["round"].map(round_map).fillna(1).astype(int)

# ==================================================
# FINAL COLUMNS
# ==================================================

final_columns = [
    "year", "round", "round_number",
    "college_code", "college_name",
    "branch_code", "branch_name",
    "normalized_category", "gender", "quota_type",
    "stage", "university_type", "status",
    "final_rank", "final_percentile"
]

df = df[[c for c in final_columns if c in df.columns]]
df = df.drop_duplicates()

print("\n✅ Final Shape:", df.shape)
print("\nFinal sample:")
print(df[["college_name","branch_name","normalized_category","final_rank","final_percentile"]].head(5))

df.to_csv("CAP_MASTER_STRUCTURED.csv", index=False)
print("\n✅ CAP_MASTER_STRUCTURED.csv saved successfully!")