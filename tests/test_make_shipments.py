"""The made-up shipments: what gets planted, and what the papers then say."""

import json
from collections import Counter
from pathlib import Path
from typing import Any

import make_shipments
import pdfplumber
import pytest
from PIL import Image


@pytest.fixture(scope="module")
def folder(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Make all 25 shipments once, in a temporary folder."""
    out = tmp_path_factory.mktemp("shipments")
    real_out = make_shipments.OUT
    make_shipments.OUT = out
    try:
        make_shipments.main()
    finally:
        make_shipments.OUT = real_out
    return out


@pytest.fixture(scope="module")
def keys(folder: Path) -> list[dict[str, Any]]:
    return [json.loads((folder / f"{i:02}.json").read_text()) for i in range(25)]


def test_every_shipment_is_a_two_page_pdf(folder: Path) -> None:
    for i in range(25):
        with pdfplumber.open(folder / f"{i:02}.pdf") as pdf:
            assert len(pdf.pages) == 2


def test_pictures_gives_one_grey_image_per_page(folder: Path) -> None:
    pages = make_shipments.pictures(folder / "09.pdf")  # the half-scanned one
    assert [page.mode for page in pages] == ["L", "L"]


def test_shipments_to_show_get_the_listed_mistakes(keys: list[dict[str, Any]]) -> None:
    assert [key["planted"] for key in keys[:5]] == make_shipments.SHOW


def test_measuring_set_has_30_mistakes_each_check_five_times(
    keys: list[dict[str, Any]],
) -> None:
    planted = [key["planted"] for key in keys[5:]]
    assert [len(p) for p in planted] == [0, 1, 2, 3] * 5
    assert all(len(set(p)) == len(p) for p in planted)
    counts = Counter(check for p in planted for check in p)
    assert counts == {check: 5 for check in make_shipments.CHECKS}


def test_planted_mistakes_show_in_the_papers(keys: list[dict[str, Any]]) -> None:
    for key in keys:
        planted, papers = key["planted"], key["papers"]
        goods = papers["goods"]
        assert (goods[0]["maker"]["name"] is None) == ("maker" in planted)
        assert (papers["shipper"]["name"] is None) == ("shipper" in planted)
        assert (papers["deliver_to"]["name"] is None) == ("deliver_to" in planted)
        assert (goods[0]["description"] == "Foodstuff") == ("description" in planted)
        assert (len(goods[0]["packing"]) == 1) == ("quantity" in planted)
        number = goods[0]["registration"]
        assert (number is None or len(number) != 11) == ("registration" in planted)


def test_shipment_01_is_fixed_for_the_call(keys: list[dict[str, Any]]) -> None:
    papers = keys[1]["papers"]
    assert papers["invoice_number"] == "LH-2207"
    assert papers["buyer"]["name"] == "Corner Pantry Foods LLC"
    assert [item["packing"][0] for item in papers["goods"]] == ["40 cartons", "25 cartons"]


def test_party_with_nothing_printed() -> None:
    assert make_shipments.party(None) == make_shipments.Party(name=None, address=None)


def test_scan_and_photograph_keep_the_page_size() -> None:
    page = Image.new("L", (300, 400), 255)
    assert make_shipments.scan(page).size == (300, 400)
    assert make_shipments.photograph(page).size == (300, 400)
