from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class TOCPRRequest(BaseRequestModel):
    normalize: Normalize = Field(
        Query(
            Normalize.FALSE.value,
            description="Controls normalization of the indicator value.\n\n"
            "- `true`: Normalize using the coin's own historical min/max with the formula `(value - min) / (max - min)`.\n"
            "- `false`: Use the precomputed market-level value of the indicator without applying any normalization.\n",
        )
    )

    @field_validator("normalize")
    def normalize_fields(cls, values):
        values["coin"] = values.get("coin", "").lower()
        values["exchange"] = values.get("exchange", "").lower()
        return values

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class TransferOfContracts(BaseModel):
    openDate: int
    transfer_of_contracts: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1698326940, "transfer_of_contracts": 2973986.7339999946}})


class TransferOfContractsResponse(BaseModel):
    data: list[TransferOfContracts]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1698326940, "transfer_of_contracts": 2973986.7339999946}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class ParticipationRatio(BaseModel):
    openDate: int
    participation_ratio: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1698326940, "participation_ratio": 0.27843641118409124}})


class ParticipationRatioResponse(BaseModel):
    data: list[ParticipationRatio]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1698326940, "participation_ratio": 0.27843641118409124}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
