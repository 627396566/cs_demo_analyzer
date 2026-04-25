"""
默认 vs 爆弹胜率指标

通过分析同时间段内道具投掷密集程度区分慢速默认与快速爆弹一波流，
并对比两者胜率。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"default_vs_execute": None}

    try:
        rounds_df = parsed_data.get("rounds")
        grenades_df = parsed_data.get("grenades")

        if rounds_df is None or rounds_df.empty:
            result["error"] = "missing rounds data"
            return result

        result["default_vs_execute"] = {
            "total_rounds": int(len(rounds_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
