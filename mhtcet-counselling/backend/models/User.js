const mongoose = require("mongoose");
const bcrypt = require("bcryptjs");

const userSchema = new mongoose.Schema(
  {
    name: {
      type: String,
      required: [true, "Name is required"],
      trim: true,
    },
    email: {
      type: String,
      required: [true, "Email is required"],
      unique: true,
      lowercase: true,
      trim: true,
    },
    password: {
      type: String,
      required: [true, "Password is required"],
      minlength: 6,
    },
    phone: {
      type: String,
      trim: true,
    },
    // Student profile data
    profile: {
      rank: { type: Number },
      percentile: { type: Number },
      category: { type: String, enum: ["OPEN", "SC", "ST", "OBC", "NT1", "NT2", "NT3", "VJ", "EWS", "OTHER"] },
      gender: { type: String, enum: ["GENERAL", "FEMALE"] },
      quotaType: { type: String, enum: ["REGULAR", "PWD", "DEFENCE", "TFWS", "EWS"] },
      preferredBranch: { type: String },
    },
    // Saved predictions / recommendations
    savedRecommendations: [
      {
        date: { type: Date, default: Date.now },
        branch: String,
        category: String,
        topColleges: [
          {
            collegeName: String,
            predictedCutoff: Number,
            probability: Number,
          },
        ],
      },
    ],
  },
  { timestamps: true }
);

// Hash password before saving
userSchema.pre("save", async function (next) {
  if (!this.isModified("password")) return next();
  this.password = await bcrypt.hash(this.password, 12);
  next();
});

// Method to check password
userSchema.methods.comparePassword = async function (candidatePassword) {
  return await bcrypt.compare(candidatePassword, this.password);
};

module.exports = mongoose.model("User", userSchema);
