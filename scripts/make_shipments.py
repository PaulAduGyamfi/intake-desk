"""Make 25 made-up shipments with an answer key.

00 to 04 are the ones to show on the call. 05 to 24 are for measuring.
Each shipment is a PDF (page 1 is the invoice, page 2 is the bill of lading) and a JSON
answer key that says what the papers contain and which mistakes were planted.
"""

import random
from datetime import date, timedelta
from pathlib import Path

import pdfplumber
from PIL import Image, ImageChops, ImageFilter
from pydantic import BaseModel
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

OUT = Path("data/shipments")
FOOTER = "SAMPLE. Every name, address and number here is made up."

CHECKS = ["maker", "registration", "shipper", "description", "quantity", "deliver_to"]
SHOW = [
    [],
    ["maker", "registration", "quantity"],
    ["registration"],
    ["description"],
    ["deliver_to"],
]
GROUP = [[], [0], [1, 2], [3, 4, 5]]  # which of the six mixed checks each shipment gets
SCANS = {4, 19}  # crooked and blurred
PHOTOS = {14, 24}  # taken with a phone
HALF = {9}  # a normal invoice with a scanned bill of lading behind it

# Country, seller, maker, and two products with how each one is packed.
SOURCES = [
    (
        "India",
        ("Banyan Gate Exports Pvt. Ltd.", "14 Dockside Road, Mumbai, India"),
        ("Nilgiri Valley Foods", "Plot 51, Mill Road, Coimbatore, India"),
        [
            ("Mango pickle in glass jars", 12, "jars", "400 g"),
            ("Chickpea snacks", 40, "pouches", "200 g"),
        ],
    ),
    (
        "Vietnam",
        ("Lotus Harbor Trading Co., Ltd.", "22 Pier Road, Ho Chi Minh City, Vietnam"),
        ("Song Xanh Cashew Factory", "Lot 8, Road 3, Long An, Vietnam"),
        [
            ("Roasted cashews, salted", 24, "packs", "150 g"),
            ("Cashew brittle bars", 48, "bars", "40 g"),
        ],
    ),
    (
        "Italy",
        ("Molo Vecchio Trading S.r.l.", "9 Via del Molo, Genoa, Italy"),
        ("Pastificio Colle Alto", "31 Via dei Mulini, Parma, Italy"),
        [
            ("Durum wheat spaghetti", 20, "packs", "500 g"),
            ("Almond biscotti", 16, "boxes", "250 g"),
        ],
    ),
    (
        "Thailand",
        ("Siam Lantern Trading Co., Ltd.", "77 Harbor Lane, Bangkok, Thailand"),
        ("Chao Rice Mill", "5 Canal Road, Nakhon Pathom, Thailand"),
        [
            ("Coconut milk in cans", 24, "cans", "400 ml"),
            ("Seaweed rice crackers", 36, "packs", "60 g"),
        ],
    ),
    (
        "Turkey",
        ("Blue Quay Export Ltd.", "3 Kordon Street, Izmir, Turkey"),
        ("Ege Orchard Foods", "18 Orchard Road, Manisa, Turkey"),
        [("Dried apricots", 30, "pouches", "250 g"), ("Sesame halva", 18, "tubs", "350 g")],
    ),
]
BUYERS = [
    ("Corner Pantry Foods LLC", "410 Sample Avenue, Brooklyn, NY 11238"),
    ("Hillside Grocers Inc.", "95 Sample Street, Yonkers, NY 10701"),
    ("Three Rivers Market LLC", "12 Sample Plaza, Jersey City, NJ 07302"),
]
WAREHOUSES = [
    ("Eastline Cold Storage", "77 Depot Road, Newark, NJ 07105"),
    ("Dock 4 Warehouse", "1500 Sample Parkway, Edison, NJ 08817"),
    ("Jamaica Bay Storage", "148 Sample Boulevard, Jamaica, NY 11434"),
]
# Real papers don't agree on what to call things, so these don't either.
WORDS = [
    {
        "seller": "Seller",
        "maker": "Manufacturer",
        "registration": "Mfr. FDA reg. no.",
        "deliver_to": "Deliver to",
        "date": "ETA New York",
    },
    {
        "seller": "Exporter",
        "maker": "Produced by",
        "registration": "Producer FDA no.",
        "deliver_to": "Ship to",
        "date": "Arrival date",
    },
    {
        "seller": "From",
        "maker": "Factory",
        "registration": "Factory FFR no.",
        "deliver_to": "Final delivery",
        "date": "Due New York",
    },
]


