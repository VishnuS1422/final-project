# QUICK START GUIDE
## Get Running in 5 Minutes

### Method 1: Automated Setup (Recommended)

```bash
# Run the setup script
python setup.py
```

This will automatically:
- Check Python version
- Install dependencies
- Create directories
- Train the ML model

Then start the application:
```bash
cd backend
python app.py
```

---

### Method 2: Manual Setup

**Step 1: Install Dependencies**
```bash
pip install -r requirements.txt
```

**Step 2: Train Model**
```bash
cd backend
python train_model.py
```

**Step 3: Run Application**
```bash
python app.py
```

---

### Access the Application

Open browser: **http://localhost:5000**

---

### Test the System

Try these URLs:

✅ **Safe**: `https://www.google.com`

⚠️ **Suspicious**: `http://paypal-verify-account.tk/login.php`

---

### Troubleshooting

**Problem**: `ModuleNotFoundError`
**Solution**: `pip install -r requirements.txt`

**Problem**: `Model not trained` error
**Solution**: Run `python train_model.py` in backend folder

**Problem**: Port 5000 already in use
**Solution**: Change PORT in `backend/config.py`

---

### File Locations

- **Main App**: `backend/app.py`
- **Database**: `data/phishing_detection.db` (auto-created)
- **ML Model**: `models/phishing_model.pkl` (auto-created)
- **Frontend**: `frontend/templates/index.html`

---

### For Viva/Demo

1. Show live demo: Analyze a phishing URL
2. Explain risk factors displayed
3. Show database entry created
4. Explain hybrid scoring (40% rules + 60% ML)
5. Discuss feature importance
6. Answer questions from README Section 8

---

**Need Help?** Check `README.md` for full documentation
