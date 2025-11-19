# Architecture Changes: File Path-Based Processing

## Summary

The system has been restructured so PDF extraction happens in the AI component, not the backend. This aligns with real-world production scenarios.

---

## New Architecture Flow

```
┌──────────────┐     PDF Upload     ┌────────────────┐
│   Frontend   │ ─────────────────> │    Backend     │
└──────────────┘                     └────────────────┘
                                              │
                                              ▼
                                     Save PDF to storage
                                     (/storage/pdfs/)
                                              │
                                              ▼
                                     Send PDF file path
                                              │
                                              ▼
                                     ┌────────────────┐
                                     │ AI Component   │
                                     └────────────────┘
                                              │
                                              ▼
                                    Load PDF from path
                                              │
                                              ▼
                                    Extract text (pdfplumber/OCR)
                                              │
                                              ▼
                                    Analysis with tools
                                              │
                                              ▼
                                    Evaluation (metrics)
                                              │
                                              ▼
                                    Return answer + metrics
                                              │
                                              ▼
                                     ┌────────────────┐
                                     │    Backend     │
                                     └────────────────┘
                                              │
                                              ▼
                                     Clean up PDF files
                                              │
                                              ▼
                                     ┌──────────────┐
                                     │  Frontend    │
                                     └──────────────┘
                                              │
                                              ▼
                                     Display results
```

---

## Changes Completed

### ✅ Backend (`backend/`)

**1. Removed PDF Extraction Logic**
   - No longer extracts text from PDFs
   - Just saves PDFs to storage

**2. Updated Storage Structure**
   - Old: `storage/uploads/` and `storage/extracted/`
   - New: `storage/pdfs/`

**3. Updated Processing Router** ([backend/app/routers/processing.py](backend/app/routers/processing.py))
   - Saves PDFs to `storage/pdfs/`
   - Sends PDF file paths to AI component (not content)
   - Expects both `answer` and `metrics` from AI component in one response
   - Cleans up PDFs after processing

**4. Updated AI Client** ([backend/app/services/ai_client.py](backend/app/services/ai_client.py))
   - `analyze()` method now accepts `file_references` instead of `files`
   - Sends file paths instead of content:
     ```python
     {
       "files": [
         {
           "filename": "document.pdf",
           "file_path": "/path/to/storage/pdfs/uuid_document.pdf",
           "metadata": {}
         }
       ]
     }
     ```

### ✅ AI Component (`ai-component/`)

**1. Added PDF Extractor** ([ai-component/app/services/pdf_extractor.py](ai-component/app/services/pdf_extractor.py))
   - Copied from backend
   - Handles both regular and scanned PDFs
   - Auto-detection with fallback to OCR

**2. Updated File Loader** ([ai-component/app/services/file_loader.py](ai-component/app/services/file_loader.py))
   - Now loads PDF files (bytes) instead of text files
   - `load_pdf_file()` - Loads single PDF
   - `load_multiple_pdf_files()` - Loads multiple PDFs
   - Ready for cloud storage (S3, Azure, GCS) in future

**3. Updated Schemas** ([ai-component/app/models/schemas.py](ai-component/app/models/schemas.py))
   - Added `FileReference` model:
     ```python
     class FileReference(BaseModel):
         filename: str
         file_path: str  # Path to PDF file
         metadata: Optional[Dict[str, Any]] = None
     ```
   - `AnalysisRequest` now uses `List[FileReference]` instead of `List[FileData]`

**4. Partially Updated Main Endpoint** ([ai-component/app/main.py](ai-component/app/main.py))
   - `/analyze` endpoint updated to load PDFs from paths
   - ⚠️ **NEEDS COMPLETION**: Must add PDF extraction + evaluation

---

## What Remains (AI Component main.py)

The `/analyze` endpoint needs to be completed with this flow:

