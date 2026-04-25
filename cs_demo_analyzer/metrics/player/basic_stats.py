"""
基础数据指标

计算 K/D（击杀死亡比）与 ADR（回合平均造成伤害）。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"basic_stats": None}

    try:
        kills_df = parsed_data.get("kills")
        rounds_df = parsed_data.get("rounds")
        damages_df = parsed_data.get("damages")

        if kills_df is None or kills_df.empty:
            result["error"] = "missing kills data"
            return result

        result["basic_stats"] = {
            "total_kills": int(len(kills_df)),
            "total_rounds": int(len(rounds_df)) if rounds_df is not None else 0,
        }

    except Exception as e:
        result["error"] = str(e)

    return result
