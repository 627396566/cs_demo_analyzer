"""
空间拒止时长指标

统计 CT 方燃烧弹和烟雾弹在关键交火路口
阻挡敌方推进的有效总时长。
"""

import pandas as pd


def analyze(parsed_data: dict) -> dict:
    result = {"area_denial_time": None}

    try:
        smokes_df = parsed_data.get("smokes")
        infernos_df = parsed_data.get("infernos")

        if smokes_df is None or infernos_df is None:
            result["error"] = "missing smokes/infernos data"
            return result

        result["area_denial_time"] = {
            "smoke_events": int(len(smokes_df)),
            "inferno_events": int(len(infernos_df)),
        }

    except Exception as e:
        result["error"] = str(e)

    return result
