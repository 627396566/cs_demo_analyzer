"""
KAST 计算器

统计包含击杀（Kill）、助攻（Assist）、存活（Survive）
或死后被队友补枪（Trade）的回合占总回合的百分比。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"kast_score": None}

    try:
        kills_df = parsed_data.get("kills")
        rounds_df = parsed_data.get("rounds")

        if rounds_df is None or rounds_df.empty:
            result["error"] = "missing rounds data"
            return result

        result["kast_score"] = {
            "total_rounds": int(len(rounds_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
