# import pandas as pd
# import numpy as np
# import faiss
# import pickle
# from sentence_transformers import SentenceTransformer

# # ==========================================================
# # CONFIG
# # ==========================================================

# CSV_FILE = "CAP_MASTER_STRUCTURED.csv"
# INDEX_FILE = "rag_csv_index.index"
# CHUNK_FILE = "rag_csv_chunks.pkl"
# METADATA_FILE = "rag_csv_metadata.pkl"

# # ==========================================================
# # LOAD DATASET
# # ==========================================================

# print("Loading CSV dataset...")
# df = pd.read_csv(CSV_FILE)

# print("Original Shape:", df.shape)

# # Remove rows without essential info
# df = df.dropna(subset=["college_name", "branch_name", "final_rank", "final_percentile"])

# print("After Cleaning:", df.shape)

# # ==========================================================
# # CREATE STRUCTURED TEXT CHUNKS
# # ==========================================================

# def create_structured_chunk(row):

#     return (
#         f"College: {row['college_name']}. "
#         f"Branch: {row['branch_name']}. "
#         f"Year: {int(row['year'])}. "
#         f"Round: {row['round_number']}. "
#         f"Category: {row['normalized_category']}. "
#         f"Gender: {row['gender']}. "
#         f"Quota: {row['quota_type']}. "
#         f"Stage: {row['stage']}. "
#         f"University Type: {row['university_type']}. "
#         f"Cutoff Rank: {int(row['final_rank'])}. "
#         f"Cutoff Percentile: {round(row['final_percentile'],2)}."
#     )

# print("Creating structured chunks...")
# chunks = df.apply(create_structured_chunk, axis=1).tolist()

# # Metadata for advanced filtering later
# metadata = df[[
#     "college_code",
#     "college_name",
#     "branch_code",
#     "branch_name",
#     "year",
#     "round_number",
#     "normalized_category"
# ]].to_dict(orient="records")

# print("Total Chunks Created:", len(chunks))

# # ==========================================================
# # LOAD EMBEDDING MODEL
# # ==========================================================

# print("Loading embedding model...")
# model = SentenceTransformer("all-MiniLM-L6-v2")

# # ==========================================================
# # GENERATE EMBEDDINGS
# # ==========================================================

# print("Generating embeddings...")
# embeddings = model.encode(chunks, show_progress_bar=True)
# embeddings = np.array(embeddings).astype("float32")

# # ==========================================================
# # BUILD FAISS INDEX
# # ==========================================================

# dimension = embeddings.shape[1]
# index = faiss.IndexFlatL2(dimension)
# index.add(embeddings)

# # Save index
# faiss.write_index(index, INDEX_FILE)

# # Save chunks
# with open(CHUNK_FILE, "wb") as f:
#     pickle.dump(chunks, f)

# # Save metadata
# with open(METADATA_FILE, "wb") as f:
#     pickle.dump(metadata, f)

# print("\n✅ CSV-Based RAG Index Created Successfully")
# print("Index Size:", index.ntotal)



import pandas as pd
import numpy as np
import faiss
import pickle
from sentence_transformers import SentenceTransformer

INDEX_FILE    = "rag_csv_index.index"
CHUNK_FILE    = "rag_csv_chunks.pkl"
METADATA_FILE = "rag_csv_metadata.pkl"

# ==========================================================
# LOAD DATASET
# ==========================================================

print("Loading CSV dataset...")
df = pd.read_csv("CAP_MASTER_STRUCTURED.csv")
print("Original Shape:", df.shape)

# Fill NaN values instead of dropping rows
df["college_name"] = df["college_name"].fillna("Unknown College").astype(str)
df["branch_name"]  = df["branch_name"].fillna("Unknown Branch").astype(str)
df["final_rank"]   = pd.to_numeric(df["final_rank"], errors="coerce").fillna(0)
df["final_percentile"] = pd.to_numeric(df["final_percentile"], errors="coerce").fillna(0)

# Drop only if both rank AND percentile are 0
df = df[~((df["final_rank"] == 0) & (df["final_percentile"] == 0))]

print("After Cleaning:", df.shape)

if df.empty:
    print("❌ DataFrame is empty after cleaning!")
    exit()

# ==========================================================
# CREATE TEXT CHUNKS
# ==========================================================

def create_structured_chunk(row):
    return (
        f"College: {row['college_name']}. "
        f"Branch: {row['branch_name']}. "
        f"Year: {int(row['year'])}. "
        f"Round: {row.get('round_number', 1)}. "
        f"Category: {row['normalized_category']}. "
        f"Gender: {row['gender']}. "
        f"Quota: {row['quota_type']}. "
        f"Stage: {row['stage']}. "
        f"University Type: {row['university_type']}. "
        f"Cutoff Rank: {int(row['final_rank'])}. "
        f"Cutoff Percentile: {round(float(row['final_percentile']), 2)}."
    )

print("Creating structured chunks...")
chunks = df.apply(create_structured_chunk, axis=1).tolist()

print(f"Total Chunks: {len(chunks)}")
print("Sample chunk:", chunks[0])

# Metadata
metadata = df[[
    "college_name", "branch_name",
    "year", "normalized_category"
]].to_dict(orient="records")

# ==========================================================
# EMBEDDINGS
# ==========================================================

print("\nLoading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Generating embeddings... (this may take a few minutes)")
embeddings = model.encode(chunks, show_progress_bar=True, batch_size=64)
embeddings = np.array(embeddings).astype("float32")

# ==========================================================
# FAISS INDEX
# ==========================================================

dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)

faiss.write_index(index, INDEX_FILE)

with open(CHUNK_FILE, "wb") as f:
    pickle.dump(chunks, f)

with open(METADATA_FILE, "wb") as f:
    pickle.dump(metadata, f)

print(f"\n✅ RAG Index Created Successfully!")
print(f"   Index Size: {index.ntotal} vectors")
print(f"   Files saved: {INDEX_FILE}, {CHUNK_FILE}, {METADATA_FILE}")