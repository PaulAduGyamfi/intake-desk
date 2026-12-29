"""Getting the words, or a picture, out of each page of a PDF."""

import base64
import io
from pathlib import Path

from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from app.ingest import load


def make_pdf(path: Path) -> None:
    """Page 1 has typed words. Page 2 has none, like a scan."""
    pdf = canvas.Canvas(str(path), pagesize=letter)
    pdf.drawString(72, 700, "COMMERCIAL INVOICE  No. LH-2207")
    pdf.drawString(72, 680, "Seller: Banyan Gate Exports Pvt. Ltd.")
    pdf.showPage()
    pdf.showPage()
    pdf.save()


def test_typed_page_gives_text_and_blank_page_gives_a_picture(tmp_path: Path) -> None:
    path = tmp_path / "papers.pdf"
    make_pdf(path)
    doc = load(path)
    assert "LH-2207" in doc.text
    assert "Banyan Gate Exports" in doc.text
    assert len(doc.images) == 1
    picture = Image.open(io.BytesIO(base64.b64decode(doc.images[0])))
    assert picture.format == "PNG"


def test_load_reads_bytes_as_well_as_a_path(tmp_path: Path) -> None:
    path = tmp_path / "papers.pdf"
    make_pdf(path)
    assert load(io.BytesIO(path.read_bytes())) == load(path)
