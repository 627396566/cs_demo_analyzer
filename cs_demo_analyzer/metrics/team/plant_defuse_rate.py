"""
安放/拆除率指标

进点后的炸弹守包成功率，以及 CT 方的回防拆弹成功率。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"plant_defuse_rate": None}

    try:
        bomb_df = parsed_data.get("bomb")
        rounds_df = parsed_data.get("rounds")

        if bomb_df is None or bomb_df.empty:
            result["error"] = "missing bomb data"
            return result

        result["plant_defuse_rate"] = {
            "total_bomb_events": int(len(bomb_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
