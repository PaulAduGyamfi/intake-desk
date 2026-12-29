"""Don't trust a name, an address or an FDA number unless it's printed on the papers."""

import re

from app.core.papers import Papers


def squash(text: str) -> str:
    """Letters and digits only, so line breaks and punctuation don't matter."""
    return re.sub(r"[^a-z0-9]", "", text.lower())


def keep_only_printed(papers: Papers, text: str) -> Papers:
    """Blank out every name, address and FDA number that the model made up."""
    printed = squash(text)

    def check(value: str | None) -> str | None:
        return value if value and squash(value) in printed else None

    checked = papers.model_copy(deep=True)
    for party in [checked.seller, checked.buyer, checked.shipper, checked.deliver_to]:
        party.name = check(party.name)
        party.address = check(party.address)
    for goods in checked.goods:
        goods.maker.name = check(goods.maker.name)
        goods.maker.address = check(goods.maker.address)
        goods.registration = check(goods.registration)
    return checked
