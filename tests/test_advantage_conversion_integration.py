"""Integration tests for advantage_conversion with synthetic data."""

import pytest
import pandas as pd
from cs_demo_analyzer.metrics.team.advantage_conversion import (
    _is_a_attacking,
    _identify_teams,
    _classify_first_kills,
    analyze,
)


def make_kills_df(rows):
    return pd.DataFrame(rows)


def make_rounds_df(rows):
    return pd.DataFrame(rows)


# Standard player sets for tests (using sid key as str)
A_PLAYERS = {str(i): f"A{i}" for i in range(1, 6)}
B_PLAYERS = {str(i): f"B{i}" for i in range(6, 11)}


class TestIdentifyTeams:
    def test_ct_t_split(self):
        kills = make_kills_df([
            {"round_num": 1, "attacker_side": "ct", "attacker_steamid": 1.0,
             "attacker_name": "CT1", "victim_side": "t", "victim_steamid": 6.0, "victim_name": "T1", "tick": 100},
            {"round_num": 2, "attacker_side": "t", "attacker_steamid": 6.0,
             "attacker_name": "T1", "victim_side": "ct", "victim_steamid": 1.0, "victim_name": "CT1", "tick": 200},
            {"round_num": 3, "attacker_side": "ct", "attacker_steamid": 2.0,
             "attacker_name": "CT2", "victim_side": "t", "victim_steamid": 7.0, "victim_name": "T2", "tick": 300},
            {"round_num": 4, "attacker_side": "t", "attacker_steamid": 7.0,
             "attacker_name": "T2", "victim_side": "ct", "victim_steamid": 2.0, "victim_name": "CT2", "tick": 400},
            {"round_num": 5, "attacker_side": "ct", "attacker_steamid": 3.0,
             "attacker_name": "CT3", "victim_side": "t", "victim_steamid": 8.0, "victim_name": "T3", "tick": 500},
            {"round_num": 6, "attacker_side": "t", "attacker_steamid": 8.0,
             "attacker_name": "T3", "victim_side": "ct", "victim_steamid": 3.0, "victim_name": "CT3", "tick": 600},
            {"round_num": 7, "attacker_side": "ct", "attacker_steamid": 4.0,
             "attacker_name": "CT4", "victim_side": "t", "victim_steamid": 9.0, "victim_name": "T4", "tick": 700},
            {"round_num": 8, "attacker_side": "t", "attacker_steamid": 9.0,
             "attacker_name": "T4", "victim_side": "ct", "victim_steamid": 4.0, "victim_name": "CT4", "tick": 800},
            {"round_num": 9, "attacker_side": "ct", "attacker_steamid": 5.0,
             "attacker_name": "CT5", "victim_side": "t", "victim_steamid": 10.0, "victim_name": "T5", "tick": 900},
            {"round_num": 10, "attacker_side": "t", "attacker_steamid": 10.0,
             "attacker_name": "T5", "victim_side": "ct", "victim_steamid": 5.0, "victim_name": "CT5", "tick": 1000},
            {"round_num": 11, "attacker_side": "ct", "attacker_steamid": 1.0,
             "attacker_name": "CT1", "victim_side": "t", "victim_steamid": 6.0, "victim_name": "T1", "tick": 1100},
            {"round_num": 12, "attacker_side": "t", "attacker_steamid": 6.0,
             "attacker_name": "T1", "victim_side": "ct", "victim_steamid": 1.0, "victim_name": "CT1", "tick": 1200},
        ])
        a_players, b_players = _identify_teams(kills)
        assert len(a_players) == 5
        assert len(b_players) == 5
        assert "1" in a_players
        assert "6" in b_players
        assert a_players["1"] == "CT1"
        assert b_players["6"] == "T1"

    def test_fewer_than_5_returns_available(self):
        kills = make_kills_df([
            {"round_num": 1, "attacker_side": "ct", "attacker_steamid": 1.0,
             "attacker_name": "CT1", "victim_side": "t", "victim_steamid": 6.0, "victim_name": "T1", "tick": 100},
            {"round_num": 2, "attacker_side": "t", "attacker_steamid": 6.0,
             "attacker_name": "T1", "victim_side": "ct", "victim_steamid": 1.0, "victim_name": "CT1", "tick": 200},
        ])
        a_players, b_players = _identify_teams(kills)
        assert len(a_players) == 1
        assert len(b_players) == 1