class Party(BaseModel):
    name: str | None
    address: str | None


class Item(BaseModel):
    description: str
    maker: Party
    registration: str | None
    packing: list[str]


class Papers(BaseModel):
    invoice_number: str
    seller: Party
    buyer: Party
    shipper: Party
    deliver_to: Party
    goods: list[Item]


class AnswerKey(BaseModel):
    planted: list[str]
    papers: Papers


def party(name_and_address: tuple[str, str] | None) -> Party:
    """A company's name and address. Both are null when the papers leave the company off."""
    name, address = name_and_address or (None, None)
    return Party(name=name, address=address)


def make_papers(i: int, planted: list[str]) -> Papers:
    """What shipment i's papers say, with its planted mistakes already in.

    Anything that isn't printed is null.
    """
    _, seller, maker, products = SOURCES[i % 5]
    # 11 digits like a real one, but starting with 000 so nobody mistakes it for one.
    number = f"000{random.randint(10_000_000, 99_999_999)}"
    if "registration" in planted:
        number = None if i % 2 else number[:-1]  # left off, or one digit short
    goods = [
        Item(
            description=name,
            maker=party(None if "maker" in planted else maker),
            registration=number,
            packing=[f"{random.randint(20, 90)} cartons", f"{count} {pack}", size],
        )
        for name, count, pack, size in products
    ]
    papers = Papers(
        invoice_number=f"{seller[0][:2].upper()}-{random.randint(1000, 9999)}",
        seller=party(seller),
        buyer=party(random.choice(BUYERS)),
        shipper=party(None if "shipper" in planted else seller),
        deliver_to=party(None if "deliver_to" in planted else random.choice(WAREHOUSES)),
        goods=goods,
    )
    if i == 1:  # the one you'll walk through on the call
        papers.invoice_number = "LH-2207"
        papers.buyer = party(BUYERS[0])
        papers.goods[0].packing[0] = "40 cartons"
        papers.goods[1].packing[0] = "25 cartons"
    if "quantity" in planted:
        for item in papers.goods:
            item.packing = item.packing[:1]
    if "description" in planted:
        papers.goods[0].description = "Foodstuff"
    return papers


