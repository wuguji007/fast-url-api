from pydantic import BaseModel, AnyHttpUrl
from datetime import datetime

class URLCreate(BaseModel):
    url: AnyHttpUrl

class URLResponse(BaseModel):
    short_code: str
    short_url:  str
    original:   str
    model_config = {"from_attributes": True}

class URLInfo(BaseModel):
    short_code: str
    original:   str
    clicks:     int
    created_at: datetime
    model_config = {"from_attributes": True}