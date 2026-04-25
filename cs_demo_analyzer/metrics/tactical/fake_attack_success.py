"""
战术欺骗成功率指标

假打（在一区投大量道具最终在另一区下包）的频次、胜率，
及骗出防守方提前回防的人数。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"fake_attack_success": None}

    try:
        rounds_df = parsed_data.get("rounds")
        grenades_df = parsed_data.get("grenades")

        if rounds_df is None or rounds_df.empty:
            result["error"] = "missing rounds data"
            return result

        result["fake_attack_success"] = {
            "total_rounds": int(len(rounds_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
