from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Anchor, Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class GlobalNetLongShortRequest(BaseRequestModel):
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


class AnchoredGlobalLongShortRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default="1d",
            description='Please enter the anchor period (e.g. `"1d", "1h", "4h"`). If you do not enter any value the default will be `"1d"`.',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class GlobalNetLongShort(BaseModel):
    openDate: int
    netLongs: float
    netShorts: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691895600, "netLongs": 143148.06752739966, "netShorts": 1380851.9324726004}})


class GlobalNetLongShortResponse(BaseModel):
    data: list[GlobalNetLongShort]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1691895600, "netLongs": 143148.06752739966, "netShorts": 1380851.9324726004}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class GlobalNetLongShortDelta(BaseModel):
    openDate: int
    netLongShortDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691747820, "netLongShortDelta": -1680200}})


class GlobalNetLongShortDeltaResponse(BaseModel):
    data: list[GlobalNetLongShortDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1691747820, "netLongShortDelta": -1680200}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class AnchoredCLSD(BaseModel):
    openDate: int
    cumulativeLongShortDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1731499200, "cumulativeLongShortDelta": -695096.796802564}})


class AnchoredCLSDResponse(BaseModel):
    data: list[AnchoredCLSD]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1731499200, "cumulativeLongShortDelta": -695096.796802564}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class AnchoredCLS(BaseModel):
    openDate: int
    cumulativeNetLongs: float
    cumulativeNetShorts: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1731110400, "cumulativeNetLongs": -12209539.330233138, "cumulativeNetShorts": 10690860.669766858}})


class AnchoredCLSResponse(BaseModel):
    data: list[AnchoredCLS]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1731110400, "cumulativeNetLongs": -12209539.330233138, "cumulativeNetShorts": 10690860.669766858}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )
