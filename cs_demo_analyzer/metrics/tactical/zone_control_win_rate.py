"""
特定区域胜率转化指标

队伍在开局时间（如 40 秒内）拿下关键中立区域后
带来的回合胜率转化。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"zone_control_win_rate": None}

    try:
        rounds_df = parsed_data.get("rounds")

        if rounds_df is None or rounds_df.empty:
            result["error"] = "missing rounds data"
            return result

        result["zone_control_win_rate"] = {
            "total_rounds": int(len(rounds_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
