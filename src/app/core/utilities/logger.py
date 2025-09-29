import logging
import time
import traceback

import orjson
from aiobotocore.session import get_session
from fastapi import Request

from src.app.core.config import settings
from src.app.core.utilities.data_helper import class_to_dict

logger_ = logging.getLogger(__name__)

# SQS client config
session = get_session()
SQS_URL = settings.sqs_url
_sqs_client = None


# Reusable client creator
async def get_sqs_client():
    global _sqs_client
    if _sqs_client is None:
        _sqs_client = await session.create_client("sqs", region_name=settings.region).__aenter__()
    return _sqs_client


# Main logger function
async def logger(request: Request, params, status: int, message: str = None):
    try:
        if not hasattr(request.state, "timestamp"):
            return
        current_time = int(time.time() * 1000)
        latency_ms = current_time - request.state.timestamp

        log_message = {
            "api_key": request.headers.get("x-api-key"),
            "response_status": status,
            "path": request.scope["path"],
            "ip": request.client.host,
            "params": class_to_dict(params),
            "timestamp": current_time,
            "latency": latency_ms,
            "message": message,
        }
        client = await get_sqs_client()
        await client.send_message(QueueUrl=SQS_URL, MessageBody=orjson.dumps(log_message).decode("utf-8"))
    except Exception as e:
        logger_.error("Unexpected error in logger: %s\n%s", e, traceback.format_exc())
