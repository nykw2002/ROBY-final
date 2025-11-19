# Quick Start Checklist

Follow this checklist to get the PPR Analysis System running in under 10 minutes.

## Prerequisites Check

- [ ] Python 3.8+ installed: `python --version`
- [ ] Node.js 18+ installed: `node --version`
- [ ] npm installed: `npm --version`
- [ ] Anthropic API key: [Get one here](https://console.anthropic.com/)

---

## Step 1: AI Component (5 minutes)

```bash
cd ai-component
```

- [ ] Create virtual environment: `python -m venv venv`
- [ ] Activate venv:
  - Windows: `venv\Scripts\activate`
  - Mac/Linux: `source venv/bin/activate`
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Copy env file: `copy .env.example .env` (Windows) or `cp .env.example .env` (Mac/Linux)
- [ ] **IMPORTANT**: Open `.env` and add your Anthropic API key
- [ ] Start service: `uvicorn app.main:app --reload --port 8001`
- [ ] Verify: Open [http://localhost:8001/health](http://localhost:8001/health)
  - Should see: `{"status": "healthy", "api_key_configured": true}`

**✅ Leave this terminal open and running**

---

## Step 2: Backend (3 minutes)

**Open a NEW terminal**

```bash
cd backend
```

- [ ] Create virtual environment: `python -m venv venv`
- [ ] Activate venv:
  - Windows: `venv\Scripts\activate`
  - Mac/Linux: `source venv/bin/activate`
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Start service: `uvicorn app.main:app --reload --port 8000`
- [ ] Verify: Open [http://localhost:8000/api/process/health](http://localhost:8000/api/process/health)
  - Should see: `{"backend": "healthy", "ai_component": "healthy", "pdf_extractor": "ready"}`

**✅ Leave this terminal open and running**

---

## Step 3: Frontend (2 minutes)

**Open a NEW terminal**

```bash
cd frontend
```

- [ ] Install dependencies: `npm install`
- [ ] Start development server: `npm run dev`
- [ ] Verify: Open [http://localhost:3000](http://localhost:3000)
  - Should see the PPR Analysis dashboard

**✅ Leave this terminal open and running**

---

## Step 4: Test the System (3 minutes)

### Create a Template

- [ ] Click "**+ New Template**" button
- [ ] Fill in the form:
  - Name: `Test Analysis`
  - File Type: `PPR-Rx`
  - Prompt: `Summarize the key points in this document`
- [ ] Click "**Create Template**"
- [ ] Verify template appears in dashboard

### Run an Analysis

- [ ] Click "**Run**" on your template
- [ ] Upload a PDF file (any PDF will work for testing)
- [ ] Click "**Run Analysis**"
- [ ] Wait 30-120 seconds
- [ ] **Success!** You should see:
  - AI-generated answer
  - Three evaluation metrics (Groundedness, Accuracy, Relevance)
  - Overall score with color coding

---

## Troubleshooting

### ❌ AI Component won't start

**Check:**
- [ ] Did you add your API key to `.env`?
- [ ] Is the API key valid?
- [ ] Did you activate the virtual environment?

**Fix:** Make sure `.env` contains: `ANTHROPIC_API_KEY=sk-ant-api03-...`

---

### ❌ Backend shows "ai_component: unhealthy"

**Check:**
- [ ] Is AI Component running on port 8001?
- [ ] Can you access [http://localhost:8001/health](http://localhost:8001/health)?

**Fix:** Make sure Step 1 terminal is still running

---

### ❌ Frontend shows connection errors

**Check:**
- [ ] Is Backend running on port 8000?
- [ ] Can you access [http://localhost:8000/health](http://localhost:8000/health)?

**Fix:** Make sure Step 2 terminal is still running

---

### ❌ File upload fails

**Check:**
- [ ] Is the file a PDF?
- [ ] Is the file under 50MB?

**Fix:** Use a valid PDF file (not encrypted)

---

## Quick Commands Reference

### Start All Services (Manual)

**Terminal 1 - AI Component:**
```bash
cd ai-component
venv\Scripts\activate   # Windows
uvicorn app.main:app --reload --port 8001
```

**Terminal 2 - Backend:**
```bash
cd backend
venv\Scripts\activate   # Windows
uvicorn app.main:app --reload --port 8000
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
```

### Or Use Startup Script

**Windows:**
```bash
start-all.bat
```

**Mac/Linux:**
```bash
chmod +x start-all.sh
./start-all.sh
```

---

## What's Next?

Once everything is running:

1. ✅ **Explore** - Try different prompts and file types
2. ✅ **Customize** - Create templates for your specific use cases
3. ✅ **Read Docs** - Check out [README.md](README.md) for advanced features
4. ✅ **API Docs** - Visit [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Important URLs

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | [http://localhost:3000](http://localhost:3000) | Main UI |
| Backend Docs | [http://localhost:8000/docs](http://localhost:8000/docs) | API Reference |
| Backend Health | [http://localhost:8000/api/process/health](http://localhost:8000/api/process/health) | System Status |
| AI Component Docs | [http://localhost:8001/docs](http://localhost:8001/docs) | AI API Reference |
| AI Component Health | [http://localhost:8001/health](http://localhost:8001/health) | AI Status |

---

## Expected Processing Times

- **Text Extraction**: < 5 seconds
- **AI Analysis**: 30-120 seconds
- **Evaluation**: 15-30 seconds
- **Total**: 1-2 minutes per analysis

---

## Success Indicators

You know everything is working when:

✅ All three terminals show "Application startup complete"
✅ All health checks return "healthy"
✅ Frontend loads without errors
✅ You can create a template
✅ You can upload a PDF
✅ You get analysis results with metrics

---

## Common First-Time Mistakes

1. ❌ Forgetting to add API key to `.env`
2. ❌ Not activating virtual environment
3. ❌ Starting services in wrong order
4. ❌ Using encrypted or corrupted PDFs
5. ❌ Closing terminal windows too early

---

## Getting Help

If you're stuck:

1. Check terminal logs for error messages
2. Verify all health endpoints are green
3. Read [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions
4. Check [API_REFERENCE.md](API_REFERENCE.md) for API details

---

**Total Setup Time**: ~10 minutes
**Ready to use**: ✅ YES!

🚀 **Happy Analyzing!**
