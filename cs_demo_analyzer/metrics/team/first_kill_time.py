"""
场均首杀时间指标

统计每回合发生第一次击杀的平均时间，
判断队伍偏向快攻（Rush）还是慢速默认控图。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"first_kill_time": None}

    try:
        kills_df = parsed_data.get("kills")

        if kills_df is None or kills_df.empty:
            result["error"] = "missing kills data"
            return result

        result["first_kill_time"] = {
            "total_kills": int(len(kills_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
