# PPR Analysis System

AI-powered PDF analysis system for PPR documents using Anthropic Claude with evaluation metrics and tool-based architecture.

## Architecture Overview

The system uses a **file path-based microservice architecture** where PDF extraction happens in the AI component, making it production-ready and scalable.

```
┌──────────────────────────────────────────────────────────────┐
│                        USER WORKFLOW                          │
└────────────┬─────────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────┐
    │   Next.js       │  Frontend (Port 3000)
    │   Frontend      │  - Template management (with formatting instructions)
    │                 │  - File upload (drag-and-drop)
    │                 │  - Results display with metrics
    └────────┬────────┘
             │ HTTP POST /api/process
             ▼
    ┌─────────────────┐
    │   FastAPI       │  Backend (Port 8000)
    │   Backend       │  - Template CRUD API
    │                 │  - Save PDFs to storage
    │                 │  - Send PDF paths to AI component
    └────────┬────────┘
             │ HTTP POST /analyze (with file_path)
             ▼
    ┌─────────────────┐
    │  AI Component   │  AI Component (Port 8001)
    │   (FastAPI)     │  - Load PDFs from paths
    │                 │  - Extract text (pdfplumber/OCR)
    │                 │  - Claude Sonnet 4 analysis with tools
    │                 │  - Evaluation metrics
    │                 │  - Return answer + metrics
    └────────┬────────┘
             │
             ▼
       Anthropic API
      (Claude Sonnet 4)
```

### Key Architecture Features

✅ **File Path-Based**: Backend sends PDF paths, not content (production-ready)
✅ **Separation of Concerns**: AI component handles all AI processing
✅ **Tool-Based Analysis**: Claude searches documents instead of reading everything
✅ **Scalable**: Each service can scale independently
✅ **Cloud-Ready**: Easy to swap local storage with S3/Azure

## Features

### 1. Template Management
- Create reusable analysis templates with custom prompts
- Define file types (PPR-Rx or PPR-Vx)
- **Formatting instructions** for answer presentation (e.g., "Use bullet points", "Number sections")
- Dashboard to view and manage templates
- Full CRUD operations

### 2. PDF Processing
- Upload multiple PDF files (drag-and-drop or file picker)
- Auto-detection of scanned vs regular PDFs
- Text extraction with pdfplumber (in AI component)
- OCR support placeholder (MistralOCR - to be implemented)
- Handles large PDFs (50-1000 pages, up to 500KB text)

### 3. AI Analysis
- **Claude Sonnet 4** (`claude-sonnet-4-20250514`) with 8000 max tokens
- **Tool-based architecture** for efficient processing:
  - `view_file` - View specific sections
  - `search_text` - Search with regex patterns
  - `analyze_data` - Count and analyze patterns
- Custom prompt-based analysis
- Formatting instructions support
- Comprehensive document analysis

### 4. Evaluation Metrics
- **Groundedness**: Claims verification against source documents (0.0-1.0)
- **Accuracy**: Factual correctness checking (0.0-1.0)
- **Relevance**: Query alignment assessment (0.0-1.0)
- **Overall Score**: Average of all metrics
- **Quality Threshold**: Flags answers below 80% for review
- Detailed justifications for each metric

## Quick Start

See [QUICK_START.md](QUICK_START.md) for a complete 10-minute setup guide.

