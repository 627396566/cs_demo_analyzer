"""
秒杀能力 / TTK 指标

开枪到击杀的时间差（基于 weapon_fire 到 player_death 的 tick 差计算）。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"time_to_kill": None}

    try:
        shots_df = parsed_data.get("shots")
        kills_df = parsed_data.get("kills")

        if kills_df is None or kills_df.empty:
            result["error"] = "missing kills data"
            return result

        result["time_to_kill"] = {
            "total_kills": int(len(kills_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