def draw(i: int, papers: Papers, path: Path, scanned_bill: Image.Image | None = None) -> None:
    """Write the shipment's PDF: the invoice on page 1, the bill of lading on page 2.

    If scanned_bill is given, page 2 is that image instead.
    """
    words = WORDS[i % 3]
    pdf = canvas.Canvas(str(path), pagesize=letter)

    def text(x: int, y: int, line: str, size: int = 11, bold: bool = False) -> None:
        """Write one line on the page, starting at x, y."""
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        pdf.drawString(x, y, line)

    def block(y: int, label: str, who: Party) -> int:
        """Write a company and return where the next one goes. Skip it if it isn't printed."""
        if not who.name or not who.address:
            return y
        text(54, y, label, bold=True)
        text(170, y, who.name)
        text(170, y - 15, who.address)
        return y - 42

    text(54, 726, "COMMERCIAL INVOICE", 18, bold=True)
    text(54, 704, f"Invoice no. {papers.invoice_number}")
    y = block(664, words["seller"], papers.seller)
    first = papers.goods[0]
    y = block(y, words["maker"], first.maker)
    if first.registration:
        text(54, y, words["registration"], bold=True)
        text(170, y, first.registration)
        y -= 27
    y = block(y, "Bill to", papers.buyer)
    y = block(y, words["deliver_to"], papers.deliver_to)
    y -= 12
    text(54, y, "Goods", bold=True)
    text(290, y, "Quantity", bold=True)
    text(480, y, "Amount USD", bold=True)
    pdf.line(54, y - 7, 558, y - 7)
    amounts = [random.randint(1500, 6000) for _ in papers.goods]
    for item, amount in zip(papers.goods, amounts, strict=True):
        y -= 26
        text(54, y, item.description, 10)
        text(290, y, " x ".join(item.packing), 10)
        text(480, y, f"{amount:,}.00", 10)
    y -= 12
    pdf.line(54, y, 558, y)
    text(290, y - 20, "Total", bold=True)
    text(480, y - 20, f"{sum(amounts):,}.00", bold=True)
    text(54, y - 56, f"Country of origin: {SOURCES[i % 5][0]}")
    text(54, 40, FOOTER, 9)
    pdf.showPage()

    if scanned_bill:
        pdf.drawInlineImage(scanned_bill, 0, 0, *letter)  # pyright: ignore[reportUnknownMemberType]
        pdf.save()
        return
    text(54, 726, "BILL OF LADING", 18, bold=True)
    text(54, 704, f"Reference: invoice {papers.invoice_number}")
    y = block(664, "Shipper", papers.shipper)
    y = block(y, "Consignee", papers.buyer)
    arrives = date(2027, 1, 12) + timedelta(days=random.randint(0, 14))
    text(54, y, words["date"], bold=True)
    text(170, y, f"{arrives:%B} {arrives.day}, {arrives.year}")
    text(54, 40, FOOTER, 9)
    pdf.save()


def pictures(path: Path) -> list[Image.Image]:
    """Each page of a PDF as a greyscale image, so it can be scanned or photographed."""
    with pdfplumber.open(path) as pdf:
        return [page.to_image(resolution=150).original.convert("L") for page in pdf.pages]


def scan(page: Image.Image) -> Image.Image:
    """Crooked and slightly blurred, like an office scanner."""
    return page.rotate(random.choice([-2, 2]), fillcolor=255).filter(ImageFilter.GaussianBlur(1))


def photograph(page: Image.Image) -> Image.Image:
    """Taken with a phone: at an angle, on a dark desk, with a shadow down one side."""
    w, h = page.size
    corners = (-80, -40, -20, h + 60, w + 90, h + 30, w + 30, -90)
    smooth = Image.Resampling.BICUBIC
    photo = page.transform(page.size, Image.Transform.QUAD, corners, smooth, fillcolor=60)
    shadow = Image.linear_gradient("L").rotate(90).resize(page.size)  # pyright: ignore[reportUnknownMemberType]
    lighter = [128 + light // 2 for light in range(256)]  # the shadow never goes fully dark
    return ImageChops.multiply(photo, shadow.point(lighter))  # pyright: ignore[reportUnknownMemberType]


def main() -> None:
    """Make all 25 shipments in OUT, each a PDF with a JSON answer key.

    The fixed seed gives the same shipments on every run.
    """
    random.seed(15)
    OUT.mkdir(parents=True, exist_ok=True)
    mixed: list[str] = []
    for i in range(25):
        # 05 to 24 come in groups of four: no mistakes, then one, two and three.
        # Each group uses all six checks once, in a mixed order.
        place = (i - 5) % 4
        if i >= 5 and place == 1:
            mixed = random.sample(CHECKS, len(CHECKS))
        planted = SHOW[i] if i < 5 else [mixed[k] for k in GROUP[place]]
        papers = make_papers(i, planted)
        path = OUT / f"{i:02}.pdf"
        draw(i, papers, path)
        if i in HALF:
            draw(i, papers, path, scanned_bill=scan(pictures(path)[1]))
        if i in SCANS | PHOTOS:
            pages = [scan(page) if i in SCANS else photograph(page) for page in pictures(path)]
            pages[0].save(path, "PDF", resolution=150, save_all=True, append_images=pages[1:])
        key = AnswerKey(planted=planted, papers=papers)
        path.with_suffix(".json").write_text(key.model_dump_json(indent=2) + "\n")
    print(f"25 shipments in {OUT}/")


if __name__ == "__main__":
    main()
