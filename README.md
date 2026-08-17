# 🌿 AgriVision — Crop Disease Detection & Advisory System

AI-powered full-stack application for detecting plant diseases using an ensemble of deep learning models (ResNet50, DenseNet121, EfficientNetB0), with GradCAM/LIME explainability and multilingual advisory generation.

---

## 📋 Features

- **User Authentication** — Register/login with JWT, bcrypt password hashing
- **Ensemble Deep Learning** — Soft-voting ensemble of 3 CNN models (38 disease classes)
- **Explainable AI** — GradCAM heatmap visualization + LIME textual explanations
- **Multilingual Advisory** — AI-generated advice in English, Tamil, Malayalam
- **Prediction History** — Stored in MongoDB per user
- **Clean UI** — React + TailwindCSS responsive interface

---

## 🗂️ Project Structure


```
crop-disease-ai/
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── database.py                # MongoDB connection (Motor async)
│   ├── .env.example               # Environment variables template
│   ├── requirements.txt           # Python dependencies
│   ├── ensemble.py                # Soft-voting ensemble prediction
│   ├── auth/
│   │   ├── login.py               # JWT login + token verification
│   │   └── register.py            # User registration with bcrypt
│   ├── models/
│   │   ├── resnet50_model.py      # ResNet50 model wrapper
│   │   ├── densenet121_model.py   # DenseNet121 model wrapper
│   │   └── efficientnet_model.py  # EfficientNetB0 model wrapper
│   ├── explainability/
│   │   ├── gradcam.py             # GradCAM heatmap generation
│   │   └── lime_exp.py            # LIME explanation generation
│   ├── advisory/
│   │   └── llm_advisory.py        # LLM-powered advisory (+ static fallback)
│   └── training/
│       └── train_models.py        # Full training script
└── frontend/
    ├── package.json
    ├── tailwind.config.js
    └── src/
        ├── App.jsx                # Routes + AuthProvider
        ├── index.js               # Entry point
        ├── index.css              # Global styles + Tailwind
        ├── pages/
        │   ├── Login.jsx
        │   ├── Register.jsx
        │   ├── Dashboard.jsx
        │   └── Result.jsx
        ├── components/
        │   ├── ImageUpload.jsx    # Drag & drop image uploader
        │   ├── HeatmapViewer.jsx  # GradCAM overlay viewer
        │   └── AdvisoryBox.jsx    # Formatted multilingual advisory
        └── utils/
            ├── api.js             # Axios instance with JWT interceptor
            └── AuthContext.jsx    # React auth context
```

---

## ⚙️ Prerequisites

- Python 3.9+
- Node.js 18+
- MongoDB (local or Atlas)
- Git

---

## 🚀 Setup & Run

### 1. Clone and navigate

```bash
git clone <repo-url>
cd crop-disease-ai
```

---

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your MongoDB URL, secret key, and LLM API key
```

**`.env` configuration:**
```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=crop_disease_db
SECRET_KEY=your-super-secret-key-here
LLM_API_KEY=YOUR_ANTHROPIC_API_KEY   # Optional - uses static fallback if not set
LLM_MODEL=claude-3-haiku-20240307
MODEL_DIR=./saved_models
DATA_DIR=./data/PlantVillage
```

**Run backend:**
```bash
uvicorn main:app --reload
```

Backend runs at: http://localhost:8000  
API docs at: http://localhost:8000/docs

---

### 3. Frontend Setup

```bash
cd frontend

npm install

npm start
```

Frontend runs at: http://localhost:3000

---

### 4. Database Setup

MongoDB starts automatically. To create indexes manually:

```bash
# Connect to MongoDB
mongosh

# Create indexes
use crop_disease_db
db.users.createIndex({ email: 1 }, { unique: true })
db.predictions.createIndex({ user_id: 1 })
db.predictions.createIndex({ timestamp: -1 })
```

Or run `mongodb_schema.js` in mongosh.

---

## 🧠 Training the Models (Optional)

### Download Dataset

1. Download PlantVillage from Kaggle:  
   https://www.kaggle.com/datasets/emmarex/plantdisease

2. Extract to `backend/data/PlantVillage/`

   Structure should be:
   ```
   data/PlantVillage/
   ├── Apple___Apple_scab/
   ├── Apple___Black_rot/
   ├── Tomato___Early_blight/
   └── ... (38 classes total)
   ```

### Run Training

```bash
cd backend

# Train all 3 models (ResNet50, DenseNet121, EfficientNetB0)
python training/train_models.py
```

Trained models are saved to `backend/saved_models/`.

**Training config** (editable in `train_models.py`):
- Epochs: 20
- Batch size: 32
- Learning rate: 1e-4
- Optimizer: AdamW + CosineAnnealingLR

> **Note:** Without trained models, the system uses randomly initialized weights (demo mode). For production use, train the models on the PlantVillage dataset.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/register` | Register new user |
| POST | `/api/login` | Login, returns JWT |
| GET | `/api/profile` | Get current user profile |
| POST | `/api/predict` | Upload image + predict disease |
| GET | `/api/history` | Get user's prediction history |

### Predict Request (multipart/form-data):
```
image: <file>
language: english | tamil | malayalam
```

### Predict Response:
```json
{
  "disease": "Tomato - Early blight",
  "confidence": 0.9312,
  "gradcam_image": "<base64 PNG>",
  "lime_explanation": "Disease identified: ...",
  "advisory": "**Cause of Disease:**\n...",
  "original_image": "<base64 JPEG>"
}
```

---

## 🔑 LLM Advisory Setup

The system supports any Anthropic-compatible API. To enable live LLM advisory:

1. Get an API key from https://console.anthropic.com
2. Set `LLM_API_KEY` in your `.env` file

Without an API key, the system uses detailed **static fallback advisories** covering all major disease categories in English, Tamil, and Malayalam.

---

## 🗃️ MongoDB Collections

**users:**
```json
{
  "name": "Jashoor",
  "email": "user@email.com",
  "phone": "9876543210",
  "password": "$2b$12$...",
  "preferred_language": "english",
  "created_at": "2024-06-01T10:00:00Z"
}
```

**predictions:**
```json
{
  "user_id": "ObjectId",
  "image_path": "uploads/...",
  "disease": "Tomato - Early blight",
  "confidence": 0.93,
  "language": "tamil",
  "advisory": "...",
  "timestamp": "2024-06-01T10:05:00Z"
}
```

---

## 🌱 Supported Crops & Diseases (38 classes)

Apple (4), Blueberry (1), Cherry (2), Corn/Maize (4), Grape (4), Orange (1), Peach (2), Pepper (2), Potato (3), Raspberry (1), Soybean (1), Squash (1), Strawberry (2), Tomato (10)

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TailwindCSS, React Router v6 |
| Backend | Python FastAPI, Uvicorn |
| Database | MongoDB (Motor async driver) |
| Deep Learning | PyTorch, TorchVision |
| Explainability | GradCAM (custom), LIME |
| Auth | JWT (PyJWT), bcrypt |
| Advisory | Anthropic Claude API (+ static fallback) |

---

## 📝 Notes

- The system works in **demo mode** without trained model weights (random predictions)
- Train models using the provided script for production-accurate results
- GradCAM uses ResNet50's `layer4` final conv layer
- LIME runs with `num_samples=50` for speed; increase for accuracy
- All API calls require Bearer token authentication
