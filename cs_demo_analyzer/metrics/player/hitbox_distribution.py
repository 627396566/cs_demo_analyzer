"""
击中部位分布指标

爆头率及命中胸部、腹部、腿部的概率分布。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"hitbox_distribution": None}

    try:
        damages_df = parsed_data.get("damages")

        if damages_df is None or damages_df.empty:
            result["error"] = "missing damages data"
            return result

        result["hitbox_distribution"] = {
            "total_damage_records": int(len(damages_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
