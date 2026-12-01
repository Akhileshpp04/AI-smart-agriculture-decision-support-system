# 🚀 AgriSmart Quick Start Commands

## ⚡ Essential Commands

### Install Everything
```bash
# Step 1: Install Frontend Dependencies
cd frontend && npm install && cd ..

# Step 2: Install Backend Dependencies
pip install -r backend/requirements.txt
```

### Run the Application (Development)

**Terminal 1 - Backend:**
```bash
python -m backend.app
```
Backend runs at: http://127.0.0.1:5000

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```
Frontend runs at: http://localhost:5173

---

## 🧪 Testing

### Run Backend Tests
```bash
python -m pytest backend/tests -v
```

### Run Specific Test
```bash
python -m pytest backend/tests/test_crop_recommendation.py -v
```

### Check Frontend Linting
```bash
cd frontend && npm run lint
```

---

## 🏗️ Building

### Build for Production
```bash
cd frontend && npm run build
```

### Preview Production Build
```bash
cd frontend && npm run preview
```

---

## 🎓 Model Training (Optional)

### Train U-Net Model
```bash
python backend/train/train_unet.py --epochs 25 --batch_size 16
```

### Train ResNet Model
```bash
python backend/train/train_resnet.py --epochs 20 --batch_size 32
```

---

## 🔧 Database Management

### Reset Database
```bash
rm agrismart.db
python backend/app.py
```

### Check Database
```bash
python -c "from backend.database.db import db; from backend.app import app; app.app_context().push(); print([t.name for t in db.metadata.sorted_tables])"
```

---

## 🌐 API Quick Test

### Health Check
```bash
curl http://localhost:5000/api/health
```

### Get Available Commodities
```bash
curl http://localhost:5000/api/market-prices/commodities
```

### Get Markets by State
```bash
curl "http://localhost:5000/api/market-prices/markets?state=Maharashtra"
```

---

## 📱 Authentication Flow

### Default Test User
- Email: `farmer@agrismart.com`
- Password: `password123`

### Register New User
1. Navigate to http://localhost:5173/register
2. Fill in email and password
3. Account saved to browser localStorage
4. Login with credentials

---

## 🛑 Common Issues & Fixes

### Port 5000 Already in Use
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Mac/Linux
lsof -i :5000
kill -9 <PID>
```

### PyTorch CPU Issue
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### CORS Errors
- Ensure backend is running on `http://127.0.0.1:5000` (not `localhost`)
- Check vite.config.js proxy settings

### Module Not Found
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

---

## 📊 Project File Structure

**Frontend (React + Vite):**
- `src/App.jsx` - Main router
- `src/pages/` - Page components
- `src/components/` - Reusable components
- `vite.config.js` - Build config

**Backend (Flask + PyTorch):**
- `backend/app.py` - Flask entry point
- `backend/routes/` - API endpoints
- `backend/services/` - Business logic
- `backend/models/` - AI models (U-Net, ResNet)
- `backend/database/` - Database models

---

## 🎯 Next Steps

1. ✅ Install dependencies
2. ✅ Create `.env` file
3. ✅ Run backend: `python backend/app.py`
4. ✅ Run frontend: `npm run dev`
5. ✅ Open http://localhost:5173
6. ✅ Register a new account
7. ✅ Try each feature!

---

## 📖 Full Documentation

For detailed setup, see `SETUP.md`
For API reference, see `README.md`

**Happy Farming! 🌾**
