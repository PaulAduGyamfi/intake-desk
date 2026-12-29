"""The form: what we need to know from one shipment's papers.

The model reads these descriptions, so they are written for a reader.
"""

from pydantic import BaseModel, Field


class Party(BaseModel):
    name: str | None = Field(default=None, description="As printed. Null if not printed")
    address: str | None = Field(
        default=None, description="Street, city and country on one line. Null if not printed"
    )


class Goods(BaseModel):
    description: str = Field(description="What the goods are, exactly as printed")
    maker: Party = Field(
        description="Who made the goods. Only a company the papers call the manufacturer, "
        "maker, producer or factory. Null if the papers only name a seller"
    )
    registration: str | None = Field(
        default=None,
        description="The factory's FDA registration number, exactly as printed. The papers may "
        "call it an FDA number or FFR. Null if not printed",
    )
    packing: list[str] = Field(
        description="Each size of package, largest first, as printed. For example "
        "['40 cartons', '24 packs', '150 g'], or just ['40 cartons'] if that's all it says"
    )


class Papers(BaseModel):
    invoice_number: str | None = Field(default=None, description="Exactly as printed")
    seller: Party = Field(description="Who issued the invoice")
    buyer: Party = Field(description="Who the invoice is billed to")
    shipper: Party = Field(description="The shipper named on the bill of lading, or null")
    deliver_to: Party = Field(
        description="Where the goods will be delivered. Only an address the papers call a "
        "delivery or ship-to address. Null if the papers only give the buyer's address"
    )
    goods: list[Goods] = Field(description="One entry for each line of the invoice")
