const express = require("express");
const router = express.Router();
const axios = require("axios");
const { protect } = require("../middleware/auth");
const User = require("../models/User");

const ML_URL = process.env.ML_SERVICE_URL || "http://localhost:8000";

// @route   POST /api/predict/admission
// @desc    Predict admission probability for a college+branch
// @access  Private
router.post("/admission", protect, async (req, res) => {
  try {
    const response = await axios.post(`${ML_URL}/predict`, req.body);
    res.json({ success: true, data: response.data });
  } catch (error) {
    res.status(500).json({ success: false, message: "ML service error: " + error.message });
  }
});

// @route   POST /api/predict/recommend
// @desc    Get top 30 college recommendations
// @access  Private
router.post("/recommend", protect, async (req, res) => {
  try {
    const response = await axios.post(`${ML_URL}/recommend`, req.body);

    // Optionally save to user's history
    if (response.data && response.data.recommendations) {
      await User.findByIdAndUpdate(req.user._id, {
        $push: {
          savedRecommendations: {
            branch: req.body.branch_name,
            category: req.body.normalized_category,
            topColleges: response.data.recommendations.slice(0, 5).map((c) => ({
              collegeName: c.college_name,
              predictedCutoff: c.predicted_cutoff_percentile,
              probability: c["admission_probability (%)"],
            })),
          },
        },
      });
    }

    res.json({ success: true, data: response.data });
  } catch (error) {
    res.status(500).json({ success: false, message: "ML service error: " + error.message });
  }
});

// @route   POST /api/predict/similar
// @desc    Find similar colleges
// @access  Private
router.post("/similar", protect, async (req, res) => {
  try {
    const response = await axios.post(`${ML_URL}/similar`, req.body);
    res.json({ success: true, data: response.data });
  } catch (error) {
    res.status(500).json({ success: false, message: "ML service error: " + error.message });
  }
});

// @route   POST /api/predict/ask
// @desc    RAG assistant
// @access  Private
router.post("/ask", protect, async (req, res) => {
  try {
    const response = await axios.post(`${ML_URL}/ask`, { query: req.body.query });
    res.json({ success: true, answer: response.data.answer });
  } catch (error) {
    res.status(500).json({ success: false, message: "ML service error: " + error.message });
  }
});

// @route   GET /api/predict/history
// @desc    Get user's saved recommendations
// @access  Private
router.get("/history", protect, async (req, res) => {
  try {
    const user = await User.findById(req.user._id).select("savedRecommendations");
    res.json({ success: true, history: user.savedRecommendations });
  } catch (error) {
    res.status(500).json({ success: false, message: error.message });
  }
});

module.exports = router;