class TestClassifyFirstKills:
    def test_a_gets_fk_and_wins_first_half(self):
        merged = pd.DataFrame([
            {"round_num": 1, "attacker_side": "ct", "victim_side": "t",
             "attacker_steamid": 1.0, "victim_steamid": 6.0, "winner": "ct"},
        ])
        result = _classify_first_kills(merged, A_PLAYERS, B_PLAYERS)
        assert result["team_a"]["first_kill_rounds"] == 1
        assert result["team_a"]["first_kill_wins"] == 1
        assert result["team_a"]["first_kill_win_rate"] == 1.0
        assert result["team_b"]["lost_first_rounds"] == 1
        assert result["team_b"]["lost_first_wins"] == 0

    def test_a_gets_fk_and_wins_second_half(self):
        merged = pd.DataFrame([
            {"round_num": 15, "attacker_side": "t", "victim_side": "ct",
             "attacker_steamid": 1.0, "victim_steamid": 6.0, "winner": "t"},
        ])
        result = _classify_first_kills(merged, A_PLAYERS, B_PLAYERS)
        assert result["team_a"]["first_kill_rounds"] == 1
        assert result["team_a"]["first_kill_wins"] == 1
        assert result["team_a"]["first_kill_win_rate"] == 1.0

    def test_a_loses_after_getting_fk(self):
        merged = pd.DataFrame([
            {"round_num": 1, "attacker_side": "ct", "victim_side": "t",
             "attacker_steamid": 1.0, "victim_steamid": 6.0, "winner": "t"},
        ])
        result = _classify_first_kills(merged, A_PLAYERS, B_PLAYERS)
        assert result["team_a"]["first_kill_rounds"] == 1
        assert result["team_a"]["first_kill_wins"] == 0
        assert result["team_a"]["first_kill_win_rate"] == 0.0

    def test_mirror_property(self):
        merged = pd.DataFrame([
            {"round_num": r, "attacker_side": "ct" if r % 2 == 1 else "t",
             "victim_side": "t" if r % 2 == 1 else "ct",
             "attacker_steamid": 1.0, "victim_steamid": 6.0,
             "winner": "ct" if r % 2 == 1 else "t"}
            for r in range(1, 13)
        ])
        result = _classify_first_kills(merged, A_PLAYERS, B_PLAYERS)
        total_rounds = len(merged)
        a_fk = result["team_a"]["first_kill_rounds"]
        b_fk = result["team_b"]["first_kill_rounds"]
        assert a_fk + b_fk == total_rounds
        assert result["team_a"]["lost_first_rounds"] == b_fk
        assert result["team_b"]["lost_first_rounds"] == a_fk

    def test_overtime_ot1_a_defending(self):
        merged = pd.DataFrame([
            {"round_num": 25, "attacker_side": "ct", "victim_side": "t",
             "attacker_steamid": 1.0, "victim_steamid": 6.0, "winner": "ct"},
        ])
        result = _classify_first_kills(merged, A_PLAYERS, B_PLAYERS)
        assert result["team_a"]["first_kill_rounds"] == 1
        assert result["team_a"]["first_kill_win_rate"] == 1.0

    def test_overtime_ot4_a_attacking(self):
        merged = pd.DataFrame([
            {"round_num": 28, "attacker_side": "t", "victim_side": "ct",
             "attacker_steamid": 1.0, "victim_steamid": 6.0, "winner": "t"},
        ])
        result = _classify_first_kills(merged, A_PLAYERS, B_PLAYERS)
        assert result["team_a"]["first_kill_rounds"] == 1
        assert result["team_a"]["first_kill_win_rate"] == 1.0

    def test_a_gets_fk_ot4_b_side(self):
        merged = pd.DataFrame([
            {"round_num": 28, "attacker_side": "t", "victim_side": "ct",
             "attacker_steamid": 1.0, "victim_steamid": 6.0, "winner": "t"},
        ])
        result = _classify_first_kills(merged, A_PLAYERS, B_PLAYERS)
        assert result["team_a"]["first_kill_rounds"] == 1
        assert result["team_a"]["first_kill_wins"] == 1


