# API Reference - PPR Analysis System

Complete reference for all API endpoints and data structures.

## Table of Contents
- [Backend → AI Component Communication](#backend--ai-component-communication)
- [Frontend → Backend Communication](#frontend--backend-communication)
- [Complete Flow Example](#complete-flow-example)

---

## Backend → AI Component Communication

### Analysis Request

**Endpoint:** `POST http://localhost:8001/analyze`

**Request JSON:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "element_name": "PPR Document Analysis",
  "file_type": "PPR-Rx",
  "prompt": "Analyze this document and extract all key findings",
  "files": [
    {
      "filename": "document1.pdf",
      "content": "Extracted text content from the PDF...",
      "metadata": {
        "extraction_method": "pdfplumber",
        "page_count": 15
      }
    },
    {
      "filename": "document2.pdf",
      "content": "More extracted text...",
      "metadata": {
        "extraction_method": "pdfplumber",
        "page_count": 8
      }
    }
  ],
  "request_type": "analysis"
}
```

**Response JSON:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "answer": "Based on the analysis of the uploaded documents...\n\nKey Findings:\n1. ...\n2. ...\n3. ..."
}
```

---

### Evaluation Request

**Endpoint:** `POST http://localhost:8001/evaluate`

**Request JSON:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "question": "Analyze this document and extract all key findings",
  "answer": "Based on the analysis of the uploaded documents...",
  "source_documents": [
    {
      "filename": "document1.pdf",
      "content": "Extracted text content..."
    }
  ],
  "request_type": "evaluation"
}
```

**Response JSON:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "answer": "Based on the analysis of the uploaded documents...",
  "metrics": {
    "groundedness": {
      "score": 0.92,
      "justification": "All major claims in the answer are directly supported by explicit statements in the source documents. The answer references specific sections and quotes from pages 3, 7, and 12."
    },
    "accuracy": {
      "score": 0.95,
      "justification": "The answer is highly accurate. All factual statements, numbers, and dates match the source documents exactly. No errors detected."
    },
    "relevance": {
      "score": 0.88,
      "justification": "The answer directly addresses the user's question about key findings. Includes one tangential detail about document structure that wasn't requested."
    },
    "overall_score": 0.916,
    "needs_review": false
  }
}
```

---

## Frontend → Backend Communication

### Create Template

**Endpoint:** `POST http://localhost:8000/api/templates`

**Request JSON:**
```json
{
  "name": "PPR Safety Analysis",
  "file_type": "PPR-Rx",
  "prompt": "Analyze this PPR document for safety concerns and compliance issues"
}
```

**Response JSON:**
```json
{
  "id": "abc123-def456-ghi789",
  "name": "PPR Safety Analysis",
  "file_type": "PPR-Rx",
  "prompt": "Analyze this PPR document for safety concerns and compliance issues",
  "created_at": "2025-01-19T10:30:00.000Z",
  "updated_at": "2025-01-19T10:30:00.000Z"
}
```

---

### List Templates

**Endpoint:** `GET http://localhost:8000/api/templates`

**Response JSON:**
```json
[
  {
    "id": "abc123-def456-ghi789",
    "name": "PPR Safety Analysis",
    "file_type": "PPR-Rx",
    "prompt": "Analyze this PPR document...",
    "created_at": "2025-01-19T10:30:00.000Z",
    "updated_at": "2025-01-19T10:30:00.000Z"
  },
  {
    "id": "xyz789-uvw456-rst123",
    "name": "PPR Quality Review",
    "file_type": "PPR-Vx",
    "prompt": "Review this document for quality metrics...",
    "created_at": "2025-01-19T11:15:00.000Z",
    "updated_at": "2025-01-19T11:15:00.000Z"
  }
]
```

---

### Delete Template

**Endpoint:** `DELETE http://localhost:8000/api/templates/{id}`

**Response:** 204 No Content

---

### Process Files

**Endpoint:** `POST http://localhost:8000/api/process`

**Request:** Multipart Form Data
```
template_id: abc123-def456-ghi789
files: [document1.pdf, document2.pdf]  (binary file data)
```

**Response JSON:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "template_name": "PPR Safety Analysis",
  "answer": "Based on the analysis of the uploaded PPR documents, the following safety concerns were identified:\n\n1. Hazard Assessment:\n   - High-risk areas identified on pages 4-6\n   - Mitigation strategies outlined on page 8\n\n2. Compliance Issues:\n   - Minor deviation from standard XYZ-123 (page 10)\n   - Recommended corrective action: Update section 3.2\n\n3. Overall Assessment:\n   - Document meets 95% of safety requirements\n   - No critical deficiencies found",
  "metrics": {
    "groundedness": {
      "score": 0.92,
      "justification": "All claims are well-supported..."
    },
    "accuracy": {
      "score": 0.95,
      "justification": "Factually correct throughout..."
    },
    "relevance": {
      "score": 0.88,
      "justification": "Directly addresses the safety analysis prompt..."
    },
    "overall_score": 0.916,
    "needs_review": false
  },
  "processing_time": 45.23
}
```

---

## Complete Flow Example

### End-to-End Analysis

**1. User Creates Template (Frontend → Backend)**

```http
POST http://localhost:8000/api/templates
Content-Type: application/json

