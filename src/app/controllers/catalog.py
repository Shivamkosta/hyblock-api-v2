from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.utilities.exception_helper import raise_http_exception


async def get_data(request: Request, params, background_tasks: BackgroundTasks):
    try:
        params

        # field_mapper = {"open": ("$first", 0), "high": ("$max", 1), "low": ("$min", 2), "close": ("$last", 3)}
        # args = construct_args(params, field_mapper, Indicators.TRADE.value)
        # args["symbol"] = get_symbol(args["exchange"], params.get("coin") if isinstance(params, dict) else getattr(params, "coin", None))
        #
        # # Add logging to background tasks with appropriate arguments
        # background_tasks.add_task(logger, request, params, 200)
        # return await trade_data(args, background_tasks)
        return []
    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