class TestAnalyzeIntegration:
    def test_full_pipeline_ct_wins_all(self):
        kills_rows = []
        rounds_rows = []
        for r in range(1, 13):
            if r % 2 == 1:
                kills_rows.append({
                    "round_num": r, "attacker_side": "ct",
                    "attacker_steamid": float(r % 5 + 1), "attacker_name": f"A{r%5+1}",
                    "victim_side": "t", "victim_steamid": float(r % 5 + 6),
                    "victim_name": f"B{r%5+1}", "tick": r * 100,
                })
            else:
                kills_rows.append({
                    "round_num": r, "attacker_side": "t",
                    "attacker_steamid": float(r % 5 + 6), "attacker_name": f"B{r%5+1}",
                    "victim_side": "ct", "victim_steamid": float(r % 5 + 1),
                    "victim_name": f"A{r%5+1}", "tick": r * 100,
                })
            rounds_rows.append({"round_num": r, "winner": "ct"})
        result = analyze({"kills": make_kills_df(kills_rows), "rounds": make_rounds_df(rounds_rows)})
        assert result["advantage_conversion"] is not None
        assert result["advantage_conversion"]["team_a"]["first_kill_win_rate"] == 1.0
        assert result["advantage_conversion"]["team_b"]["first_kill_win_rate"] == 0.0
        assert result["advantage_conversion"]["team_a"]["lost_first_win_rate"] == 1.0
        assert result["advantage_conversion"]["team_b"]["lost_first_win_rate"] == 0.0

    def test_missing_data_returns_error(self):
        assert analyze({})["error"] == "missing data"
        assert analyze({"kills": pd.DataFrame(), "rounds": pd.DataFrame()})["error"] == "missing data"

    def test_incomplete_team_returns_error(self):
        kills = make_kills_df([
            {"round_num": 1, "attacker_side": "ct", "attacker_steamid": 1.0,
             "attacker_name": "CT1", "victim_side": "t", "victim_steamid": 6.0, "victim_name": "T1", "tick": 100},
        ])
        rounds = make_rounds_df([{"round_num": 1, "winner": "ct"}])
        result = analyze({"kills": kills, "rounds": rounds})
        assert "error" in result
        assert "team identification failed" in result["error"]

    def test_zero_rate_returns_zero(self):
        kills_rows = []
        for r in range(1, 13):
            if r % 2 == 1:
                kills_rows.append({
                    "round_num": r, "attacker_side": "ct",
                    "attacker_steamid": float(r % 5 + 1), "attacker_name": f"A{r%5+1}",
                    "victim_side": "t", "victim_steamid": float(r % 5 + 6),
                    "victim_name": f"B{r%5+1}", "tick": r * 100,
                })
            else:
                kills_rows.append({
                    "round_num": r, "attacker_side": "t",
                    "attacker_steamid": float(r % 5 + 6), "attacker_name": f"B{r%5+1}",
                    "victim_side": "ct", "victim_steamid": float(r % 5 + 1),
                    "victim_name": f"A{r%5+1}", "tick": r * 100,
                })
        rounds_rows = [{"round_num": r, "winner": "ct"} for r in range(1, 13)]
        result = analyze({"kills": make_kills_df(kills_rows), "rounds": make_rounds_df(rounds_rows)})
        assert result["advantage_conversion"]["team_b"]["first_kill_rounds"] == 6
        assert result["advantage_conversion"]["team_b"]["first_kill_wins"] == 0
        assert result["advantage_conversion"]["team_b"]["first_kill_win_rate"] == 0.0

    def test_empty_merged_no_crash(self):
        merged = pd.DataFrame(columns=["round_num", "attacker_side", "victim_side",
                                       "attacker_steamid", "victim_steamid", "winner"])
        result = _classify_first_kills(merged, A_PLAYERS, B_PLAYERS)
        assert result["team_a"]["first_kill_rounds"] == 0
        assert result["team_b"]["first_kill_rounds"] == 0
        assert result["team_a"]["first_kill_win_rate"] is None
        assert result["team_b"]["first_kill_win_rate"] is None
