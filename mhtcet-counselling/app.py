"""
app.py — Main ML Server for VidyaPath MHT-CET Counselling
Run: python app.py
Runs on: http://localhost:8000

This file:
1. Loads all ML models on startup
2. Exposes REST API endpoints for the frontend via Node.js backend
3. Handles predict, recommend, similar, and RAG assistant
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import joblib
import os
import traceback

app = Flask(__name__)
CORS(app)  # Allow all origins so frontend can connect

# ==========================================================
# LOAD ALL MODELS ON STARTUP
# ==========================================================

print("\n" + "="*50)
print("🚀 VidyaPath ML Server Starting...")
print("="*50)

# ---- Rank Model ----
try:
    rank_model    = joblib.load("cutoff_regression_model_v3.pkl")
    rank_encoders = joblib.load("cutoff_label_encoders_v3.pkl")
    print("✅ Rank model loaded")
except Exception as e:
    print(f"❌ Rank model failed: {e}")
    rank_model = rank_encoders = None

# ---- Percentile Model ----
try:
    percentile_model    = joblib.load("cutoff_percentile_model_v3.pkl")
    percentile_encoders = joblib.load("cutoff_percentile_encoders_v3.pkl")
    print("✅ Percentile model loaded")
except Exception as e:
    print(f"❌ Percentile model failed: {e}")
    percentile_model = percentile_encoders = None

# ---- Similarity Model ----
try:
    kmeans_model      = joblib.load("college_kmeans_model.pkl")
    scaler_model      = joblib.load("college_scaler.pkl")
    college_sim_df    = pd.read_csv("college_similarity_features.csv")
    print("✅ Similarity model loaded")
except Exception as e:
    print(f"❌ Similarity model failed: {e}")
    kmeans_model = scaler_model = college_sim_df = None

# ---- Historical Data ----
try:
    historical_df = pd.read_csv("CAP_MASTER_STRUCTURED.csv")
    historical_df["branch_name"] = historical_df["branch_name"].astype(str).str.strip().str.lower()
    historical_df["college_name"] = historical_df["college_name"].astype(str).str.strip()

    # Create group key
    historical_df["group_key"] = (
        historical_df["college_name"].astype(str) + "_" +
        historical_df["branch_name"].astype(str) + "_" +
        historical_df["normalized_category"].astype(str)
    )
    historical_df = historical_df.sort_values(["group_key", "year"])
    print(f"✅ Historical data loaded: {len(historical_df)} rows")
except Exception as e:
    print(f"❌ Historical data failed: {e}")
    historical_df = None

# ---- RAG Assistant ----
rag_available = False
try:
    import faiss
    import pickle
    from sentence_transformers import SentenceTransformer

    faiss_index = faiss.read_index("rag_csv_index.index")
    with open("rag_csv_chunks.pkl", "rb") as f:
        rag_chunks = pickle.load(f)
    rag_model = SentenceTransformer("all-MiniLM-L6-v2")
    rag_available = True
    print("✅ RAG assistant loaded")
except Exception as e:
    print(f"⚠️  RAG assistant not available: {e}")

print("="*50 + "\n")


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def safe_encode(encoders, column, value):
    if encoders is None or column not in encoders:
        return 0
    le = encoders[column]
    value = str(value)
    if value in le.classes_:
        return le.transform([value])[0]
    return le.transform([le.classes_[0]])[0]


def get_lag_features(college_name, branch_name, category):
    if historical_df is None:
        return 50000, 50000, 0, 90.0, 90.0, 0

    group_key = f"{college_name}_{branch_name}_{category}"
    group_data = historical_df[historical_df["group_key"] == group_key]

    if group_data.empty:
        # fallback: just use category average
        cat_data = historical_df[historical_df["normalized_category"] == category]
        if cat_data.empty:
            return 50000, 50000, 0, 90.0, 90.0, 0
        prev_rank       = cat_data["final_rank"].mean()
        prev_percentile = cat_data["final_percentile"].mean()
        return prev_rank, prev_rank, 0, prev_percentile, prev_percentile, 0

    group_data = group_data.sort_values("year")
    prev_rank       = group_data.iloc[-1]["final_rank"]
    prev_percentile = group_data.iloc[-1]["final_percentile"]

    if len(group_data) >= 2:
        two_rank_avg       = group_data.tail(2)["final_rank"].mean()
        two_percentile_avg = group_data.tail(2)["final_percentile"].mean()
    else:
        two_rank_avg       = prev_rank
        two_percentile_avg = prev_percentile

    return prev_rank, two_rank_avg, 0, prev_percentile, two_percentile_avg, 0


CAT_COLS = ["normalized_category", "gender", "quota_type", "stage", "university_type"]


# ==========================================================
# HEALTH CHECK
# ==========================================================

@app.route("/", methods=["GET"])
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "message": "VidyaPath ML Server Running ✅",
        "models": {
            "rank_model":       rank_model is not None,
            "percentile_model": percentile_model is not None,
            "similarity_model": kmeans_model is not None,
            "rag_assistant":    rag_available,
            "historical_data":  historical_df is not None,
        }
    })


# ==========================================================
# PREDICT ADMISSION
# ==========================================================

@app.route("/predict", methods=["POST"])
def predict():
    try:
        if rank_model is None or percentile_model is None:
            return jsonify({"error": "Models not loaded. Run training.py first."}), 500

        body = request.json
        student_rank       = float(body.get("student_rank", 0))
        student_percentile = float(body.get("student_percentile", 0))
        category           = str(body.get("normalized_category", "OPEN")).upper()
        gender             = str(body.get("gender", "GENERAL")).upper()
        quota_type         = str(body.get("quota_type", "REGULAR")).upper()
        stage              = str(body.get("stage", "I")).upper()
        university_type    = str(body.get("university_type", "State"))
        year               = int(body.get("year", 2026))
        round_number       = int(body.get("round_number", 1))
        college_code       = int(body.get("college_code", 0))
        branch_code        = int(body.get("branch_code", 0))

        # Get college name for lag features
        college_name = str(body.get("college_name", "")).strip()
        branch_name  = str(body.get("branch_name", "")).strip().lower()

        prev_rank, two_rank_avg, rank_change, \
        prev_pct, two_pct_avg, pct_change = get_lag_features(college_name, branch_name, category)

        # ---- Rank Model ----
        rank_input = {
            "year": year, "round_number": round_number,
            "college_code": college_code, "branch_code": branch_code,
            "prev_year_cutoff": prev_rank, "two_year_avg": two_rank_avg,
            "yearly_change": rank_change,
            "normalized_category": category, "gender": gender,
            "quota_type": quota_type, "stage": stage,
            "university_type": university_type,
        }
        rank_df = pd.DataFrame([rank_input])
        for col in CAT_COLS:
            rank_df[col] = safe_encode(rank_encoders, col, rank_df[col].iloc[0])
        predicted_rank = rank_model.predict(rank_df[[
            "year","round_number","college_code","branch_code",
            "prev_year_cutoff","two_year_avg","yearly_change",
            *CAT_COLS
        ]])[0]

        # ---- Percentile Model ----
        pct_input = {
            "year": year, "round_number": round_number,
            "college_code": college_code, "branch_code": branch_code,
            "prev_year_percentile": prev_pct, "two_year_percentile_avg": two_pct_avg,
            "percentile_change": pct_change,
            "normalized_category": category, "gender": gender,
            "quota_type": quota_type, "stage": stage,
            "university_type": university_type,
        }
        pct_df = pd.DataFrame([pct_input])
        for col in CAT_COLS:
            pct_df[col] = safe_encode(percentile_encoders, col, pct_df[col].iloc[0])
        predicted_pct = percentile_model.predict(pct_df[[
            "year","round_number","college_code","branch_code",
            "prev_year_percentile","two_year_percentile_avg","percentile_change",
            *CAT_COLS
        ]])[0]

        # ---- Probability ----
        rank_prob = 1 / (1 + np.exp((student_rank - predicted_rank) / 3000))
        pct_prob  = 1 / (1 + np.exp((predicted_pct - student_percentile) / 1.5))
        final_prob = 0.3 * rank_prob + 0.7 * pct_prob

        return jsonify({
            "predicted_rank":       int(predicted_rank),
            "predicted_percentile": round(float(predicted_pct), 2),
            "probability":          round(float(final_prob) * 100, 2),
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ==========================================================
# RECOMMEND TOP 30
# ==========================================================

@app.route("/recommend", methods=["POST"])
def recommend():
    try:
        if rank_model is None or historical_df is None:
            return jsonify({"error": "Models not loaded"}), 500

        body = request.json
        student_rank       = float(body.get("student_rank", 0))
        student_percentile = float(body.get("student_percentile", 0))
        branch_input       = str(body.get("branch_name", "")).strip().lower()
        category           = str(body.get("normalized_category", "OPEN")).upper()
        gender             = str(body.get("gender", "GENERAL")).upper()
        quota_type         = str(body.get("quota_type", "REGULAR")).upper()
        stage              = str(body.get("stage", "I")).upper()
        university_type    = str(body.get("university_type", "State"))
        year               = int(body.get("year", 2026))
        round_number       = int(body.get("round_number", 1))

        # Filter by branch
        filtered = historical_df[
            (historical_df["branch_name"].str.contains(branch_input, case=False, na=False)) &
            (historical_df["normalized_category"] == category)
        ]

        if filtered.empty:
            # Try partial match
            filtered = historical_df[
                historical_df["branch_name"].str.contains(branch_input[:5], case=False, na=False)
            ]

        if filtered.empty:
            return jsonify({
                "recommendations": [],
                "message": f"No data found for branch '{branch_input}'. Try a shorter keyword like 'computer' or 'mechanical'."
            })

        unique_colleges = filtered.drop_duplicates(subset=["college_name"])
        recommendations = []

        for _, row in unique_colleges.iterrows():
            college_name = str(row["college_name"])
            branch_name  = str(row["branch_name"])

            prev_rank, two_rank_avg, rank_change, \
            prev_pct, two_pct_avg, pct_change = get_lag_features(college_name, branch_name, category)

            try:
                # Rank prediction
                rank_input = {
                    "year": year, "round_number": round_number,
                    "college_code": 0, "branch_code": 0,
                    "prev_year_cutoff": prev_rank, "two_year_avg": two_rank_avg,
                    "yearly_change": rank_change,
                    "normalized_category": category, "gender": gender,
                    "quota_type": quota_type, "stage": stage,
                    "university_type": university_type,
                }
                rdf = pd.DataFrame([rank_input])
                for col in CAT_COLS:
                    rdf[col] = safe_encode(rank_encoders, col, rdf[col].iloc[0])
                pred_rank = rank_model.predict(rdf[[
                    "year","round_number","college_code","branch_code",
                    "prev_year_cutoff","two_year_avg","yearly_change", *CAT_COLS
                ]])[0]

                # Percentile prediction
                pct_input = {
                    "year": year, "round_number": round_number,
                    "college_code": 0, "branch_code": 0,
                    "prev_year_percentile": prev_pct, "two_year_percentile_avg": two_pct_avg,
                    "percentile_change": pct_change,
                    "normalized_category": category, "gender": gender,
                    "quota_type": quota_type, "stage": stage,
                    "university_type": university_type,
                }
                pdf = pd.DataFrame([pct_input])
                for col in CAT_COLS:
                    pdf[col] = safe_encode(percentile_encoders, col, pdf[col].iloc[0])
                pred_pct = percentile_model.predict(pdf[[
                    "year","round_number","college_code","branch_code",
                    "prev_year_percentile","two_year_percentile_avg","percentile_change", *CAT_COLS
                ]])[0]

                # Probability
                rank_prob = 1 / (1 + np.exp((student_rank - pred_rank) / 3000))
                pct_prob  = 1 / (1 + np.exp((pred_pct - student_percentile) / 1.5))
                final_prob = 0.3 * rank_prob + 0.7 * pct_prob

                recommendations.append({
                    "college_name":                    college_name,
                    "branch_name":                     branch_name,
                    "previous_year_cutoff_rank":       int(prev_rank),
                    "previous_year_cutoff_percentile": round(float(prev_pct), 2),
                    "predicted_cutoff_rank":           int(pred_rank),
                    "predicted_cutoff_percentile":     round(float(pred_pct), 2),
                    "admission_probability (%)":       round(float(final_prob) * 100, 2),
                })

            except Exception:
                continue

        rec_df = pd.DataFrame(recommendations)
        if rec_df.empty:
            return jsonify({"recommendations": [], "message": "Could not generate recommendations."})

        rec_df = rec_df.sort_values("admission_probability (%)", ascending=False).head(30)
        return jsonify({"recommendations": rec_df.to_dict(orient="records")})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ==========================================================
# SIMILAR COLLEGES
# ==========================================================

@app.route("/similar", methods=["POST"])
def similar():
    try:
        if college_sim_df is None:
            return jsonify({"error": "Similarity model not loaded"}), 500

        body         = request.json
        college_input = str(body.get("college_code", "")).strip()
        top_n        = int(body.get("top_n", 5))

        # Try matching by college_key or college_name
        df = college_sim_df.copy()

        # Try exact match on college_key
        match = df[df["college_key"].astype(str) == college_input]

        if match.empty:
            # Try partial name match
            match = df[df["college_name"].astype(str).str.contains(college_input, case=False, na=False)]

        if match.empty:
            return jsonify({
                "similar": [],
                "message": f"College '{college_input}' not found.",
                "available": df["college_name"].head(10).tolist()
            })

        college_key = match.iloc[0]["college_key"]
        cluster_id  = match.iloc[0]["cluster"]
        target_pct  = match.iloc[0]["avg_percentile"]

        similar_colleges = df[
            (df["cluster"] == cluster_id) &
            (df["college_key"] != college_key)
        ].copy()

        similar_colleges["distance"] = abs(similar_colleges["avg_percentile"] - target_pct)
        similar_colleges = similar_colleges.sort_values("distance").head(top_n)

        return jsonify({
            "similar": similar_colleges[[
                "college_key", "college_name",
                "avg_percentile", "avg_rank", "stability_score"
            ]].to_dict(orient="records")
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ==========================================================
# RAG ASSISTANT
# ==========================================================

@app.route("/ask", methods=["POST"])
def ask():
    try:
        query = str(request.json.get("query", "")).strip()
        if not query:
            return jsonify({"answer": "Please ask a question."})

        if not rag_available:
            # Fallback simple answers
            answer = simple_fallback_answer(query)
            return jsonify({"answer": answer})

        # RAG retrieval
        query_vec = rag_model.encode([query]).astype("float32")
        distances, indices = faiss_index.search(query_vec, 5)
        context = "\n\n".join([rag_chunks[i] for i in indices[0]])

        # Try OpenRouter if API key available
        api_key = os.getenv("OPENROUTER_API_KEY")
        if api_key:
            try:
                from openai import OpenAI
                client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
                prompt = f"""You are an MHT-CET Engineering Counselling Assistant for Maharashtra students.
