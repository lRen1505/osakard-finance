
from pydantic import BaseModel, ConfigDict


class BankResponse(BaseModel):

    bank_id: int
    name: str
    slug: str
    website_url: str | None = None
    logo_url: str | None = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
