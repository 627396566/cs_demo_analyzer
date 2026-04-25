"""
CS Demo 分析编排器

统一入口：将 DemoParser 解析结果分发到各 Metric 模块，
收集并汇总所有指标结果。
"""

from __future__ import annotations

import importlib
import pkgutil
from dataclasses import dataclass, field
from typing import Iterator

from .parser import DemoAnalyzer


@dataclass
class AnalysisResult:
    """单次分析的聚合结果容器。"""

    basic_stats: dict | None = None
    clutch_win_rate: dict | None = None
    engagement_distance: dict | None = None
    hitbox_distribution: dict | None = None
    kast_score: dict | None = None
    multikill_rate: dict | None = None
    opening_duel: dict | None = None
    time_to_kill: dict | None = None
    trade_efficiency: dict | None = None
    default_vs_execute: dict | None = None
    fake_attack_success: dict | None = None
    plant_position_yield: dict | None = None
    zone_control_win_rate: dict | None = None
    advantage_conversion: dict | None = None
    eco_win_rate: dict | None = None
    first_kill_time: dict | None = None
    map_control: dict | None = None
    plant_defuse_rate: dict | None = None
    trade_kill_spacing: dict | None = None
    utility_economy: dict | None = None
    area_denial_time: dict | None = None
    enemy_blind_time: dict | None = None
    entry_conversion: dict | None = None
    he_damage_avg: dict | None = None
    key_utility_win_rate: dict | None = None
    team_flash_rate: dict | None = None
    errors: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        result = {
            name: getattr(self, name)
            for name in self._field_names()
            if getattr(self, name) is not None
        }
        if self.errors:
            result["_errors"] = self.errors
        return result

    @classmethod
    def _field_names(cls) -> Iterator[str]:
        import dataclasses

        for f in dataclasses.fields(cls):
            if f.name != "errors":
                yield f.name


def _discover_metric_modules():
    """
    动态发现 metrics.* 下所有包含 analyze() 函数的子模块。

    遍历 player / tactical / team / utility 四个子包，
    自动收集其下的 metric 模块。
    """
    metric_packages = [
        "cs_demo_analyzer.metrics.player",
        "cs_demo_analyzer.metrics.tactical",
        "cs_demo_analyzer.metrics.team",
        "cs_demo_analyzer.metrics.utility",
    ]
    discovered = []
    for pkg_name in metric_packages:
        pkg = importlib.import_module(pkg_name)
        for _importer, modname, _ispkg in pkgutil.iter_modules(pkg.__path__, pkg_name + "."):
            mod = importlib.import_module(modname)
            if hasattr(mod, "analyze"):
                discovered.append(mod)
    return discovered


def run_metrics(parsed_data: dict) -> AnalysisResult:
    """
    将 parsed_data 分发给所有已发现的 metric 模块，
    收集结果并写入 AnalysisResult。

    Args:
        parsed_data: DemoAnalyzer.parse() 返回的 DataFrame 字典

    Returns:
        包含所有指标结果的 AnalysisResult 实例
    """
    result = AnalysisResult()
    for mod in _discover_metric_modules():
        mod_name = mod.__name__.rsplit(".", 1)[-1]
        try:
            res = mod.analyze(parsed_data)
            for key, value in res.items():
                if hasattr(result, key):
                    setattr(result, key, value)
        except Exception as e:
            result.errors[mod_name] = str(e)
    return result


class DemoAnalyzerOrchestrator(DemoAnalyzer):
    """
    在 DemoAnalyzer 基础上扩展：解析完成后自动运行所有指标。

    继承自 DemoAnalyzer，解析 .dem 文件，
    并通过 run_metrics() 聚合所有 metrics 模块的结果。
    """

    def analyze(self, **kwargs) -> AnalysisResult:
        """
        解析 demo 文件并运行全部分析指标。

        kwargs 会透传给父类 DemoAnalyzer.parse()。

        Returns:
            AnalysisResult 聚合结果对象
        """
        parsed_data = self.parse(**kwargs)
        return run_metrics(parsed_data)
