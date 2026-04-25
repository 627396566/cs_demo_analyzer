"""
地图控制能力指标

评估队伍对地图关键区域的控制与推进情况，
可通过 Tick 坐标的凸包面积或特定区域占据人数计算。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"map_control": None}

    try:
        rounds_df = parsed_data.get("rounds")
        kills_df = parsed_data.get("kills")

        if rounds_df is None or rounds_df.empty:
            result["error"] = "missing rounds data"
            return result

        result["map_control"] = {
            "total_rounds": int(len(rounds_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
