import io
import sys
from datetime import datetime
from pathlib import Path

import pytest
from docx import Document
from openpyxl import Workbook
from pypdf import PdfWriter
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.touhemi_documents import DocumentStore, extract
from app.api.routes import touhemi as main
from app.main import app


def word(text):
    document = Document()
    document.add_paragraph(text)
    output = io.BytesIO(); document.save(output)
    return output.getvalue()


def test_word_preserves_arabic_and_source_location():
    units, warnings, status = extract(word('الصفقات العمومية — AFI'), '.docx')
    assert units == [{'location': 'paragraph 1', 'text': 'الصفقات العمومية — AFI'}]
    assert status == 'ready'


def test_spreadsheet_preserves_cells_formulas_dates_and_arabic():
    workbook = Workbook(); sheet = workbook.active; sheet.title = 'الصفقات'
    sheet.append(['المبلغ', 1234.56, datetime(2026, 9, 1), '=B1*2'])
    output = io.BytesIO(); workbook.save(output)
    units, warnings, status = extract(output.getvalue(), '.xlsx')
    assert units[0]['location'] == 'الصفقات · row 1'
    text = units[0]['text']
    assert 'A1: المبلغ' in text and 'B1: 1234.56' in text
    assert 'C1: 2026-09-01' in text and 'D1: =B1*2' in text
    assert warnings and status == 'ready'


def test_image_only_pdf_requires_ocr_without_inventing_text():
    writer = PdfWriter(); writer.add_blank_page(width=100, height=100)
    output = io.BytesIO(); writer.write(output)
    units, warnings, status = extract(output.getvalue(), '.pdf')
    assert not units and status == 'needs_ocr'
    assert 'Page 1' in warnings[0]


def test_duplicate_persists_once_and_original_is_unchanged(tmp_path):
    store = DocumentStore(tmp_path)
    content = word('Source AFI')
    first, duplicate = store.ingest('original.docx', content)
    second, duplicate_again = store.ingest('renamed.docx', content)
    assert not duplicate and duplicate_again and first['id'] == second['id']
    assert len(DocumentStore(tmp_path).list()) == 1
    assert (tmp_path/'originals'/(first['id']+'.docx')).read_bytes() == content


def test_keyword_search_returns_exact_source_and_handles_french_accents(tmp_path):
    store = DocumentStore(tmp_path)
    imported, _ = store.ingest('plan.docx', word('Suivi des échéances AFI'))
    hit = store.search('echeances')[0]
    assert hit['document_id'] == imported['id']
    assert hit['location'] == 'paragraph 1'
    assert store.search('unknown') == []


@pytest.mark.parametrize('name,content', [('file.exe', b'hello'), ('file.docx', b'')])
def test_invalid_inputs_rejected(tmp_path, name, content):
    store = DocumentStore(tmp_path)
    with pytest.raises(ValueError): store.ingest(name, content)
    assert not store.list()


def test_upload_download_and_reject_invalid_file_without_adding_record(monkeypatch, tmp_path):
    monkeypatch.setattr(main, 'store', DocumentStore(tmp_path))
    client = TestClient(app)
    content = word('Reference AFI')
    response = client.post('/api/v1/touhemi/documents', files={'file': ('source.docx', content)})
    assert response.status_code == 200
    document_id = response.json()['document']['id']
    assert client.get('/api/v1/touhemi/documents/'+document_id+'/original').content == content
    assert client.get('/api/v1/touhemi/documents/'+document_id).json()['units'][0]['text'] == 'Reference AFI'
    assert client.post('/api/v1/touhemi/documents', files={'file': ('broken.xlsx', b'not a workbook')}).status_code == 400
    assert len(client.get('/api/v1/touhemi/documents').json()) == 1
    assert client.get('/api/v1/touhemi/documents/notfound').status_code == 404


def test_filename_cannot_escape_originals_directory(tmp_path):
    document, _ = DocumentStore(tmp_path).ingest('../../outside.docx', word('source'))
    assert document['filename'] == 'outside.docx'
    assert len(list((tmp_path/'originals').iterdir())) == 1


def test_touhemi_and_dalila_routes_share_one_application():
    client = TestClient(app)
    assert client.get('/api/v1/health').status_code == 200
    assert client.get('/api/v1/touhemi/health').json()['milestone'] == 'document-import'
    assert client.get('/api/v1/touhemi/documents').status_code == 200
    assert client.post('/api/v1/voice/transcribe').status_code == 422
