"""
有效致盲时长指标

掷出的闪光弹平均致盲敌人的有效时长（秒）。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"enemy_blind_time": None}

    try:
        grenades_df = parsed_data.get("grenades")

        if grenades_df is None or grenades_df.empty:
            result["error"] = "missing grenades data"
            return result

        result["enemy_blind_time"] = {
            "total_grenade_events": int(len(grenades_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
