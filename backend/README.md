# Backend Service

Backend API for PPR PDF analysis application.

## Features

- Template management (CRUD operations)
- PDF file upload and text extraction
- Integration with AI Component for analysis
- Evaluation metrics collection

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env if AI component is not on localhost:8001
```

3. Run the service:
```bash
# Development
uvicorn app.main:app --reload --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API Endpoints

### Templates

- `POST /api/templates` - Create template
- `GET /api/templates` - List all templates
- `GET /api/templates/{id}` - Get template by ID
- `PUT /api/templates/{id}` - Update template
- `DELETE /api/templates/{id}` - Delete template

### Processing

- `POST /api/process` - Process PDF files with template
  - Form data: `template_id` (string), `files` (PDF files)
  - Returns: AI answer + evaluation metrics

### Health

- `GET /health` - Backend health check
- `GET /api/process/health` - Full system health (backend + AI component)

## Architecture

- **Templates Router**: Manages analysis templates
- **Processing Router**: Handles file uploads and orchestrates AI analysis
- **Template Storage**: Local JSON-based storage
- **PDF Extractor**: Extracts text from PDFs (pdfplumber + OCR placeholder)
- **AI Client**: Communicates with AI Component microservice

## Storage

- Templates: `storage/templates/templates.json`
- Uploads: `storage/uploads/` (temporary files, auto-cleaned)
