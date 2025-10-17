from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import DEPTH, exchange_mapping
from src.app.core.enums import MarketType
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges

min_depth = 2


class GlobalOrderbookRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    coin: str = Field(Query("btc", include_in_schema=False))
    depth: str = Field(
        Query(
            "0,5",
            description="You can enter one or more depths separated by commas to add them together. "
            "For example, right now it says `1`: `depth1`, `2`: `depth2` etc. but it should be more clear. "
            "If user types in only `1`, it means `0-1%`. If user types in `1,5` this means `1-5%` (it skips `0-1%`). <br>"
            "`quote`: `quoteLevel` <br>"
            "`1`: `depth1` <br>"
            "`2`: `depth2` <br>"
            "`5`: `depth5` <br>"
            "`10`: `depth10` <br>"
            "`20`: `depth20` <br>"
            "`full`: `fullbook` <br>"
            "Available values: quote, 1, 2, 5, 10, 20, full",
        )
    )
    marketTypes: MarketType = Field(
        Query(
            MarketType.ALL.value,
            description='Please select the valid marketTypes (e.g. "all", "spot", "perpetuals").',
        )
    )

    @field_validator("depth")
    def check_depth(cls, value: str):
        depth_list = [d.strip() for d in value.split(",")]
        if len(depth_list) > min_depth:
            raise_http_exception(status_code=422, error_code="INVALID_INPUT", message="The depth field cannot have more than two values.")
        depth_list = [d for d in depth_list if d != "0"]
        for idx, dep in enumerate(depth_list):
            if dep not in DEPTH:
                raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"{dep} is not a valid depth. It should be one of {list(DEPTH.keys())}.")
            depth_list[idx] = DEPTH[dep]

        # ✅ Check if the list is sorted
        if depth_list != sorted(depth_list):
            raise_http_exception(status_code=422, error_code="INVALID_INPUT", message="Invalid depth sequence. Depth values must be in sorted order.")
        return depth_list

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class GlobalBidAsk(BaseModel):
    openDate: int
    globalBid: float
    globalAsk: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1759916940, "globalAsk": 621280799.1301004, "globalBid": 749219121.9116011}})


class GlobalBidAskResponse(BaseModel):
    data: list[GlobalBidAsk]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1759916940, "globalAsk": 621280799.1301004, "globalBid": 749219121.9116011}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class GlobalBidAskRatio(BaseModel):
    openDate: int
    globalBidAskRatio: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "globalBidAskRatio": 0.14752672038637354}})


class GlobalBidAskRatioResponse(BaseModel):
    data: list[GlobalBidAskRatio]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "globalBidAskRatio": 0.14752672038637354}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class GlobalBidAskDelta(BaseModel):
    openDate: int
    globalBidAskDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695711720, "globalBidAskDelta": -35945460.68240702}})


class GlobalBidAskDeltaResponse(BaseModel):
    data: list[GlobalBidAskDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1695711720, "globalBidAskDelta": -35945460.68240702}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class GlobalBidAskRatioIncreaseDecrease(BaseModel):
    openDate: int
    globalBidAskRatioIncreaseDecrease: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "globalBidAskRatioIncreaseDecrease": -163215377.8376366}})


class GlobalBidAskRatioIncreaseDecreaseResponse(BaseModel):
    data: list[GlobalBidAskRatioIncreaseDecrease]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1665047820, "globalBidAskRatioIncreaseDecrease": -163215377.8376366}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class GlobalCombinedBook(BaseModel):
    openDate: int
    globalCombinedBook: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695717720, "globalCombinedBook": 589398610.0514098}})


class GlobalCombinedBookResponse(BaseModel):
    data: list[GlobalCombinedBook]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1695717720, "globalCombinedBook": 589398610.0514098}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class GlobalAsksIncreaseDecrease(BaseModel):
    openDate: int
    globalAsksIncreaseDecrease: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695717720, "globalAsksIncreaseDecrease": 5048640.743506074}})


class GlobalAsksIncreaseDecreaseResponse(BaseModel):
    data: list[GlobalAsksIncreaseDecrease]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1695717720, "globalAsksIncreaseDecrease": 5048640.743506074}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class GlobalBidsIncreaseDecrease(BaseModel):
    openDate: int
    globalBidsIncreaseDecrease: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695717720, "globalBidsIncreaseDecrease": 5048640.743506074}})


class GlobalBidsIncreaseDecreaseResponse(BaseModel):
    data: list[GlobalBidsIncreaseDecrease]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1695717720, "globalBidsIncreaseDecrease": 5048640.743506074}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
