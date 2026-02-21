from typing import Optional

from pydantic import BaseModel


class ShortenRequest(BaseModel):
    original_url: str
    custom_code: Optional[str] = None