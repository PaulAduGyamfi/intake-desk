"""Get the words out of a PDF. A scanned page has no words to copy, so take a picture of it."""

import base64
import io
from pathlib import Path

import pdfplumber
from pydantic import BaseModel


class Document(BaseModel):
    text: str = ""
    images: list[str] = []  # base64 PNGs, one for each scanned page


def load(source: Path | io.BytesIO) -> Document:
    """Look at each page on its own. One file can hold a normal invoice and a scanned receipt."""
    doc = Document()
    with pdfplumber.open(source) as pdf:
        for page in pdf.pages:
            lines = page.extract_text(layout=True).splitlines()
            text = "\n".join(line.rstrip() for line in lines if line.strip())
            if len(text) > 40:
                doc.text += text + "\n\n"
            else:
                buffer = io.BytesIO()
                page.to_image(resolution=150).original.save(buffer, format="PNG")
                doc.images.append(base64.b64encode(buffer.getvalue()).decode())
    return doc
