# Setup Guide - PPR Analysis System

Step-by-step guide to get the PPR Analysis System running on your machine.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8 or higher**
  - Check: `python --version`
  - Download: [python.org](https://www.python.org/downloads/)

- **Node.js 18 or higher**
  - Check: `node --version`
  - Download: [nodejs.org](https://nodejs.org/)

- **npm or yarn**
  - Check: `npm --version`
  - Comes with Node.js

- **Anthropic API Key**
  - Get one at: [console.anthropic.com](https://console.anthropic.com/)

## Step 1: Clone or Navigate to Project

```bash
cd "C:\Users\nicul\OneDrive\Desktop\Final ROBY"
```

## Step 2: Setup AI Component

This is the core AI service that communicates with Anthropic's API.

```bash
# Navigate to AI component
cd ai-component

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux

# Edit .env file and add your API key
# Open .env in a text editor and replace:
# ANTHROPIC_API_KEY=your-api-key-here
# with your actual API key

# Test the installation
python -c "import anthropic; print('✓ Dependencies installed successfully')"
```

**Start the AI Component:**
```bash
uvicorn app.main:app --reload --port 8001
```

Keep this terminal open. You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8001
INFO:     Application startup complete.
```

Test it: Open [http://localhost:8001/health](http://localhost:8001/health) in your browser. You should see:
```json
{
  "status": "healthy",
  "api_key_configured": true
}
```

## Step 3: Setup Backend

Open a **new terminal window**.

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (optional - defaults are fine for local development)
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux

# The default AI_SERVICE_URL is http://localhost:8001
# Only edit .env if your AI component is on a different host/port

# Test the installation
python -c "import fastapi; import pdfplumber; print('✓ Dependencies installed successfully')"
```

**Start the Backend:**
```bash
uvicorn app.main:app --reload --port 8000
```

Keep this terminal open. You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

Test it: Open [http://localhost:8000/api/process/health](http://localhost:8000/api/process/health) in your browser. You should see:
```json
{
  "backend": "healthy",
  "ai_component": "healthy",
  "pdf_extractor": "ready"
}
```

## Step 4: Setup Frontend

Open a **new terminal window** (you should now have 3 terminals open).

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Create .env.local file (optional - defaults are fine for local development)
copy .env.local.example .env.local   # Windows
# cp .env.local.example .env.local   # macOS/Linux

# The default NEXT_PUBLIC_BACKEND_URL is http://localhost:8000
# Only edit .env.local if your backend is on a different host/port
```

**Start the Frontend:**
```bash
npm run dev
```

You should see:
```
- ready started server on 0.0.0.0:3000, url: http://localhost:3000
- event compiled client and server successfully
```

## Step 5: Access the Application

Open your web browser and go to: [http://localhost:3000](http://localhost:3000)

You should see the PPR Analysis dashboard!

## Step 6: Test the System

### Create Your First Template

1. Click "**+ New Template**" button
2. Fill in the form:
   - **Template Name**: "Test Analysis"
   - **File Type**: Select "PPR-Rx"
   - **Analysis Prompt**: "Summarize the key points in this document"
3. Click "**Create Template**"
4. You'll be redirected to the dashboard

### Run an Analysis

1. Click the "**Run**" button on your template
2. Upload a PDF file (drag-and-drop or click to browse)
3. Click "**Run Analysis**"
4. Wait for processing (30-120 seconds depending on file size)
5. View results with AI answer and evaluation metrics!

## Troubleshooting

### AI Component Issues

**Error: "ANTHROPIC_API_KEY not provided"**
- Solution: Make sure you created the `.env` file in `ai-component/` and added your API key

**Error: "Module 'anthropic' not found"**
- Solution: Activate your virtual environment and run `pip install -r requirements.txt`

### Backend Issues

**Error: "Connection refused to AI component"**
- Solution: Make sure the AI component is running on port 8001
- Check: [http://localhost:8001/health](http://localhost:8001/health)

**Error: "Module 'pdfplumber' not found"**
- Solution: Activate your virtual environment and run `pip install -r requirements.txt`

### Frontend Issues

**Error: "Cannot GET /api/templates"**
- Solution: Make sure the backend is running on port 8000
- Check: [http://localhost:8000/health](http://localhost:8000/health)

**Error: "npm install" fails**
- Solution: Make sure you have Node.js 18+ installed
- Try: `npm cache clean --force` then `npm install` again

### General Issues

**Port already in use**
- Solution: Change the port numbers:
  - AI Component: `uvicorn app.main:app --reload --port 8002`
  - Backend: `uvicorn app.main:app --reload --port 8001` and update frontend's `.env.local`
  - Frontend: `npm run dev -- -p 3001`

**Virtual environment activation fails**
- Windows PowerShell: Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Or use Command Prompt instead of PowerShell

## Stopping the Services

To stop any service, press `Ctrl+C` in its terminal window.

To deactivate the Python virtual environment:
```bash
deactivate
```

## Next Steps

- Read the [README.md](README.md) for detailed architecture information
- Explore the API documentation:
  - AI Component: [http://localhost:8001/docs](http://localhost:8001/docs)
  - Backend: [http://localhost:8000/docs](http://localhost:8000/docs)
- Create more templates with different prompts
- Test with various PDF files

## Production Deployment

For production deployment, see the **Deployment** section in [README.md](README.md).

Key differences for production:
- Use proper environment variable management
- Set up HTTPS/SSL certificates
- Configure proper CORS origins
- Use production-grade databases
- Set up monitoring and logging
- Scale AI component independently

## Getting Help

If you encounter issues:
1. Check the terminal logs for error messages
2. Verify all services are running and healthy
3. Check the [README.md](README.md) for more details
4. Contact the development team

Happy analyzing! 🚀
