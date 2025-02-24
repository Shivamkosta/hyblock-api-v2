import traceback
from datetime import datetime, timezone

from src.app.core.database import get_collection_instance
from src.app.core.enums import Dbs
from src.app.core.logger import log_error
from src.app.core.utilities.time_helper import get_utc_date, str_to_datetime


async def get_api_key_info(api_key: str):
    try:
        """Fetch user data from the database and check if the API key is valid."""
        db_collection = await get_collection_instance(
            Dbs.USERDB.value, "professional_plan_user_info"
        )

        pipeline = [
            {"$match": {"apiKeyInfo.api_key": api_key}},
            {
                "$lookup": {
                    "from": "Users",
                    "localField": "userid",
                    "foreignField": "_id",
                    "as": "user_info",
                    "pipeline": [{"$project": {"plan": 1, "isProfessional": 1}}],
                }
            },
            {"$unwind": "$user_info"},
            {
                "$project": {
                    "userid": 1,
                    "apiKeyInfo": 1,
                    "plan": "$user_info.plan",
                    "isProfessional": "$user_info.isProfessional",
                }
            },
        ]

        user_data = await db_collection.aggregate(pipeline).to_list(length=1)
        if not user_data:
            return {"apikey_is_valid": False}

        user = user_data[0]
        current_date = get_utc_date()
        plan = user["plan"]

        # Check Free Professional Expiry
        free_prof_expiry = plan.get("freeProfessionalExpiry")
        if free_prof_expiry:
            if isinstance(free_prof_expiry, str):
                free_prof_expiry = str_to_datetime(free_prof_expiry)
            elif (
                isinstance(free_prof_expiry, datetime)
                and free_prof_expiry.tzinfo is None
            ):
                free_prof_expiry = free_prof_expiry.replace(tzinfo=timezone.utc)
        is_free_professional = bool(
            free_prof_expiry and free_prof_expiry > current_date
        )
        is_professional = is_free_professional or user.get("isProfessional")

        return {
            "apikey_is_valid": is_professional or (plan["validTill"] > current_date),
            "valid_till": free_prof_expiry
            if is_free_professional
            else plan["validTill"],
            "last_sync_with_db": current_date,
            "plan_details": {"interval": plan.get("interval")},
            "is_token_valid": False,
            "api_key": user.get("apiKeyInfo").get("api_key"),
        }
    except Exception as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")
        return {"apikey_is_valid": False}
