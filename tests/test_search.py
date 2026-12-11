import os
import subprocess
import sys

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
import pytest

from gita_search.documents import DocumentError, open_edition, open_pdf
from gita_search.search import PassageIndex
from gita_search.web import create_app


@pytest.fixture(scope="module")
def index():
    return PassageIndex(open_edition())


def test_bundled_chapters(index):
    assert [section.number for section in index.document.sections] == list(range(1, 19))
    assert all(section.text for section in index.document.sections)
    assert "PROJECT GUTENBERG" not in index.document.sections[-1].text
    assert "HERE ENDS" not in index.document.sections[-1].text


def test_rank_and_filter(index):
    results = index.search("duty and action", limit=2)
    assert len(results) == 2
    assert results[0].score >= results[1].score > 0
    assert index.search("Krishna")
    assert index.search("Kṛishna") == index.search("Krishna")
    filtered = index.search("mind and meditation", section=6)
    assert filtered and all(result.passage.label == "Chapter VI" for result in filtered)
    assert index.search("zzqxzq") == []
    assert index.search("what is it") == []
    with pytest.raises(ValueError):
        index.search("duty", section=19)


def test_web_results_and_validation(index):
    client = create_app(index).test_client()
    assert b"Bhagavad Gita" in client.get("/").data
    response = client.get("/?q=mind&section=6&limit=1")
    assert response.status_code == 200 and b"1 passage found" in response.data
    assert b"<h3>Chapter VI</h3>" in response.data
    assert b"0 passages found" in client.get("/?q=zzqxzq").data
    assert client.get("/?q=duty&limit=100").status_code == 400
    assert client.get("/?q=duty&section=x").status_code == 400
    assert b"&lt;script&gt;" in client.get("/?q=%3Cscript%3E").data


def test_pdf_search_keeps_physical_page_number(tmp_path):
    writer = PdfWriter()
    writer.add_blank_page(300, 400)
    page = writer.add_blank_page(300, 400)
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({
            NameObject("/F1"): DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }),
        }),
    })
    content = DecodedStreamObject()
    content.set_data(b"BT /F1 12 Tf 20 300 Td (The river flows through the valley.) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(content)
    path = tmp_path / "sample.pdf"
    writer.write(path)
    matches = PassageIndex(open_pdf(path)).search("river valley")
    assert len(matches) == 1
    assert matches[0].passage.label == "Page 2"
    assert "river" in matches[0].passage.text


def test_blank_pdf_is_rejected(tmp_path):
    writer = PdfWriter()
    writer.add_blank_page(300, 400)
    path = tmp_path / "blank.pdf"
    writer.write(path)
    with pytest.raises(DocumentError, match="selectable text"):
        open_pdf(path)


def test_cli_interactive():
    result = subprocess.run(
        [sys.executable, "-m", "gita_search", "--section", "6", "--limit", "1"],
        input="mind\nquit\n", capture_output=True, text=True, encoding="utf-8", check=True,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    assert "Chapter VI" in result.stdout
