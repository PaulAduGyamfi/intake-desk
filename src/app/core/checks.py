"""Six checks from the FDA's list of common entry mistakes. Plain rules, no AI model.

https://www.fda.gov/industry/entry-submission/common-entry-submission-errors
"""

import re

from pydantic import BaseModel

from app.core.papers import Papers

US_ADDRESS = re.compile(r"\b[A-Z]{2} \d{5}\b|\bUSA\b|\bUnited States\b")
SIZE = re.compile(r"\d\s*(g|kg|oz|lb|lbs|ml|l|fl oz)\b", re.IGNORECASE)
VAGUE = {"food", "foodstuff", "foodstuffs", "goods", "general cargo", "merchandise", "samples"}


class Finding(BaseModel):
    check: str
    ok: bool
    detail: str  # what the broker sees
    ask: str | None = None  # the line for the email, when only the customer can answer


def maker(papers: Papers) -> Finding:
    """The FDA wants the place the goods were made, not the company that sold them."""
    for goods in papers.goods:
        if not (goods.maker.name and goods.maker.address):
            return Finding(
                check="maker",
                ok=False,
                detail=f"The papers don't say who made “{goods.description}”, or where.",
                ask="The name and street address of the factory that made each product.",
            )
    names = sorted({goods.maker.name or "" for goods in papers.goods})
    return Finding(check="maker", ok=True, detail="Made by " + " and ".join(names))


def registration(papers: Papers) -> Finding:
    """Only the digits count, so "FFR 000-1234-5678" is fine."""
    for goods in papers.goods:
        if not goods.registration:
            return Finding(
                check="registration",
                ok=False,
                detail="The papers don't give the factory's FDA registration number.",
                ask="The factory's FDA registration number, or the reason it doesn't need one.",
            )
        digits = re.sub(r"\D", "", goods.registration)
        if len(digits) != 11:
            return Finding(
                check="registration",
                ok=False,
                detail=f"The factory's FDA number has {len(digits)} digits. It should have 11.",
                ask=f"The factory's full FDA registration number. {digits} has "
                f"{len(digits)} digits, and it should have 11.",
            )
    return Finding(check="registration", ok=True, detail="Every product has an FDA number")


def shipper(papers: Papers) -> Finding:
    if not papers.shipper.name:
        return Finding(
            check="shipper",
            ok=False,
            detail="The bill of lading doesn't name a shipper.",
            ask="The name and address of the company that shipped the goods.",
        )
    return Finding(check="shipper", ok=True, detail="Shipped by " + papers.shipper.name)


def description(papers: Papers) -> Finding:
    for goods in papers.goods:
        if goods.description.strip().lower() in VAGUE:
            return Finding(
                check="description",
                ok=False,
                detail=f"“{goods.description}” doesn't say what the product is.",
                ask=f"What “{goods.description}” is, in plain words.",
            )
    return Finding(check="description", ok=True, detail="Every product is named")


def quantity(papers: Papers) -> Finding:
    """The smallest package, listed last, must have a size like 150 g."""
    for goods in papers.goods:
        if not (goods.packing and SIZE.search(goods.packing[-1])):
            printed = ", ".join(goods.packing) or "nothing"
            return Finding(
                check="quantity",
                ok=False,
                detail=f"“{goods.description}” only says “{printed}”.",
                ask="How many packs are in each carton, and the size of each pack.",
            )
    return Finding(check="quantity", ok=True, detail="Every product gives its pack size")


def deliver_to(papers: Papers) -> Finding:
    address = papers.deliver_to.address
    if not (address and US_ADDRESS.search(address)):
        return Finding(
            check="deliver_to",
            ok=False,
            detail="There's no U.S. delivery address. The buyer's office may not be the place.",
            ask="The U.S. address where the goods will be delivered.",
        )
    return Finding(check="deliver_to", ok=True, detail="Delivering to " + address)


def run_checks(papers: Papers) -> list[Finding]:
    return [
        maker(papers),
        registration(papers),
        shipper(papers),
        description(papers),
        quantity(papers),
        deliver_to(papers),
    ]
