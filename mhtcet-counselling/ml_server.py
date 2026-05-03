"""
ml_server.py — Flask API Bridge for ML Models
Run this alongside your Node.js backend.
This exposes your predict.py, recommend_college.py, similar_college.py, rag_assistant.py as HTTP endpoints.

Usage:
  pip install flask flask-cors
  python ml_server.py
Runs on: http://localhost:8000
"""

from flask import Flask, request, jsonify
from flask_cors import CORS

# Import your existing ML functions
from predict import predict_dual
from recommend_college import recommend_top_30
from similar_college import recommend_similar_colleges
from rag_assistant import generate_answer

app = Flask(__name__)
CORS(app)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "ML Service Running ✅"})


@app.route("/predict", methods=["POST"])
def predict():
    """Predict admission probability for a single college+branch."""
    try:
        body = request.json
        student_rank = int(body["student_rank"])
        student_percentile = float(body["student_percentile"])

        input_data = {
            "year": int(body["year"]),
            "round_number": int(body["round_number"]),
            "college_code": int(body["college_code"]),
            "branch_code": int(body["branch_code"]),
            "normalized_category": str(body["normalized_category"]).upper(),
            "gender": str(body["gender"]).upper(),
            "quota_type": str(body["quota_type"]).upper(),
            "stage": str(body["stage"]).upper(),
            "university_type": str(body["university_type"]),
        }

        pred_rank, pred_percentile, prob = predict_dual(
            student_rank, student_percentile, input_data
        )

        return jsonify({
            "predicted_rank": int(pred_rank),
            "predicted_percentile": round(float(pred_percentile), 2),
            "probability": round(float(prob) * 100, 2),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/recommend", methods=["POST"])
def recommend():
    """Get top 30 college recommendations."""
    try:
        body = request.json

        student_data = {
            "student_rank": int(body["student_rank"]),
            "student_percentile": float(body["student_percentile"]),
            "year": int(body["year"]),
            "round_number": int(body["round_number"]),
            "branch_name": str(body["branch_name"]).strip().lower(),
            "normalized_category": str(body["normalized_category"]).upper(),
            "gender": str(body["gender"]).upper(),
            "quota_type": str(body["quota_type"]).upper(),
            "stage": str(body["stage"]).upper(),
            "university_type": str(body["university_type"]),
        }

        top_30 = recommend_top_30(student_data)

        if top_30.empty:
            return jsonify({"recommendations": [], "message": "No results found for this branch/category."})

        return jsonify({"recommendations": top_30.to_dict(orient="records")})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/similar", methods=["POST"])
def similar():
    """Find similar colleges by college code."""
    try:
        body = request.json
        college_code = int(body["college_code"])
        top_n = int(body.get("top_n", 5))

        result = recommend_similar_colleges(college_code, top_n)

        if result is None or result.empty:
            return jsonify({"similar": [], "message": "College not found."})

        return jsonify({"similar": result.to_dict(orient="records")})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/ask", methods=["POST"])
def ask():
    """RAG-based counselling assistant."""
    try:
        body = request.json
        query = body.get("query", "")
        answer = generate_answer(query)
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("\n🚀 ML Service running on http://localhost:8000\n")
    app.run(port=8000, debug=True)
