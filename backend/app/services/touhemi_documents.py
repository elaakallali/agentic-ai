"""Extract source-referenced text. No LLM calls or automatic field interpretation."""
from datetime import date, datetime
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import sqlite3
import unicodedata
import uuid

from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader

MAX_BYTES = 20 * 1024 * 1024
ALLOWED = {".pdf", ".docx", ".xlsx"}


def extract(content: bytes, extension: str):
    units, warnings = [], []
    if extension in {".docx", ".xlsx"}:
        with ZipFile(BytesIO(content)) as archive:
            if sum(item.file_size for item in archive.infolist()) > 100 * 1024 * 1024:
                raise ValueError("archive_too_large")
    if extension == ".pdf":
        reader = PdfReader(BytesIO(content))
        if reader.is_encrypted: raise ValueError("encrypted_pdf")
        if len(reader.pages) > 300: raise ValueError("too_many_pages")
        for number, page in enumerate(reader.pages, 1):
            text = (page.extract_text() or "").strip()
            if text: units.append({"location": f"page {number}", "text": text})
            else: warnings.append(f"Page {number}: OCR required or empty page")
    elif extension == ".docx":
        document = Document(BytesIO(content))
        for number, paragraph in enumerate(document.paragraphs, 1):
            if paragraph.text.strip(): units.append({"location": f"paragraph {number}", "text": paragraph.text.strip()})
        for table_number, table in enumerate(document.tables, 1):
            for row_number, row in enumerate(table.rows, 1):
                text = " | ".join(cell.text.strip() for cell in row.cells)
                if text.strip(" |"):
                    units.append({"location": f"table {table_number}, row {row_number}", "text": text})
        if document.inline_shapes: warnings.append("Embedded images were not read; OCR is not connected yet")
    elif extension == ".xlsx":
        workbook = load_workbook(BytesIO(content), read_only=True, data_only=False)
        try:
            visited = 0
            for sheet in workbook.worksheets:
                for row in sheet.iter_rows():
                    visited += 1
                    if visited > 10000: raise ValueError("too_many_rows")
                    cells = []
                    for cell in row:
                        value = cell.value
                        if value is None: continue
                        if isinstance(value, (datetime, date)): value = value.isoformat()
                        cells.append(f"{cell.coordinate}: {value}")
                    if cells:
                        units.append({"location": f"{sheet.title} · row {row[0].row}", "text": " | ".join(cells)})
            warnings.append("Spreadsheet values are preserved; formulas are shown, not recalculated. Business fields are not mapped yet.")
        finally:
            workbook.close()
    else: raise ValueError("unsupported_format")
    if len(units) > 10000 or sum(len(unit["text"]) for unit in units) > 2_000_000:
        raise ValueError("too_much_text")
    ocr_needed = any("OCR" in warning for warning in warnings)
    status = "partial" if units and ocr_needed else "ready" if units else "needs_ocr" if ocr_needed else "empty"
    return units, warnings, status


class DocumentStore:
    def __init__(self, root: Path):
        self.root = root
        (root / "originals").mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY, filename TEXT NOT NULL, digest TEXT UNIQUE NOT NULL,
                extension TEXT NOT NULL, size INTEGER NOT NULL, source_url TEXT,
                status TEXT NOT NULL, units TEXT NOT NULL, warnings TEXT NOT NULL,
                imported_at TEXT DEFAULT CURRENT_TIMESTAMP)""")

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.root / "afi.sqlite3")
        db.row_factory = sqlite3.Row
        try:
            with db: yield db
        finally:
            db.close()

    def serialize(self, row, include_text=False):
        document = dict(row)
        units = json.loads(document.pop("units"))
        document["warnings"] = json.loads(document["warnings"])
        document["unit_count"] = len(units)
        document.pop("digest")
        if include_text: document["units"] = units
        return document

    def list(self):
        with self.connection() as db:
            return [self.serialize(row) for row in db.execute("SELECT * FROM documents ORDER BY imported_at DESC, id")]

    def get(self, document_id):
        with self.connection() as db:
            row = db.execute("SELECT * FROM documents WHERE id=?", (document_id,)).fetchone()
        return self.serialize(row, True) if row else None

    def ingest(self, filename: str, content: bytes, source_url=None):
        filename = filename.replace("\\", "/").split("/")[-1][:240]
        extension = Path(filename).suffix.lower()
        if extension not in ALLOWED: raise ValueError("unsupported_format")
        if not content: raise ValueError("empty_file")
        if len(content) > MAX_BYTES: raise ValueError("file_too_large")
        digest = hashlib.sha256(content).hexdigest()
        with self.connection() as db:
            existing = db.execute("SELECT * FROM documents WHERE digest=?", (digest,)).fetchone()
            if existing: return self.serialize(existing, True), True
        units, warnings, status = extract(content, extension)
        document_id = uuid.uuid4().hex
        original = self.root / "originals" / (document_id + extension)
        original.write_bytes(content)
        try:
            with self.connection() as db:
                db.execute("INSERT INTO documents(id,filename,digest,extension,size,source_url,status,units,warnings) VALUES(?,?,?,?,?,?,?,?,?)",
                           (document_id, filename, digest, extension, len(content), source_url, status,
                            json.dumps(units, ensure_ascii=False), json.dumps(warnings, ensure_ascii=False)))
        except sqlite3.IntegrityError:
            original.unlink(missing_ok=True)
            with self.connection() as db:
                existing = db.execute("SELECT * FROM documents WHERE digest=?", (digest,)).fetchone()
            if existing: return self.serialize(existing, True), True
            raise
        return self.get(document_id), False

    def search(self, query):
        def normalize(text):
            return "".join(char for char in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(char))
        terms = normalize(query).split()
        results = []
        for summary in self.list():
            document = self.get(summary["id"])
            for index, unit in enumerate(document["units"]):
                normalized = normalize(unit["text"])
                if all(term in normalized for term in terms):
                    results.append({"document_id": document["id"], "filename": document["filename"], "unit_index": index, **unit})
                    if len(results) >= 30: return results
        return results
