import pytest

from app.core.checks import run_checks
from app.core.papers import Goods, Papers, Party

SELLER = Party(name="Lotus Harbor Trading Co., Ltd.", address="22 Pier Road, Ho Chi Minh City")
FACTORY = Party(name="Song Xanh Cashew Factory", address="Lot 8, Road 3, Long An, Vietnam")


def goods(**changes: object) -> Goods:
    base: dict[str, object] = {
        "description": "Roasted cashews, salted",
        "maker": FACTORY,
        "registration": "00012345678",
        "packing": ["40 cartons", "24 packs", "150 g"],
    }
    return Goods.model_validate(base | changes)


def papers(**changes: object) -> Papers:
    """A shipment with nothing wrong, plus whatever you change."""
    base: dict[str, object] = {
        "invoice_number": "LH-2207",
        "seller": SELLER,
        "buyer": Party(name="Corner Pantry Foods LLC", address="410 Sample Avenue, Brooklyn"),
        "shipper": SELLER,
        "deliver_to": Party(name="Dock 4", address="77 Depot Road, Newark, NJ 07105"),
        "goods": [goods()],
    }
    return Papers.model_validate(base | changes)


def problems(shipment: Papers) -> list[str]:
    return [finding.check for finding in run_checks(shipment) if not finding.ok]


def test_a_clean_shipment_passes_all_six() -> None:
    assert len(run_checks(papers())) == 6
    assert problems(papers()) == []


@pytest.mark.parametrize(
    ("check", "shipment"),
    [
        ("maker", papers(goods=[goods(maker=Party())])),
        ("maker", papers(goods=[goods(), goods(maker=Party(name="No address Ltd."))])),
        ("registration", papers(goods=[goods(registration=None)])),
        ("registration", papers(goods=[goods(), goods(registration="0001234567")])),
        ("shipper", papers(shipper=Party())),
        ("description", papers(goods=[goods(description="Foodstuff")])),
        ("quantity", papers(goods=[goods(packing=["40 cartons"])])),
        ("quantity", papers(goods=[goods(), goods(packing=[])])),
        ("quantity", papers(goods=[goods(packing=["40 cartons", "24 packs"])])),
        ("deliver_to", papers(deliver_to=Party())),
        ("deliver_to", papers(deliver_to=Party(name="Dock 9", address="1 High St, London, UK"))),
    ],
)
def test_each_mistake_is_caught_and_nothing_else(check: str, shipment: Papers) -> None:
    assert problems(shipment) == [check]


@pytest.mark.parametrize(
    "shipment",
    [
        papers(goods=[goods(maker=SELLER)]),  # a factory can sell its own goods
        papers(goods=[goods(registration="FFR 000-1234-5678")]),  # only the digits count
        papers(goods=[goods(packing=["1200 kg"])]),  # loose goods have one size
        papers(deliver_to=Party(name="Dock 4", address="77 Depot Road, Newark, USA")),
    ],
)
def test_good_papers_are_left_alone(shipment: Papers) -> None:
    assert problems(shipment) == []


def test_a_short_number_says_how_many_digits_it_has() -> None:
    finding = run_checks(papers(goods=[goods(registration="0001234567")]))[1]
    assert "has 10 digits" in finding.detail
    assert "0001234567" in (finding.ask or "")
