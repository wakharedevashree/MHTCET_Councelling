# VidyaPath – MHT-CET AI Counselling Website

## 📁 Project Structure

```
mhtcet-counselling/
├── frontend/
│   ├── index.html         ← Landing / Home Page
│   ├── signup.html        ← Sign Up Page
│   ├── login.html         ← Login Page
│   └── dashboard.html     ← Main App (Predict / Recommend / Chat)
│
├── backend/               ← Node.js + Express Backend
│   ├── server.js          ← Entry point
│   ├── .env               ← MongoDB URI + JWT Secret
│   ├── config/db.js       ← MongoDB Atlas connection
│   ├── models/User.js     ← User schema (Mongoose)
│   ├── middleware/auth.js ← JWT auth middleware
│   └── routes/
│       ├── auth.js        ← /api/auth (signup, login, profile)
│       └── predict.js     ← /api/predict (calls ML service)
│
└── ml_server.py           ← Python Flask bridge for your ML models
```

---

## 🔌 HOW TO CONNECT MONGODB ATLAS (Step by Step)

### Step 1 — Create a MongoDB Atlas Account
1. Go to: https://www.mongodb.com/atlas
2. Sign up for free
3. Create a **new project** (e.g., "MHTCETCounselling")

### Step 2 — Create a Cluster
1. Click **"Build a Database"**
2. Choose **Free Tier (M0 Sandbox)**
3. Select a region close to you (e.g., Mumbai / Singapore)
4. Click **Create Cluster**

### Step 3 — Create a Database User
1. In the left panel, click **Database Access**
2. Click **"Add New Database User"**
3. Choose **Password** authentication
4. Set username: `mhtcetadmin`
5. Set a strong password (save it!)
6. Role: **"Atlas Admin"** or "Read and write to any database"
7. Click **Add User**

### Step 4 — Allow Your IP Address
1. In left panel, click **Network Access**
2. Click **"Add IP Address"**
3. Click **"Allow Access from Anywhere"** (0.0.0.0/0) for development
   ⚠️ For production, add only your server's IP
4. Click **Confirm**

### Step 5 — Get Your Connection String
1. Go to **Database** → Click **Connect** on your cluster
2. Choose **"Connect your application"**
3. Driver: **Node.js**, Version: **5.5 or later**
4. Copy the connection string. It looks like:
   ```
   mongodb+srv://mhtcetadmin:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```

### Step 6 — Update Your .env File
Open `backend/.env` and replace the MONGODB_URI:
```
MONGODB_URI=mongodb+srv://mhtcetadmin:YOUR_PASSWORD@cluster0.xxxxx.mongodb.net/mhtcet_counselling?retryWrites=true&w=majority
```
Replace:
- `mhtcetadmin` → your username
- `YOUR_PASSWORD` → your password
- `cluster0.xxxxx` → your actual cluster address (from Step 5)
- `mhtcet_counselling` → this is the database name (MongoDB will auto-create it)

---

## 🚀 HOW TO RUN THE PROJECT

### Terminal 1 — Start Node.js Backend
```bash
cd backend
npm install
npm run dev
```
Backend will run at: http://localhost:5000

### Terminal 2 — Start Python ML Service
Copy ml_server.py to the same folder as your predict.py etc., then:
```bash
pip install flask flask-cors
python ml_server.py
```
ML service will run at: http://localhost:8000

### Terminal 3 — Open Frontend
Just open `frontend/index.html` in your browser.
Or use Live Server extension in VS Code.

---

## 🔑 API Endpoints

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/signup | Register new user |
| POST | /api/auth/login | Login |
| GET | /api/auth/me | Get current user (auth required) |
| PUT | /api/auth/profile | Update student profile (auth required) |

### Prediction (auth required)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/predict/admission | Predict single college admission |
| POST | /api/predict/recommend | Get top 30 recommendations |
| POST | /api/predict/similar | Find similar colleges |
| POST | /api/predict/ask | Ask RAG assistant |
| GET | /api/predict/history | Get user's saved recommendations |

---

## 🗄️ What Gets Stored in MongoDB

When a user signs up, a document like this is stored in the `users` collection:
```json
{
  "_id": "ObjectId(...)",
  "name": "Rahul Patil",
  "email": "rahul@example.com",
  "password": "<hashed with bcrypt>",
  "phone": "9876543210",
  "profile": {
    "rank": 1250,
    "percentile": 97.5,
    "category": "OPEN",
    "gender": "GENERAL",
    "preferredBranch": "Computer Engineering"
  },
  "savedRecommendations": [...],
  "createdAt": "2026-03-20T..."
}
```

---

## ⚙️ Environment Variables

```
MONGODB_URI=mongodb+srv://...   ← Your Atlas connection string
JWT_SECRET=change_this_secret   ← Any long random string
PORT=5000
ML_SERVICE_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000
```
