# AgriSmart - Complete Setup & Deployment Guide

## 🚀 Quick Start (5 minutes)

### Prerequisites
- **Node.js** v18+ (download from nodejs.org)
- **Python** v3.10+ (download from python.org)
- **Git** (for version control)

---

## 📦 Installation

### Step 1: Install Frontend Dependencies
```bash
cd frontend
npm install
```
This installs React, React Router, Lucide icons, and Vite.

### Step 2: Install Backend Dependencies
```bash
pip install -r backend/requirements.txt
```
This installs Flask, PyTorch, SQLAlchemy, and other Python packages.

---

## 🏃 Running the Application

### Option A: Development Mode (Recommended)

**Terminal 1 - Start Backend Server:**
```bash
python -m backend.app
```
Output will show:
```
Starting Smart Agriculture System Flask Backend on port 5000...
 * Running on http://127.0.0.1:5000
```

**Terminal 2 - Start Frontend Dev Server:**
```bash
cd frontend
npm run dev
```
Output will show:
```
VITE v8.0.10  ready in 234 ms

➜  Local:   http://localhost:5173/
➜  press h to show help
```

Open **http://localhost:5173** in your browser.

---

### Option B: Production Build

**Step 1: Build Frontend**
```bash
npm run build
```
Creates optimized build in `dist/` folder.

**Step 2: Serve Built Frontend**
```bash
npm run preview
```

**Step 3: Start Backend**
```bash
python -m backend.app
```

---

## 🔑 Default Test Credentials

After registering, use these credentials to test:

```
Email: farmer@agrismart.com
Password: password123
```

(The app uses localStorage for authentication in development)

---

## 🗄️ Database Setup

The SQLite database is automatically created on first run at:
```
sqlite:///agrismart.db
```

**To reset the database:**
```bash
rm agrismart.db
python backend/app.py
```
This will create a fresh database schema.

---

## 📡 API Endpoints Reference

### Health Check
```bash
GET http://localhost:5000/api/health
```

### Crop Recommendation
```bash
POST http://localhost:5000/api/crop-recommendation
Content-Type: application/json

{
  "soil": "Loamy",
  "season": "Kharif",
  "state": "Maharashtra",
  "district": "Pune",
  "acreage": 5
}
```

### Disease Detection
```bash
POST http://localhost:5000/api/disease-detection
(Send multipart form data with image file)
```

### Market Prices
```bash
GET http://localhost:5000/api/market-prices?state=Maharashtra&commodity=Tomato

GET http://localhost:5000/api/market-prices/history?commodity=Tomato&state=Maharashtra&timeframe=30d

GET http://localhost:5000/api/market-prices/commodities

GET http://localhost:5000/api/market-prices/markets?state=Maharashtra
```

---

## 🤖 AI Model Training (Optional)

### Train U-Net (Leaf Segmentation)
```bash
python backend/train/train_unet.py --dataset_dir ./dataset/leaf_segmentation --epochs 25 --batch_size 16
```
Saves weights to `backend/models/weights/unet_leaf.pth`

### Train ResNet (Disease Classification)
```bash
python backend/train/train_resnet.py --dataset_dir ./dataset/plant_village --epochs 20 --batch_size 32
```
Saves weights to `backend/models/weights/resnet_disease.pth`

---

## 🧪 Running Tests

**Backend Unit Tests:**
```bash
python -m pytest backend/tests
```

**Lint Frontend Code:**
```bash
cd frontend && npm run lint
```

---

## 🔧 Environment Variables

Edit `backend/.env` file to configure:

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | agrismart-secret-key-2026 | Flask session secret |
| `DATABASE_URL` | sqlite:///agrismart.db | Database connection |
| `PORT` | 5000 | Flask server port |
| `MARKET_PRICE_API_KEY` | your_api_key_here | Real market price API key |
| `WEIGHT_SUITABILITY` | 0.60 | Crop suitability score weight |
| `WEIGHT_MARKET` | 0.25 | Market price weight |
| `WEIGHT_WEATHER` | 0.15 | Weather weight |

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# For Windows - Find process on port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# For Linux/Mac
lsof -i :5000
kill -9 <PID>
```

### PyTorch Installation Issues
```bash
# If torch installation fails, try CPU-only version:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### CORS Errors
Ensure backend is running on `http://127.0.0.1:5000` (not localhost)

### Database Locked
Delete `agrismart.db` and restart the backend to recreate it.

---

## 📝 Project Structure

```
crop-major-project/
├── backend/                      # Python Flask API
│   ├── app.py                    # Flask entry point
│   ├── config.py                 # Configuration
│   ├── .env                      # Configuration (create from .env.example)
│   ├── database/                 # SQLAlchemy models
│   ├── models/                   # U-Net & ResNet
│   ├── routes/                   # API endpoints
│   ├── services/                 # Business logic
│   ├── train/                    # Model training scripts
│   └── tests/                    # Unit tests
├── frontend/                     # React + Vite Frontend
│   ├── src/
│   │   ├── components/           # React components
│   │   ├── pages/                # Page views
│   │   ├── App.jsx               # Router setup
│   │   └── main.jsx              # Entry point
│   ├── vite.config.js            # Vite proxy config
│   ├── package.json              # Node dependencies
│   └── index.html                # HTML root
├── dataset/                      # Training Datasets
│   ├── leaf_gate/
│   └── plant_village/
└── README.md                     # Documentation
```

---

## ✨ Features Checklist

- ✅ Price-Aware Crop Recommendation
- ✅ U-Net + ResNet Disease Detection
- ✅ Real-Time Market Price Integration
- ✅ Disease Solutions & Treatment Plans
- ✅ Weather Advisor
- ✅ Fertilizer Calculator
- ✅ User Authentication
- ✅ Responsive UI with Glassmorphism
- ✅ Database Persistence
- ✅ RESTful API

---

## 📞 Support

For issues or feature requests, check the README.md or contact the development team.

**Happy Farming! 🌾**
