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
        from_attributes=True
    )