# 🔧 MemoDesk - Troubleshooting Guide

## ❌ Problem 1: "TemplateNotFound: index.html"

### **Root Cause:**
You're running `app.py` from the **wrong directory**. Flask can't find the `templates/` folder.

### **Solution:**

#### **Option A: Use the Startup Scripts (RECOMMENDED)**

**Windows:**
```cmd
REM Double-click this file or run:
start.bat
```

**Mac/Linux:**
```bash
# Make executable first (one time):
chmod +x start.sh

# Then run:
./start.sh
```

**Or use the Python script:**
```bash
python run.py
```

These scripts automatically:
- ✓ Change to the correct directory
- ✓ Verify folder structure
- ✓ Start the server properly

---

#### **Option B: Manual Fix**

**Step 1: Navigate to project folder**
```cmd
REM Windows:
cd C:\path\to\memodesk_organized

# Mac/Linux:
cd /path/to/memodesk_organized
```

**Step 2: Verify structure**
```cmd
REM Windows:
dir

# Mac/Linux:
ls -la
```

You should see:
```
app.py
run.py
start.bat / start.sh
templates/
static/
schema.sql
requirements.txt
```

**Step 3: Run from project root**
```bash
python run.py
```

---

## ❌ Problem 2: Raw HTML with Jinja Tags Showing

**Symptoms:**
- Page shows `{% extends 'base.html' %}`
- Curly braces `{{ }}` visible
- No styling applied

### **Root Cause:**
Browser is opening the HTML file **directly** (file://) instead of through Flask server.

### **Solution:**

**❌ WRONG:**
```
file:///D:/memodesk_organized/templates/memos.html
```

**✓ CORRECT:**
```
http://localhost:5000/memos
```

**Steps:**
1. Make sure Flask server is running (`python run.py`)
2. Look for this message:
   ```
   🚀 Starting server at http://localhost:5000
   ```
3. Open browser and go to: `http://localhost:5000`
4. **Never** open HTML files directly from file explorer!

---

## ✅ Correct Startup Checklist

```
1. [ ] Open terminal/command prompt
2. [ ] Navigate to memodesk_organized folder
3. [ ] Run: python run.py
4. [ ] Wait for "Starting server" message
5. [ ] Open browser
6. [ ] Go to: http://localhost:5000
7. [ ] See working dashboard with styling
```

---

## 🎨 New Features Added (Version 2.0)

### **Background Animations:**
- ✨ Animated gradient background (subtle color shift)
- ✨ Radial gradient overlays for depth
- ✨ Smooth 15-second gradient animation loop

### **Card Animations:**
- ✨ Stat cards: Hover lift + shimmer effect
- ✨ Icon pulse animation (2s loop)
- ✨ Smooth scale transform on hover
- ✨ Glow shadow effect

### **Table Animations:**
- ✨ Row slide + gradient background on hover
- ✨ Amber accent bar on left side
- ✨ Smooth cubic-bezier transitions

### **Button Animations:**
- ✨ Ripple effect on click
- ✨ Lift animation on hover
- ✨ Shadow depth change

### **Navigation:**
- ✨ Active link glow effect (pulsing)
- ✨ Smooth hover transitions

### **Department Cards:**
- ✨ Staggered slide-in animation
- ✨ Each card delays 0.1s
- ✨ Bounce effect on hover

---

## 🗂️ Folder Structure (MUST MATCH EXACTLY)

```
memodesk_organized/
├── 📄 run.py              ← NEW: Use this to start!
├── 📄 start.bat           ← NEW: Windows startup
├── 📄 start.sh            ← NEW: Mac/Linux startup
├── 📄 app.py
├── 📄 schema.sql
├── 📄 requirements.txt
│
├── 📁 templates/
│   ├── base.html
│   ├── index.html
│   ├── memos.html
│   ├── form.html
│   ├── view.html
│   └── departments.html
│
└── 📁 static/
    ├── css/
    │   └── style.css      ← UPDATED: New animations!
    └── js/
        └── main.js
```

---

## 🐛 Common Errors & Fixes

### Error: "No module named 'flask'"
**Fix:**
```bash
pip install flask
# or
pip install -r requirements.txt
```

### Error: "Permission denied: run.py"
**Fix (Mac/Linux):**
```bash
chmod +x run.py start.sh
```

### Error: "Port 5000 already in use"
**Fix:** Edit `run.py` line 33:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change to 5001
```

### Error: CSS not loading (plain white page)
**Cause:** Static folder not found  
**Fix:** Make sure you're running from project root with `run.py`

---

## 🎯 Quick Test

Run this to verify everything works:

```bash
cd memodesk_organized
python run.py
```

Expected output:
```
📂 Working directory: /path/to/memodesk_organized
✓ Templates folder: True
✓ Static folder: True

✅ Database initialized
🚀 Starting server at http://localhost:5000
```

Then open: `http://localhost:5000`

You should see:
- ✅ Animated gradient background
- ✅ Navy sidebar with amber accent
- ✅ 4 stat cards with hover animations
- ✅ Recent memos table
- ✅ Smooth animations everywhere

---

## 📊 Animation CSS Reference

### Background Gradient:
```css
animation: gradientShift 15s ease infinite;
```

### Stat Card Hover:
```css
transform: translateY(-4px) scale(1.02);
box-shadow: 0 12px 32px rgba(0,0,0,.12);
```

### Icon Pulse:
```css
animation: iconPulse 2s ease-in-out infinite;
```

### Department Cards Stagger:
```css
animation: slideInFromBottom 0.6s ease-out backwards;
animation-delay: 0.1s; /* increments per card */
```

---

## 🔍 Debug Mode

The app runs in **debug mode** by default:
- Auto-reloads when you edit files
- Shows detailed error messages
- Press `Ctrl+C` to stop server

---

## 📞 Still Having Issues?

1. **Verify folder structure:** Use `dir` (Windows) or `ls` (Mac/Linux)
2. **Check working directory:** Look at terminal output
3. **Use startup scripts:** Don't run `app.py` directly!
4. **Access via localhost:** Never open HTML files directly
5. **Check browser console:** Press F12 to see errors

---

**Remember:** Always use `run.py` or startup scripts, never `app.py` directly!