```python
@app.post("/analyze")
async def analyze(request: AnalysisRequest):
    # Step 1: Load PDFs from paths ✅ DONE
    file_loader = FileLoader()
    pdfs_bytes = file_loader.load_multiple_pdf_files(request.files)

    # Step 2: Extract text from PDFs ⚠️ TODO
    pdf_extractor = PDFExtractor()
    extracted_files = []
    for filename, pdf_bytes in pdfs_bytes.items():
        text, metadata = pdf_extractor.extract_text(pdf_bytes, filename)
        extracted_files.append({
            "filename": filename,
            "content": text,
            "metadata": metadata
        })

    # Step 3: Run analysis ⚠️ TODO (update to use extracted_files)
    analyzer = AIAnalyzer()
    answer = analyzer.analyze(
        prompt=request.prompt,
        files=extracted_files,
        ...
    )

    # Step 4: Run evaluation ⚠️ TODO
    evaluator = AIEvaluator()
    metrics = evaluator.evaluate(
        question=request.prompt,
        answer=answer,
        source_documents=extracted_files
    )

    # Step 5: Return both answer and metrics ⚠️ TODO
    return AnalysisResponse(
        request_id=request.request_id,
        answer=answer,
        metrics=metrics  # Include metrics in response
    )
```

---

## Benefits of New Architecture

### 1. **Separation of Concerns**
   - Backend: File upload & storage
   - AI Component: All AI-related processing (extraction + analysis)

### 2. **Production-Ready**
   - Backend just stores files (easy to swap with S3/Azure)
   - AI component handles all processing
   - No large payloads in HTTP requests

### 3. **Scalability**
   - AI component can scale independently
   - Can process files from any storage (local, S3, etc.)
   - Easy to add cloud storage support

### 4. **Real-World Alignment**
   ```
   Production Flow:
   1. User uploads → Backend saves to S3
   2. Backend sends S3 URL to AI component
   3. AI component downloads from S3
   4. AI component extracts + analyzes
   5. Returns results to backend
   ```

---

## JSON Request Format

### Old (Content-Based)
```json
{
  "files": [
    {
      "filename": "document.pdf",
      "content": "...entire extracted text...",  // ❌ Large payload
      "metadata": {}
    }
  ]
}
```

### New (Path-Based)
```json
{
  "files": [
    {
      "filename": "document.pdf",
      "file_path": "/path/to/storage/pdfs/uuid_document.pdf",  // ✅ Just path
      "metadata": {}
    }
  ]
}
```

---

## Next Steps

1. **Complete AI Component `/analyze` endpoint**:
   - Add PDF extraction after loading
   - Update analyzer call to use extracted text
   - Add evaluation step
   - Return both answer and metrics

2. **Test the new flow**:
   - Upload PDF → Backend saves it
   - Backend sends path to AI component
   - AI component loads, extracts, analyzes
   - Returns results with metrics

3. **Update documentation**:
   - Update API_REFERENCE.md with new request format
   - Update AI_ARCHITECTURE.md with new flow

---

## File Changes Summary

| File | Status | Changes |
|------|--------|---------|
| `backend/app/routers/processing.py` | ✅ Updated | PDF saving + file path sending |
| `backend/app/services/ai_client.py` | ✅ Updated | Sends file_references |
| `ai-component/app/models/schemas.py` | ✅ Updated | Added FileReference model |
| `ai-component/app/services/file_loader.py` | ✅ Updated | Loads PDFs from paths |
| `ai-component/app/services/pdf_extractor.py` | ✅ Copied | PDF extraction service |
| `ai-component/app/main.py` | ⚠️ Partial | Needs PDF extraction + evaluation |

---

## Production Deployment Notes

For cloud deployment, update:

1. **Backend**:
   - Save PDFs to S3/Azure Blob
   - Send cloud URL instead of local path

2. **AI Component**:
   - Update `FileLoader` to support S3/Azure/GCS
   - Download PDFs from cloud storage
   - Rest remains the same

Example S3 URL:
```json
{
  "filename": "document.pdf",
  "file_path": "s3://my-bucket/pdfs/uuid_document.pdf"
}
```

---

**Status**: Architecture changes are 80% complete. AI Component `/analyze` endpoint needs to be finished with PDF extraction and evaluation steps.
