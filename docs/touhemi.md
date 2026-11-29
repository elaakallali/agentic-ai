# Touhemi — AFI procurement assistant

First milestone: a working Angular document library with a FastAPI backend, source-referenced text extraction, local SQLite storage and keyword search. The supplied AFI functional brief and procurement plan are imported as original documents. Touhemi is a section of the shared Dalila site and uses the same FastAPI process.

## Run locally (IntelliJ terminals)

From this project folder, backend:

```powershell
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Frontend, in another terminal:

```powershell
cd frontend
npm run dev
```

Open http://127.0.0.1:5173/#/touhemi. Backend API docs: http://127.0.0.1:8000/docs.

## First setup

```powershell
python -m venv backend/.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt

cd frontend
npm install
```

## Implemented

- PDF text, DOCX paragraphs/tables, and XLSX cell values with source locations.
- Arabic text preserved; French/Arabic interface and RTL layout.
- Original download, source links, duplicate-file detection and persistent storage.
- Search by keyword with references. This is not semantic search or an AI answer.
- Local Ollama model status; no model inference yet.
- Empty PDF pages and embedded Word images are flagged for OCR; OCR is not implemented.

Source locations are PDF page numbers, DOCX paragraph/table-row references (not invented page numbers), and XLSX sheet-row/cell coordinates. Spreadsheets remain raw evidence until column meanings, dates and status definitions are verified. Formulas are displayed, not evaluated. Legacy .doc/.xls are not supported yet; convert copies to DOCX/XLSX first.

## Next milestones

1. Verify extracted AFI content and map spreadsheet headers with users.
2. Add BGE-M3 embeddings and a persistent passage index.
3. Add Qwen answers restricted to retrieved evidence, with source citations and insufficient-evidence handling.
4. Add Arabic/Latin OCR and review extracted fields.
5. Add contract entities, verified deadline/penalty rules and audit events.
6. Dashboards, role permissions, draft validation and authorized read-only TUNEPS investigation.

No automatic bidder selection, award, signature or payment approval. This local prototype currently has no authentication; keep it bound to loopback until role access is implemented. No legal or financial calculations are implemented yet.

## Checks

```powershell
.\backend\.venv\Scripts\python.exe -m pytest backend/tests/test_touhemi_documents.py -q
cd frontend
npm run build
npm run typecheck
```

All Touhemi API routes live under `/api/v1/touhemi`. Local documents and SQLite data live under `data/touhemi`; the original document IDs and source references were preserved during consolidation. AI answers and OCR are not connected yet.
