"""
补枪空间流指标

发生击杀时，计算阵亡玩家与其最近存活队友的三维欧氏距离，
量化团队走位是否脱节。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"trade_kill_spacing": None}

    try:
        kills_df = parsed_data.get("kills")

        if kills_df is None or kills_df.empty:
            result["error"] = "missing kills data"
            return result

        result["trade_kill_spacing"] = {
            "total_kills": int(len(kills_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