### Prerequisites
- Python 3.8+
- Node.js 18+
- Anthropic API key ([Get one here](https://console.anthropic.com/))

### 1. AI Component Setup (5 minutes)

```bash
cd ai-component

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Configure API key
copy .env.example .env  # Windows
# cp .env.example .env  # Mac/Linux
# Edit .env and add your ANTHROPIC_API_KEY

# Run the service
uvicorn app.main:app --reload --port 8001
```

Verify: [http://localhost:8001/health](http://localhost:8001/health)

### 2. Backend Setup (3 minutes)

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run the service
uvicorn app.main:app --reload --port 8000
```

Verify: [http://localhost:8000/api/process/health](http://localhost:8000/api/process/health)

### 3. Frontend Setup (2 minutes)

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Access: [http://localhost:3000](http://localhost:3000)

## Usage Flow

### 1. Create Template
- Click "**+ New Template**"
- Enter template name (e.g., "PPR Analysis")
- Select file type (PPR-Rx or PPR-Vx)
- Write analysis prompt (e.g., "Summarize key findings")
- *(Optional)* Add formatting instructions (e.g., "Use bullet points")
- Click "**Create Template**"

### 2. Run Analysis
- From dashboard, click "**Run**" on a template
- Upload PDF file(s) via drag-and-drop or file picker
- Click "**Run Analysis**"
- Wait for processing (typically 30-120 seconds for small files, 2-5 minutes for large files)

### 3. View Results
- Read AI-generated analysis (formatted according to instructions)
- Review evaluation metrics with justifications
- Check overall score and review flag

## API Documentation

### AI Component (Port 8001)
- `POST /analyze` - Analyze PDF files with AI (receives file paths)
- `POST /evaluate` - Evaluate answer quality metrics
- `GET /health` - Health check
- Interactive docs: [http://localhost:8001/docs](http://localhost:8001/docs)

### Backend (Port 8000)
- `POST /api/templates` - Create template
- `GET /api/templates` - List all templates
- `GET /api/templates/{id}` - Get specific template
- `PUT /api/templates/{id}` - Update template
- `DELETE /api/templates/{id}` - Delete template
- `POST /api/process` - Process files with template
- `GET /api/process/health` - Health check
- Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

See [API_REFERENCE.md](API_REFERENCE.md) for detailed API specifications.

## Project Structure

```
Final ROBY/
├── ai-component/                    # AI microservice
│   ├── app/
│   │   ├── services/
│   │   │   ├── analyzer.py         # Claude analysis with tools
│   │   │   ├── evaluator.py        # Metrics evaluation
│   │   │   ├── tools.py            # Analysis tools (view, search, analyze)
│   │   │   ├── pdf_extractor.py    # PDF text extraction
│   │   │   ├── file_loader.py      # Load PDFs from paths
│   │   │   └── content_manager.py  # Large file handling
│   │   ├── models/schemas.py       # Pydantic models
│   │   └── main.py                 # FastAPI app
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── backend/                         # Backend API
│   ├── app/
│   │   ├── routers/
│   │   │   ├── templates.py        # Template CRUD
│   │   │   └── processing.py       # File processing & orchestration
│   │   ├── services/
│   │   │   ├── ai_client.py        # AI component client
│   │   │   └── template_storage.py # Template persistence (JSON)
│   │   ├── models/schemas.py       # Pydantic models
│   │   └── main.py                 # FastAPI app
│   ├── storage/
│   │   ├── templates/              # Template JSON files
│   │   └── pdfs/                   # Temporary PDF storage
│   ├── requirements.txt
│   └── README.md
│
├── frontend/                        # Next.js frontend
│   ├── app/
│   │   ├── page.tsx                # Dashboard
│   │   ├── create/page.tsx         # Create template
│   │   └── run/[id]/page.tsx       # Run analysis
│   ├── components/
│   │   ├── Dashboard.tsx           # Template list with formatting preview
│   │   ├── TemplateForm.tsx        # Template form with formatting field
│   │   ├── FileUpload.tsx          # Drag-and-drop uploader
│   │   └── ResultsDisplay.tsx      # Results with metrics
│   ├── lib/
│   │   ├── api.ts                  # Backend API client
│   │   └── types.ts                # TypeScript types
│   ├── package.json
│   └── README.md
│
├── AI_ARCHITECTURE.md               # Tool-based architecture explanation
├── ARCHITECTURE_CHANGES.md          # File path-based changes
├── QUICK_START.md                   # 10-minute setup guide
├── TROUBLESHOOTING.md               # Common issues & fixes
├── API_REFERENCE.md                 # API documentation
├── test.py                          # Original test file (deprecated)
└── README.md                        # This file
```

## Configuration

### Environment Variables

**AI Component** (`.env`):
```env
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

**Backend** (`.env` - optional):
```env
AI_SERVICE_URL=http://localhost:8001
```

**Frontend** (`.env.local` - optional):
```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

## Development

### Running All Services

You'll need 3 terminal windows:

**Terminal 1 - AI Component:**
```bash
cd ai-component
venv\Scripts\activate  # Windows: venv\Scripts\activate
uvicorn app.main:app --reload --port 8001
```

**Terminal 2 - Backend:**
```bash
cd backend
venv\Scripts\activate  # Windows: venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
```

### Health Check URLs

- AI Component: [http://localhost:8001/health](http://localhost:8001/health)
- Backend: [http://localhost:8000/api/process/health](http://localhost:8000/api/process/health)
- Frontend: [http://localhost:3000](http://localhost:3000)

### Testing the System

See [QUICK_START.md](QUICK_START.md) for a complete testing guide.

## Performance

### Expected Processing Times

| File Size | Extraction | Analysis | Evaluation | Total |
|-----------|-----------|----------|------------|-------|
| < 100KB (< 50 pages) | < 5s | 30-60s | 15-30s | 1-2 min |
| 100-300KB (50-150 pages) | < 10s | 60-120s | 20-40s | 2-3 min |
| 300-500KB (150-250 pages) | < 15s | 2-3 min | 30-60s | 3-5 min |
| > 500KB (250+ pages) | < 30s | 5+ min | 1-2 min | 6-8 min |

## Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues and solutions.

### Quick Fixes

**AI Component won't start:**
- Check that `.env` file exists in `ai-component/` directory
- Verify `ANTHROPIC_API_KEY` is set correctly
- Ensure port 8001 is not in use

**Backend shows "ai_component: unhealthy":**
- Make sure AI Component is running on port 8001
- Check [http://localhost:8001/health](http://localhost:8001/health)

**Frontend shows connection errors:**
- Verify Backend is running on port 8000
- Check [http://localhost:8000/api/process/health](http://localhost:8000/api/process/health)

## Security Notes

⚠️ **Important**:
- Never commit `.env` files with API keys
- The original `test.py` file contained a hardcoded API key (line 49) - this has been removed
- Always use environment variables for sensitive credentials
- Configure CORS appropriately for production

## Deployment

### Production Architecture

```
Frontend (Vercel/Netlify)
    ↓
Backend (AWS/Azure/GCP) → S3/Blob Storage for PDFs
    ↓
AI Component (AWS/Azure/GCP) → Downloads from S3/Blob
    ↓
Anthropic API
```

### Deployment Steps

**1. AI Component**
- Deploy as containerized microservice (Docker)
- Set `ANTHROPIC_API_KEY` environment variable
- Scale independently based on load
- Update `FileLoader` to support S3/Azure Blob

**2. Backend**
- Deploy with cloud storage integration (S3/Azure)
- Update PDF storage to use cloud URLs instead of local paths
- Set `AI_SERVICE_URL` to AI component endpoint
- Configure CORS for frontend domain

**3. Frontend**
- Build: `npm run build`
- Deploy static build to Vercel/Netlify
- Set `NEXT_PUBLIC_BACKEND_URL` to backend endpoint

See [ARCHITECTURE_CHANGES.md](ARCHITECTURE_CHANGES.md) for production deployment notes.

## Key Technologies

- **AI Model**: Claude Sonnet 4 (`claude-sonnet-4-20250514`)
- **Backend**: FastAPI (Python)
- **Frontend**: Next.js 14 (React, TypeScript)
- **PDF Extraction**: pdfplumber
- **API Client**: httpx (async)
- **Storage**: JSON files (local), S3-ready architecture

## Documentation

- [AI_ARCHITECTURE.md](AI_ARCHITECTURE.md) - Tool-based AI architecture explanation
- [ARCHITECTURE_CHANGES.md](ARCHITECTURE_CHANGES.md) - File path-based architecture details
- [QUICK_START.md](QUICK_START.md) - 10-minute setup guide
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues and fixes
- [API_REFERENCE.md](API_REFERENCE.md) - Complete API documentation

## Roadmap

### Phase 1 (Current)
- [x] Tool-based AI architecture
- [x] Template management with formatting instructions
- [x] PDF text extraction (pdfplumber)
- [x] Evaluation metrics
- [x] File path-based processing

### Phase 2 (Next)
- [ ] MistralOCR integration for scanned PDFs
- [ ] Cloud storage integration (S3/Azure)
- [ ] User authentication
- [ ] Database integration (PostgreSQL)

### Phase 3 (Future)
- [ ] Export results to PDF/Word
- [ ] Batch processing support
- [ ] Analysis history and caching
- [ ] Custom evaluation metric weights
- [ ] Multi-language support
- [ ] Advanced analytics dashboard

## Contributing

This is a proprietary project. For internal development:

1. Create a feature branch
2. Make changes with clear commit messages
3. Test thoroughly (all 3 services)
4. Submit pull request with description

## License

Proprietary - All Rights Reserved

## Support

For issues, questions, or feature requests:
- GitHub Issues: [https://github.com/nykw2002/ROBY-final/issues](https://github.com/nykw2002/ROBY-final/issues)
- Internal Team Contact: [Contact development team]

---

**Built with ❤️ using Claude Sonnet 4 and modern web technologies**
