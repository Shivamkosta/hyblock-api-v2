from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import DEPTH, exchange_mapping
from src.app.core.enums import MarketType
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges

min_depth = 2


class OBRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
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

        def extract_depth_value(d):
            if d in ("quoteLevel", "fullbook"):
                return -1 if d == "quote" else 0
            digits = "".join(filter(str.isdigit, str(d)))
            return int(digits) if digits else float("inf")

        # Validate ascending order
        if depth_list != sorted(depth_list, key=extract_depth_value):
            raise_http_exception(status_code=422, error_code="INVALID_INPUT", message="Invalid depth sequence. Depth values must be in sorted order.")
        return depth_list

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class BestBidAndAskRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    depth: str = Field(Query("quote", include_in_schema=False))
    marketTypes: MarketType = Field(
        Query(
            MarketType.ALL.value,
            description='Please select the valid marketTypes (e.g. "all", "spot", "perpetuals").',
        )
    )
    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class BidAskSpreadRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    marketTypes: MarketType = Field(
        Query(
            MarketType.ALL.value,
            description='Please select the valid marketTypes (e.g. "all", "spot", "perpetuals").',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class BidAsk(BaseModel):
    openDate: int
    bid: float
    ask: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1724223600, "ask": 347768395.98476046, "bid": 481190189.74814093}})


class BidAskResponse(BaseModel):
    data: list[BidAsk]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1724223600, "ask": 347768395.98476046, "bid": 481190189.74814093}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class BidAskRatio(BaseModel):
    openDate: int
    bidAskRatio: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "bidAskRatio": 0.14752672038637354}})


class BidAskRatioResponse(BaseModel):
    data: list[BidAskRatio]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "bidAskRatio": 0.14752672038637354}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class BidAskDelta(BaseModel):
    openDate: int
    bidAskDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695711720, "bidAskDelta": -35945460.68240702}})


class BidAskDeltaResponse(BaseModel):
    data: list[BidAskDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1695711720, "bidAskDelta": -35945460.68240702}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class BidAskRatioDiff(BaseModel):
    openDate: int
    bidAskRatioDiff: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "bidAskRatioDiff": -163215377.8376366}})


class BidAskRatioDiffResponse(BaseModel):
    data: list[BidAskRatioDiff]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "bidAskRatioDiff": -163215377.8376366}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class CombinedBook(BaseModel):
    openDate: int
    combinedBook: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695717720, "combinedBook": 589398610.0514098}})


class CombinedBookResponse(BaseModel):
    data: list[CombinedBook]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1695717720, "combinedBook": 589398610.0514098}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class AsksIncreaseDecrease(BaseModel):
    openDate: int
    asksIncreaseDecrease: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695717720, "asksIncreaseDecrease": 5048640.743506074}})


class AsksIncreaseDecreaseResponse(BaseModel):
    data: list[AsksIncreaseDecrease]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1695717720, "asksIncreaseDecrease": 5048640.743506074}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class BidsIncreaseDecrease(BaseModel):
    openDate: int
    bidsIncreaseDecrease: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695717720, "bidsIncreaseDecrease": 5048640.743506074}})


class BidsIncreaseDecreaseResponse(BaseModel):
    data: list[BidsIncreaseDecrease]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1695717720, "bidsIncreaseDecrease": 5048640.743506074}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class BidAskSpread(BaseModel):
    openDate: int
    max: float
    avgSpread: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1698326940, "max": 0.27843641118409124, "avgSpread": 0.27843641118409124}})


class BidsAskSpreadResponse(BaseModel):
    data: list[BidAskSpread]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1698326940, "max": 0.27843641118409124, "avgSpread": 0.27843641118409124}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class BestBidAsk(BaseModel):
    openDate: int
    bestBid: float
    bestAsk: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1762246200, "bestBid": 103949.2, "bestAsk": 103949.3}})


class BestBidAskResponse(BaseModel):
    data: list[BestBidAsk]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1762246200, "bestBid": 103949.2, "bestAsk": 103949.3}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
