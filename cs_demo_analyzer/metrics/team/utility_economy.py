"""
道具经济转化指标

购买道具的总花费与实际造成的伤害/致盲收益的比值。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"utility_economy": None}

    try:
        damages_df = parsed_data.get("damages")

        if damages_df is None or damages_df.empty:
            result["error"] = "missing damages data"
            return result

        result["utility_economy"] = {
            "total_damage_records": int(len(damages_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
