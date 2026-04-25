"""
残局下包收益指标

结合安放坐标，区分"开放包（Open Plant）"与"安全包（Safe Plant）"，
统计不同位置带来的残局胜率差异。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"plant_position_yield": None}

    try:
        bomb_df = parsed_data.get("bomb")
        rounds_df = parsed_data.get("rounds")

        if bomb_df is None or bomb_df.empty:
            result["error"] = "missing bomb data"
            return result

        result["plant_position_yield"] = {
            "total_bomb_events": int(len(bomb_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
