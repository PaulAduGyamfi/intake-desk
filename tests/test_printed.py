"""Blanking out names, addresses and FDA numbers that aren't printed on the papers."""

from app.core.papers import Goods, Papers, Party
from app.core.printed import keep_only_printed, squash

TEXT = """ACME LTD.
1 Road,
Mumbai
Maker: Tea Co
FDA 000-1234-5678"""


def make_papers() -> Papers:
    return Papers(
        invoice_number="X-1",
        seller=Party(name="Acme Ltd", address="1 Road, Mumbai"),
        buyer=Party(name="Made Up Buyer"),
        shipper=Party(),
        deliver_to=Party(address="99 Nowhere Lane"),
        goods=[
            Goods(
                description="Tea",
                maker=Party(name="Tea Co", address="5 Fake Street"),
                registration="00012345678",
                packing=["1 carton"],
            )
        ],
    )


def test_squash_keeps_only_letters_and_digits() -> None:
    assert squash("ACME Ltd.,\n1 Road") == "acmeltd1road"


def test_printed_values_are_kept_even_with_different_breaks_and_punctuation() -> None:
    checked = keep_only_printed(make_papers(), TEXT)
    assert checked.seller == Party(name="Acme Ltd", address="1 Road, Mumbai")
    assert checked.goods[0].maker.name == "Tea Co"
    assert checked.goods[0].registration == "00012345678"


def test_values_not_printed_are_blanked() -> None:
    checked = keep_only_printed(make_papers(), TEXT)
    assert checked.buyer.name is None
    assert checked.deliver_to.address is None
    assert checked.goods[0].maker.address is None


def test_the_papers_passed_in_are_not_changed() -> None:
    papers = make_papers()
    keep_only_printed(papers, TEXT)
    assert papers == make_papers()
