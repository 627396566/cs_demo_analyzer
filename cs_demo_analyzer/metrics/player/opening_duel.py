"""
首发交火指标

首杀尝试率（参与全场第一枪的比例）与首杀成功率，
是突破手/狙击手的核心考核指标。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"opening_duel": None}

    try:
        kills_df = parsed_data.get("kills")
        rounds_df = parsed_data.get("rounds")

        if kills_df is None or kills_df.empty:
            result["error"] = "missing kills data"
            return result

        result["opening_duel"] = {
            "total_kills": int(len(kills_df)),
            "total_rounds": int(len(rounds_df)) if rounds_df is not None else 0,
        }

    except Exception as e:
        result["error"] = str(e)

    return result
