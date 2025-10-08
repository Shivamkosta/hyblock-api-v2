from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import DEPTH, exchange_mapping
from src.app.core.enums import MarketType
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import BaseRequestModel, NormalizeModel
from src.app.schemas.common.metadata import MetaDataExchanges

min_depth = 2


class GlobalOrderbookRequest(NormalizeModel, BaseRequestModel):
    coin: str = Field(Query("all_coins", include_in_schema=False))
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
    bid: float
    ask: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1724223600, "ask": 347768395.98476046, "bid": 481190189.74814093}})


class GlobalBidAskResponse(BaseModel):
    data: list[GlobalBidAsk]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1724223600, "ask": 347768395.98476046, "bid": 481190189.74814093}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
