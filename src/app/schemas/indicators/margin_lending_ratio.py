from pydantic import BaseModel, ConfigDict

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import BaseRequestModel, NormalizeModel
from src.app.schemas.common.metadata import MetaDataExchanges


class MarginLendingRatioRequest(NormalizeModel, BaseRequestModel):
    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["okx"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class MarginLendingRatio(BaseModel):
    openDate: int
    marginLendingRatio: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691659200, "marginLendingRatio": 13.7318}})


class MarginLendingRatioResponse(BaseModel):
    data: list[MarginLendingRatio]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1691659200, "marginLendingRatio": 13.7318}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
