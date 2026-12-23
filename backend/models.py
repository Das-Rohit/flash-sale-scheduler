from pydantic import BaseModel, Field, field_validator
from datetime import datetime

class CampaignIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    start: datetime
    end: datetime
    banner: str = Field(default="FLASH SALE", max_length=120)

    @field_validator("end")
    @classmethod
    def end_after_start(cls, end, info):
        start = info.data.get("start")
        if start and end <= start:
            raise ValueError("End must be later than start (half-open interval [start, end)).")
        return end
