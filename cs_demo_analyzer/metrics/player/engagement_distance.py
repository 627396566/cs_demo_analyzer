"""
平均交火距离指标

判断玩家倾向于近战突破（冲锋枪/步枪近战）
还是远距离架枪（狙击手）。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"engagement_distance": None}

    try:
        kills_df = parsed_data.get("kills")

        if kills_df is None or kills_df.empty:
            result["error"] = "missing kills data"
            return result

        result["engagement_distance"] = {
            "total_kills": int(len(kills_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
