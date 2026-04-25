"""
破点击杀转化率指标

投掷辅助道具（如闪光/瞬爆雷）后短时间内（5秒内）
己方成功取得首杀的概率。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"entry_conversion": None}

    try:
        grenades_df = parsed_data.get("grenades")
        kills_df = parsed_data.get("kills")

        if grenades_df is None or grenades_df.empty:
            result["error"] = "missing grenades data"
            return result

        result["entry_conversion"] = {
            "total_grenade_events": int(len(grenades_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
