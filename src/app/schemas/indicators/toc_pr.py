from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import MaketTypePerpStable
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class TOCPRRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    marketTypes: MaketTypePerpStable = Field(Query(MaketTypePerpStable.ALL.value, description='Please select the valid marketTypes (e.g. "all", "perp_stable", "perp_coin").'))
    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class TransferOfContracts(BaseModel):
    openDate: int
    transferOfContracts: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1698326940, "transferOfContracts": 2973986.7339999946}})


class TransferOfContractsResponse(BaseModel):
    data: list[TransferOfContracts]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1698326940, "transferOfContracts": 2973986.7339999946}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class ParticipationRatio(BaseModel):
    openDate: int
    participationRatio: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1698326940, "participationRatio": 0.27843641118409124}})


class ParticipationRatioResponse(BaseModel):
    data: list[ParticipationRatio]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1698326940, "participationRatio": 0.27843641118409124}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
