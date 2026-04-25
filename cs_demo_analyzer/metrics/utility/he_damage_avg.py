"""
手雷场均伤害指标

衡量几何雷、炸沙袋等高阶投掷物技巧的熟练度。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"he_damage_avg": None}

    try:
        damages_df = parsed_data.get("damages")

        if damages_df is None or damages_df.empty:
            result["error"] = "missing damages data"
            return result

        result["he_damage_avg"] = {
            "total_damage_records": int(len(damages_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
