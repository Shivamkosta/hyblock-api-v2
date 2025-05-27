from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class TOCPRRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class TransferOfContracts(BaseModel):
    openDate: int
    transfer_of_contracts: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1698326940, "transfer_of_contracts": 2973986.7339999946}}


class TOCMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class TransferOfContractsResponse(BaseModel):
    data: list[TransferOfContracts]
    metadata: TOCMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1698326940, "transfer_of_contracts": 2973986.7339999946}], "metadata": {"exchanges": ["binance"]}}}


class ParticipationRatio(BaseModel):
    openDate: int
    participation_ratio: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1698326940, "participation_ratio": 0.27843641118409124}}


class ParticipationRatioResponse(BaseModel):
    data: list[ParticipationRatio]
    metadata: TOCMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1698326940, "participation_ratio": 0.27843641118409124}], "metadata": {"exchanges": ["binance"]}}}
