"""
团队致盲率指标

闪白队友的次数或时长，反映队伍协同失误率（即"白给"次数）。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"team_flash_rate": None}

    try:
        grenades_df = parsed_data.get("grenades")

        if grenades_df is None or grenades_df.empty:
            result["error"] = "missing grenades data"
            return result

        result["team_flash_rate"] = {
            "total_grenade_events": int(len(grenades_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
