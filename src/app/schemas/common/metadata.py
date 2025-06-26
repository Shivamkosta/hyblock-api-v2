from pydantic import BaseModel


class MetaDataExchanges(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binancestable"]}}
