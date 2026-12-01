# 🔧 AgriSmart Troubleshooting Guide

## Common Issues & Solutions

---

## 🛑 Backend Issues

### Issue 1: Port 5000 Already in Use
**Error:** `Address already in use`

**Solutions:**

**Windows:**
```bash
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

**Mac/Linux:**
```bash
lsof -i :5000
kill -9 <PID>
```

**Alternative - Use Different Port:**
```bash
PORT=8000 python backend/app.py
```
Then update Vite proxy in `vite.config.js` to point to port 8000.

---

### Issue 2: PyTorch Installation Fails
**Error:** `Failed building wheel for torch`

**Solutions:**

**Option A - CPU Only (Recommended for Development):**
```bash
pip uninstall torch torchvision torchaudio -y
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

**Option B - GPU Support (NVIDIA):**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**Option C - Fresh Virtual Environment:**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
pip install -r backend/requirements.txt
```

---

### Issue 3: ModuleNotFoundError
**Error:** `No module named 'backend'`

**Solution:** Ensure you're in the project root directory:
```bash
cd d:\MAJOR\ PROJECT\crop\ major\ project
python backend/app.py
```

**OR add to Python path:**
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
python backend/app.py
```

---

### Issue 4: Database Locked or Corrupted
**Error:** `Database is locked` or `database disk image is malformed`

**Solution:** Reset the database:
```bash
rm agrismart.db
python backend/app.py
```

---

### Issue 5: CORS Errors from Frontend
**Error:** `Access to XMLHttpRequest blocked by CORS policy`

**Causes & Fixes:**
1. Backend not running
   ```bash
   python backend/app.py
   ```

2. Backend URL wrong in frontend
   - Should be `http://127.0.0.1:5000` (not localhost)
   - Check vite.config.js proxy settings

3. Check CORS configuration in `backend/app.py`:
   ```python
   CORS(app, resources={r"/api/*": {"origins": "*"}})
   ```

---

### Issue 6: Image Upload Fails
**Error:** `No image file provided in request` or `File too large`

**Solutions:**
1. Ensure file is in request.files:
   ```javascript
   const formData = new FormData();
   formData.append('image', fileInput.files[0]);
   fetch('/api/disease-detection', { method: 'POST', body: formData })
   ```

2. Check file size (max 10MB):
   ```python
   MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB
   ```

3. Supported formats: `.jpg`, `.png`, `.jpeg`

---

## 🌐 Frontend Issues

### Issue 1: npm install Fails
**Error:** `npm ERR! code ERESOLVE` or dependency conflicts

**Solutions:**

**Option A - Force Resolution:**
```bash
npm install --legacy-peer-deps
```

**Option B - Clean Install:**
```bash
rm -rf node_modules package-lock.json
npm install
```

**Option C - Use Different Node Version:**
```bash
nvm list available
nvm install 18.17.0
nvm use 18.17.0
npm install
```

---

### Issue 2: Vite Dev Server Won't Start
**Error:** `EADDRINUSE` or port 5173 in use

**Solutions:**

**Find and kill process:**
```bash
# Windows
netstat -ano | findstr :5173
taskkill /PID <PID> /F

# Mac/Linux
lsof -i :5173
kill -9 <PID>
```

**Use different port:**
```bash
npm run dev -- --port 3000
```

---

### Issue 3: API Requests Timeout
**Error:** `Failed to fetch: ERR_NETWORK_TIMEOUT`

**Causes & Fixes:**
1. Backend not running
   ```bash
   python backend/app.py
   ```

2. Firewall blocking localhost connections
   - Windows: Allow Python through firewall

3. Check network connectivity:
   ```bash
   curl http://127.0.0.1:5000/api/health
   ```

---

### Issue 4: Login/Authentication Not Working
**Error:** User can't login despite correct credentials

**Solutions:**
1. Check localStorage:
   ```javascript
   localStorage.getItem('agriSmartUser')
   localStorage.clear()  // Clear if corrupted
   ```

2. Browser privacy mode disables localStorage
   - Switch to normal mode

3. Register new user first:
   - Go to /register
   - Fill details
   - Then login with those credentials

---

### Issue 5: Styles Not Loading (CSS Broken)
**Error:** Page looks plain white with no styling

**Solutions:**
1. Clear browser cache:
   - `Ctrl+Shift+Delete` (Windows)
   - `Cmd+Shift+Delete` (Mac)

2. Rebuild frontend:
   ```bash
   npm run build
   npm run preview
   ```

3. Check CSS imports in main.jsx:
   ```javascript
   import './index.css'
   ```

---

### Issue 6: React Router Not Working
**Error:** Routes not changing or 404 pages

**Solutions:**
1. Check vite.config.js uses BrowserRouter
   ```javascript
   // Should be used in src/App.jsx
   <BrowserRouter>
   ```

2. Routes need trailing slash on root:
   ```javascript
   <Route path="/" element={...} />  // ✓ Correct
   <Route path="" element={...} />   // ✗ Wrong
   ```

3. Protected routes properly nested:
   ```javascript
   <Route path="/" element={<ProtectedLayout><Dashboard /></ProtectedLayout>} />
   ```

