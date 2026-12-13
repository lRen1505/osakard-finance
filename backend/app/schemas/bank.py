
from pydantic import BaseModel, ConfigDict


class BankResponse(BaseModel):

    bank_id: int
    name: str
    slug: str
    website_url: str | None = None
    logo_url: str | None = None
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "bank_id": 1,
                    "name": "Example Bank",
                    "slug": "example-bank",
                    "website_url": "https://bank.invalid",
                    "logo_url": "https://bank.invalid/logo.png",
                    "is_active": True,
                }
            ]
        },
    )
