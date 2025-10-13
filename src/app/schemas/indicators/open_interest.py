from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field
from pydantic.json_schema import SkipJsonSchema

from src.app.core.constants import exchange_mapping
from src.app.core.enums import AdvanceFilter, Anchor, MaketTypePerpStable
from src.app.schemas.common.base_request import BaseRequestModel, NormalizeModel
from src.app.schemas.common.metadata import MetaDataExchanges


class OpenInterestRequest(NormalizeModel, BaseRequestModel):
    marketTypes: MaketTypePerpStable = Field(Query(MaketTypePerpStable.ALL.value, description='Please select the valid marketTypes (e.g. "all", "perp_stable", "perp_coin").'))
    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class OpenInterestDeltaRequest(BaseRequestModel):
    marketTypes: MaketTypePerpStable = Field(Query(MaketTypePerpStable.ALL.value, description='Please select the valid marketTypes (e.g. "all", "perp_stable", "perp_coin").'))
    advanceFilter: AdvanceFilter | SkipJsonSchema[None] = Field(
        Query(
            default=AdvanceFilter.NONE.value,
            description=(
                "Select an advanced filter option. <br> "
                "empty means the operation will perform on the market value. <br>"
                "`normalize` Scales the series to a 0–1 range per selection.. <br> "
                "`anchor_1h` Computes anchored indicators with a 1-hour anchor window. <br> "
                "`anchor_4h` Computes anchored indicators with a 4-hour anchor window. <br>"
                "`anchor_1d` Computes anchored indicators with a 1-day anchor window. <br>"
                "If default is `none`, no advanced filter is applied and operations are "
                "performed directly on raw market values."
            ),
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class AnchoredOIDeltaRequest(BaseRequestModel):
    marketTypes: MaketTypePerpStable = Field(Query(MaketTypePerpStable.ALL.value, description='Please select the valid marketTypes (e.g. "all", "perp_stable", "perp_coin").'))
    anchor: Anchor = Field(
        Query(
            default=Anchor.ONE_DAY.value,
            description='Please select the valid anchor period, If you do not select any value the default will be `"1d"`. <br> `1h`: `1 hour` <br> `4h`: `4 hours` <br> `1d`: `1 day`',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class OpenInterest(BaseModel):
    openDate: int
    open: float
    low: float
    high: float
    close: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "open": 3298101915.6755, "low": 3297517559.4792995, "high": 3297517559.4792995, "close": 3297517559.4792995}})


class OpenInterestResponse(BaseModel):
    data: list[OpenInterest]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1665047820, "open": 3298101915.6755, "low": 3297517559.4792995, "high": 3297517559.4792995, "close": 3297517559.4792995}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )


class OpenInterestDelta(BaseModel):
    openDate: int
    openInterestDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "openInterestDelta": -390976.8887000084}})


class OpenInterestDeltaResponse(BaseModel):
    data: list[OpenInterestDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "openInterestDelta": -390976.8887000084}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class AnchoredOIDelta(BaseModel):
    openDate: int
    cumulativeOIDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1731110400, "cumulativeOIDelta": -174231946.92699814}})


class AnchoredOIDeltaResponse(BaseModel):
    data: list[AnchoredOIDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1731110400, "cumulativeOIDelta": -174231946.92699814}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
