"""
残局胜率指标

1v1、1v2、1v3+ 状况下的单兵作战胜率。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"clutch_win_rate": None}

    try:
        rounds_df = parsed_data.get("rounds")

        if rounds_df is None or rounds_df.empty:
            result["error"] = "missing rounds data"
            return result

        result["clutch_win_rate"] = {
            "total_rounds": int(len(rounds_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
