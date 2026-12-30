import json
from pathlib import Path

import pytest

from app.core.checks import run_checks
from app.core.papers import Papers
from app.ingest import load

KEYS = sorted(Path("data/shipments").glob("*.json"))


@pytest.mark.parametrize("path", KEYS, ids=lambda path: path.stem)
def test_the_checks_find_exactly_the_planted_mistakes(path: Path) -> None:
    """If a form is read perfectly, the checks catch every mistake with no false alarms."""
    key = json.loads(path.read_text())
    findings = run_checks(Papers.model_validate(key["papers"]))
    assert {finding.check for finding in findings if not finding.ok} == set(key["planted"])


def test_a_pdf_gives_words_and_a_scan_gives_pictures() -> None:
    normal, scan = load(Path("data/shipments/01.pdf")), load(Path("data/shipments/04.pdf"))
    assert "LH-2207" in normal.text
    assert normal.images == []
    assert scan.text == ""
    assert len(scan.images) == 2


def test_a_scanned_page_behind_a_normal_one_isnt_skipped() -> None:
    half = load(Path("data/shipments/09.pdf"))
    assert "Country of origin" in half.text  # the invoice
    assert len(half.images) == 1  # the bill of lading
