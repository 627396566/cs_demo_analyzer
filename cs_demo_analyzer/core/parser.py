"""
CS Demo 解析器 - 基于 awpy 2.x

将 .dem 文件解析为标准化的 Pandas DataFrame 字典，供各指标模块消费。
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

import pandas as pd

try:
    from awpy import Demo
except ImportError as e:
    raise ImportError(
        "awpy not installed. Run: pip install awpy"
    ) from e


# awpy 2.x 返回的数据集中可能存在的 key 列表
_DATA_KEYS = [
    "rounds",
    "kills",
    "damages",
    "grenades",
    "smokes",
    "infernos",
    "bomb",
    "shots",
    "footsteps",
]


def _to_pandas(df_or_series):
    """将 Polars 或 Pandas DataFrame/Series 统一转换为 Pandas."""
    if df_or_series is None:
        return None
    try:
        import polars as pl
        if isinstance(df_or_series, pl.DataFrame):
            return df_or_series.to_pandas()
        if isinstance(df_or_series, pl.Series):
            return df_or_series.to_pandas()
    except ImportError:
        pass
    if isinstance(df_or_series, pd.DataFrame):
        return df_or_series
    return pd.DataFrame(df_or_series)


class DemoAnalyzer:
    """封装 awpy 2.x Demo 解析逻辑，返回标准化 DataFrame 字典。"""

    def __init__(self, demo_path: str):
        self.demo_path = Path(demo_path)
        if not self.demo_path.exists():
            raise FileNotFoundError(f"Demo file not found: {self.demo_path}")

    def parse(
        self,
    ) -> dict[str, pd.DataFrame]:
        """
        解析 demo 文件并返回 DataFrame 字典。

        Returns:
            字典，key 为数据集名称，value 为对应的 Pandas DataFrame
        """
        demo = Demo(str(self.demo_path), verbose=True)
        demo.parse()

        result: dict[str, pd.DataFrame] = {}

        for attr in _DATA_KEYS:
            try:
                raw = getattr(demo, attr, None)
            except Exception:
                continue
            if raw is None:
                continue

            if isinstance(raw, list):
                df = pd.DataFrame(raw)
            else:
                df = _to_pandas(raw)

            if df is not None and not df.empty:
                result[attr] = df.reset_index(drop=True)

        return result


def analyze_demo(
    demo_path: str,
) -> dict[str, pd.DataFrame]:
    """
    便捷入口函数：解析单个 demo 文件。

    Args:
        demo_path: .dem 文件路径

    Returns:
        包含各数据集 DataFrame 的字典
    """
    try:
        analyzer = DemoAnalyzer(demo_path)
        return analyzer.parse()
    except Exception as e:
        raise RuntimeError(f"Failed to parse demo '{demo_path}': {e}") from e


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python parser.py <path_to_demo.dem>")
        sys.exit(1)

    data = analyze_demo(sys.argv[1])
    print("Parsed datasets:", list(data.keys()))
    for name, df in data.items():
        print(f"  {name}: {len(df)} rows")