Answer ONLY using the context below. Be helpful and specific.
If answer not in context, give general MHT-CET counselling guidance.

Context:
{context}

Question: {query}
Answer:"""
                response = client.chat.completions.create(
                    model="mistralai/mistral-7b-instruct",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0,
                    max_tokens=500
                )
                return jsonify({"answer": response.choices[0].message.content})
            except Exception as e:
                pass

        # Fallback: return retrieved context
        return jsonify({"answer": f"Based on the data:\n\n{context[:800]}..."})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


def simple_fallback_answer(query):
    query = query.lower()
    if "round" in query:
        return "MHT-CET CAP has 4 rounds. Round 1 has the most seats. If you get admission in Round 1, you can upgrade in Round 2. Round 3 is the final round for most colleges. Always fill maximum preferences to maximize chances."
    elif "category" in query or "caste" in query:
        return "Categories in MHT-CET: OPEN (General), SC, ST, OBC, NT1, NT2, NT3, VJ, EWS. Each category has reserved seats. TFWS (Tuition Fee Waiver Scheme) is available for economically weaker students regardless of category."
    elif "cutoff" in query or "percentile" in query:
        return "Cutoffs vary by college, branch, and category. Top colleges like VJTI, COEP require 95+ percentile for Computer Engineering in OPEN category. Check historical cutoffs on cetcell.mahacet.org."
    elif "preference" in query or "fill" in query:
        return "Fill as many preferences as possible — at least 20-30. Order them from most preferred to least. Don't leave options empty as you may miss out on good colleges."
    elif "document" in query:
        return "Documents needed: MHT-CET scorecard, HSC marksheet, SSC marksheet, Caste certificate (if applicable), Domicile certificate, Aadhar card, Passport photos, Income certificate (for EWS/TFWS)."
    else:
        return "For MHT-CET counselling queries, visit cetcell.mahacet.org for official information. Use the Predict and Recommend features above to find colleges based on your percentile."


# ==========================================================
# GET AVAILABLE BRANCHES (helper for frontend)
# ==========================================================

@app.route("/branches", methods=["GET"])
def get_branches():
    try:
        if historical_df is None:
            return jsonify({"branches": []})
        branches = sorted(historical_df["branch_name"].dropna().unique().tolist())
        return jsonify({"branches": branches})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/colleges", methods=["GET"])
def get_colleges():
    try:
        if historical_df is None:
            return jsonify({"colleges": []})
        colleges = sorted(historical_df["college_name"].dropna().unique().tolist())
        return jsonify({"colleges": colleges[:100]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ==========================================================
# RUN SERVER
# ==========================================================

if __name__ == "__main__":
    print("🌐 ML Server running at: http://localhost:8000")
    print("📡 Endpoints:")
    print("   GET  /health      — Check server status")
    print("   POST /predict     — Predict admission")
    print("   POST /recommend   — Top 30 colleges")
    print("   POST /similar     — Similar colleges")
    print("   POST /ask         — AI assistant")
    print("   GET  /branches    — List all branches")
    print("   GET  /colleges    — List all colleges")
    print("\nPress Ctrl+C to stop.\n")
    app.run(host="0.0.0.0", port=8000, debug=False)