---

## 🤖 AI Model Issues

### Issue 1: Model Weights Not Found
**Error:** `[UNet] Pre-trained weights file not found`

**Solution:** This is normal! The system works in two modes:
- **With Weights** (trained model): Fast, accurate predictions
- **Without Weights** (fallback): Slower, less accurate, but works

To add weights:
```bash
# Create weights directory
mkdir -p backend/models/weights

# Place trained model files:
backend/models/weights/unet_leaf.pth
backend/models/weights/resnet_disease.pth
```

Then restart backend:
```bash
python backend/app.py
```

---

### Issue 2: Disease Detection Returns Random Results
**Likely Causes:**
1. Model weights not loaded (see Issue 1)
2. Fallback mode is active - this is expected
3. Image quality too poor

**Solutions:**
1. Train models with better dataset
2. Use clearer images for testing
3. Check model loading in backend logs

---

### Issue 3: Out of Memory Error
**Error:** `CUDA out of memory` or `RuntimeError: CUDA out of memory`

**Solutions:**
1. Use CPU instead of GPU:
   ```python
   device = torch.device('cpu')  # In model files
   ```

2. Reduce batch size:
   ```bash
   python backend/train/train_unet.py --batch_size 4
   ```

3. Clear GPU cache:
   ```python
   import torch
   torch.cuda.empty_cache()
   ```

---

## 📊 Database Issues

### Issue 1: Database Corruption
**Error:** `database disk image is malformed`

**Solution:**
```bash
rm agrismart.db
python backend/app.py
```

### Issue 2: Can't Query Market Prices
**Error:** `No market price data found`

**Solutions:**
1. Check Demo Mode is enabled in .env
   ```env
   MARKET_PRICE_API_KEY=your_api_key_here  # Leave as "your_api_key_here" to use demo data
   ```

2. Insert sample data manually:
   ```python
   from backend.app import app, db
   from backend.database.models import MarketPrice
   
   with app.app_context():
       sample = MarketPrice(
           commodity='Tomato',
           state='Maharashtra',
           district='Pune',
           market='Pune Mandi',
           min_price=1500,
           modal_price=1800,
           max_price=2000,
           price_date='2026-08-15',
           is_demo_data=True
       )
       db.session.add(sample)
       db.session.commit()
   ```

---

## 🧪 Testing Issues

### Issue 1: Pytest Fails to Run
**Error:** `ModuleNotFoundError: No module named 'pytest'`

**Solution:**
```bash
pip install pytest
python -m pytest backend/tests -v
```

### Issue 2: Specific Test Fails
**View detailed output:**
```bash
python -m pytest backend/tests/test_crop_recommendation.py -v -s
```

---

## 🚀 Deployment Issues

### Issue 1: Gunicorn Won't Start
**Error:** `ModuleNotFoundError: No module named 'gunicorn'`

**Solution:**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

### Issue 2: Static Files Not Serving
**Solution:** In production, serve frontend build separately:
```bash
# Build frontend first
npm run build

# Serve build directory
serve -l 3000 dist/
```

---

## 📱 Browser-Specific Issues

### Chrome: Localhost Privacy Error
**Solution:** Use http:// (not https://) for localhost development

### Firefox: Mixed Content
**Error:** `Blocked mixed HTTP/HTTPS content`

**Solution:** Use all http:// for development

### Safari: CORS Issues
**Solution:** Enable developer tools → Disable cache

---

## 🔍 Debugging Tips

### Enable Verbose Logging
**Backend:**
```python
# In backend/app.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Frontend:**
```javascript
// In src/App.jsx
window.DEBUG = true;
console.log('[DEBUG]', 'message');
```

### Check Network Requests
1. Open DevTools: `F12`
2. Go to Network tab
3. Filter by `api`
4. Check response status and data

### Backend Log Output
```bash
python backend/app.py 2>&1 | tee backend.log
```

### Frontend Build Analysis
```bash
npm run build
npm run preview
```

---

## 📞 Getting Help

### Debug Information to Collect
1. **Full Error Message** - Copy entire error
2. **Console Output** - `python backend/app.py` output
3. **Browser Console** - `F12` → Console tab
4. **Network Requests** - `F12` → Network tab
5. **Environment** - Python version, Node version, OS

### Useful Commands
```bash
# Check Python version
python --version

# Check Node version
node --version

# List all processes on ports
netstat -ano  # Windows
lsof -i | grep LISTEN  # Mac/Linux

# Check if backend is responding
curl -i http://127.0.0.1:5000/api/health
```

---

## 🎯 Quick Fix Summary

| Issue | Quick Fix |
|-------|-----------|
| Port in use | `netstat -ano \| findstr :5000` then `taskkill` |
| PyTorch error | `pip install torch --index-url https://download.pytorch.org/whl/cpu` |
| CORS error | Check backend running, not localhost |
| CSS broken | `Ctrl+Shift+Delete` (clear cache) |
| npm fails | `npm install --legacy-peer-deps` |
| Database error | `rm agrismart.db` |
| Models missing | Check logs, system works in fallback mode |

---

**Still stuck? Check the logs and rebuild! 🔧**
