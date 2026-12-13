from pydantic import BaseModel, ConfigDict


class CreditCardResponse(BaseModel):

    card_id: int
    bank_id: int
    name: str
    slug: str
    payment_network: str | None
    card_segment: str | None
    product_url: str | None
    image_url: str | None
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "bank_id": 1,
                    "name": "Example Credit Card",
                    "slug": "example-credit-card",
                    "card_id": 2,
                    "payment_network": "Example Network",
                    "card_segment": "Example Segment",
                    "product_url": "https://bank.invalid/card",
                    "image_url": "https://bank.invalid/card.png",
                    "is_active": True,
                }
            ]
        },
    )
