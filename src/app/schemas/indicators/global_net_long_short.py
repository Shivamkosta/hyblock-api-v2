from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field
from pydantic.json_schema import SkipJsonSchema

from src.app.core.constants import exchange_mapping
from src.app.core.enums import AdvanceFilter, Anchor, MaketTypePerpStable
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class NetLongShortRequest(BaseRequestModel):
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


class AnchoredGlobalLongShortRequest(BaseRequestModel):
    marketTypes: MaketTypePerpStable = Field(Query(MaketTypePerpStable.ALL.value, description='Please select the valid marketTypes (e.g. "all", "perp_stable", "perp_coin").'))
    anchor: Anchor = Field(
        Query(
            default=Anchor.ONE_DAY.value,
            description='Please select the valid anchor period, If you do not select any value the default will be `"1d"`. <br> `1h`: `1 hour` <br> `4h`: `4 hours` <br> `1d`: `1 day`',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class NetLongShort(BaseModel):
    openDate: int
    netLongs: float
    netShorts: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691895600, "netLongs": 143148.06752739966, "netShorts": 1380851.9324726004}})


class NetLongShortResponse(BaseModel):
    data: list[NetLongShort]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1691895600, "netLongs": 143148.06752739966, "netShorts": 1380851.9324726004}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class NetLongShortDelta(BaseModel):
    openDate: int
    netLongShortDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691747820, "netLongShortDelta": -1680200}})


class NetLongShortDeltaResponse(BaseModel):
    data: list[NetLongShortDelta]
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