{
  "name": "PPR Complaint Analysis",
  "file_type": "PPR-Rx",
  "prompt": "Count and categorize all complaints by country of origin"
}
```

**2. User Uploads PDF & Starts Processing (Frontend → Backend)**

```http
POST http://localhost:8000/api/process
Content-Type: multipart/form-data

template_id=abc123
files=complaints.pdf (binary)
```

**3. Backend Extracts Text from PDF**

Internal process using pdfplumber:
```python
text = extract_text_from_pdf("complaints.pdf")
# Result: "Complaint #1: Customer from Israel...\nComplaint #2: Customer from USA..."
```

**4. Backend Sends Analysis Request (Backend → AI Component)**

```http
POST http://localhost:8001/analyze
Content-Type: application/json

{
  "request_id": "req-001",
  "element_name": "PPR Complaint Analysis",
  "file_type": "PPR-Rx",
  "prompt": "Count and categorize all complaints by country of origin",
  "files": [{
    "filename": "complaints.pdf",
    "content": "Complaint #1: Customer from Israel...",
    "metadata": {"extraction_method": "pdfplumber", "page_count": 5}
  }],
  "request_type": "analysis"
}
```

**5. AI Component Processes with Claude (AI Component → Anthropic)**

The AI Component uses tool calling to:
- View the file contents
- Search for country patterns
- Count and categorize results

Returns:
```json
{
  "request_id": "req-001",
  "answer": "Analysis of complaints by country:\n\nIsrael: 12 complaints\nUSA: 8 complaints\nUK: 5 complaints\nGermany: 3 complaints\n\nTotal: 28 complaints"
}
```

**6. Backend Sends Evaluation Request (Backend → AI Component)**

```http
POST http://localhost:8001/evaluate
Content-Type: application/json

{
  "request_id": "req-001",
  "question": "Count and categorize all complaints by country of origin",
  "answer": "Analysis of complaints by country:\n\nIsrael: 12 complaints...",
  "source_documents": [{
    "filename": "complaints.pdf",
    "content": "Complaint #1: Customer from Israel..."
  }],
  "request_type": "evaluation"
}
```

**7. AI Component Returns Evaluation (AI Component → Backend)**

```json
{
  "request_id": "req-001",
  "answer": "Analysis of complaints by country...",
  "metrics": {
    "groundedness": {
      "score": 0.98,
      "justification": "Every count is verifiable in the source..."
    },
    "accuracy": {
      "score": 1.0,
      "justification": "All numbers match exactly..."
    },
    "relevance": {
      "score": 1.0,
      "justification": "Perfectly addresses the counting task..."
    },
    "overall_score": 0.993,
    "needs_review": false
  }
}
```

**8. Backend Returns Complete Results (Backend → Frontend)**

```json
{
  "request_id": "req-001",
  "template_name": "PPR Complaint Analysis",
  "answer": "Analysis of complaints by country:\n\nIsrael: 12 complaints\nUSA: 8 complaints\nUK: 5 complaints\nGermany: 3 complaints\n\nTotal: 28 complaints",
  "metrics": {
    "groundedness": {
      "score": 0.98,
      "justification": "Every count is verifiable..."
    },
    "accuracy": {
      "score": 1.0,
      "justification": "All numbers match exactly..."
    },
    "relevance": {
      "score": 1.0,
      "justification": "Perfectly addresses the counting task..."
    },
    "overall_score": 0.993,
    "needs_review": false
  },
  "processing_time": 32.5
}
```

**9. Frontend Displays Results to User**

The UI shows:
- The AI answer with complaint counts
- Three metrics with scores and justifications
- Overall score: 99.3% (Excellent)
- No review needed

---

## Error Responses

### AI Component Errors

```json
{
  "detail": "AI analysis failed: Rate limit exceeded"
}
```

### Backend Errors

```json
{
  "detail": "Failed to extract text from document.pdf: File is encrypted"
}
```

### Common HTTP Status Codes

- `200 OK` - Success
- `201 Created` - Resource created
- `204 No Content` - Successful deletion
- `400 Bad Request` - Invalid input
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## Health Check Endpoints

### AI Component Health

```http
GET http://localhost:8001/health

Response:
{
  "status": "healthy",
  "api_key_configured": true
}
```

### Backend Health

```http
GET http://localhost:8000/api/process/health

Response:
{
  "backend": "healthy",
  "ai_component": "healthy",
  "pdf_extractor": "ready"
}
```

---

## Testing with cURL

### Create Template
```bash
curl -X POST http://localhost:8000/api/templates \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","file_type":"PPR-Rx","prompt":"Summarize"}'
```

### List Templates
```bash
curl http://localhost:8000/api/templates
```

### Process File
```bash
curl -X POST http://localhost:8000/api/process \
  -F "template_id=abc123" \
  -F "files=@document.pdf"
```

---

This API reference provides all the information needed to understand and integrate with the PPR Analysis System.
