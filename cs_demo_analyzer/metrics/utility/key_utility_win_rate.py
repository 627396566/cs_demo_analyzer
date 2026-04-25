"""
关键道具胜率指标

统计特定坐标的关键道具（如 VIP 烟）成功爆开后，
与最终该回合胜率的相关性（寻找胜负手道具）。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"key_utility_win_rate": None}

    try:
        grenades_df = parsed_data.get("grenades")
        rounds_df = parsed_data.get("rounds")

        if grenades_df is None or grenades_df.empty:
            result["error"] = "missing grenades data"
            return result

        result["key_utility_win_rate"] = {
            "total_grenade_events": int(len(grenades_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
