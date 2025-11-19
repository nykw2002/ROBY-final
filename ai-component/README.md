# AI Component Service

AI-powered file analysis and evaluation microservice using Anthropic Claude.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

3. Run the service:
```bash
# Development
uvicorn app.main:app --reload --port 8001

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

## Endpoints

### POST /analyze
Analyze files based on user prompt with AI tool calling.

**Request:**
```json
{
  "request_id": "uuid",
  "element_name": "PPR Analysis",
  "file_type": "PPR-Rx",
  "prompt": "Analyze this document",
  "files": [
    {
      "filename": "doc.pdf",
      "content": "extracted text"
    }
  ],
  "request_type": "analysis"
}
```

**Response:**
```json
{
  "request_id": "uuid",
  "answer": "AI analysis result"
}
```

### POST /evaluate
Evaluate AI answer for quality metrics.

**Request:**
```json
{
  "request_id": "uuid",
  "question": "original prompt",
  "answer": "AI response",
  "source_documents": [
    {
      "filename": "doc.pdf",
      "content": "text"
    }
  ],
  "request_type": "evaluation"
}
```

**Response:**
```json
{
  "request_id": "uuid",
  "answer": "AI response",
  "metrics": {
    "groundedness": {
      "score": 0.9,
      "justification": "..."
    },
    "accuracy": {
      "score": 0.95,
      "justification": "..."
    },
    "relevance": {
      "score": 0.85,
      "justification": "..."
    },
    "overall_score": 0.9,
    "needs_review": false
  }
}
```

## Architecture

- **analyzer.py**: Main AI analysis with tool calling
- **evaluator.py**: Evaluation metrics (Groundedness, Accuracy, Relevance)
- **tools.py**: Separated analysis tools (view_file, search_text, analyze_data)
- **schemas.py**: Pydantic models for API
