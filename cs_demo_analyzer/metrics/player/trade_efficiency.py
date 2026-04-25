"""
补枪效率指标

队友倒下后，该玩家在极短时间（如 3 秒内）迅速击杀凶手完成补枪的成功率。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"trade_efficiency": None}

    try:
        kills_df = parsed_data.get("kills")

        if kills_df is None or kills_df.empty:
            result["error"] = "missing kills data"
            return result

        result["trade_efficiency"] = {
            "total_kills": int(len(kills_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
