"""
经济劣势局胜率指标

统计强起局或半甲手枪局的翻盘胜率。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"eco_win_rate": None}

    try:
        rounds_df = parsed_data.get("rounds")

        if rounds_df is None or rounds_df.empty:
            result["error"] = "missing rounds data"
            return result

        result["eco_win_rate"] = {
            "total_rounds": int(len(rounds_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
