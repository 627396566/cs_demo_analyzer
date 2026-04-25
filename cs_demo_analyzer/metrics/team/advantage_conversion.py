"""
人数优劣势转化指标

计算拿首杀后（5v4）与被首杀后（4v5）的回合胜率，
反映队伍扩大优势与残局韧性。
"""

import pandas as pd


def _is_a_attacking(round_num: int) -> bool:
    """
    判断 A 队在指定回合是否处于进攻方（T 方）。

    换边规律（FaceIT MR12）：
      常规前半（1-12）：A 队打 CT -> 防守
      常规后半（13-24）：A 队打 T  -> 进攻
      加时（> 24）：每 3 回合换边，起始为开局阵营
        x = (round_num - 1) % 6
        x < 3  -> A 队打 CT -> 防守
        x >= 3 -> A 队打 T  -> 进攻
    """
    if round_num <= 12:
        return False
    if round_num <= 24:
        return True
    return (round_num - 1) % 6 >= 3


def _to_sid_key(val) -> str | None:
    """
    将 steamid 转为字符串 key，规避 float64 精度丢失问题。
    Polars uint64 转 pandas float64 后大数值会损失精度，
    用字符串表示精确对应原始值。
    """
    if val is None:
        return None
    try:
        return str(int(float(val)))
    except (TypeError, ValueError):
        return None


def _identify_teams(kills_df: pd.DataFrame) -> tuple[dict, dict]:
    """
    从前 12 回合识别两队成员及玩家昵称。
    返回 (team_a_players, team_b_players)。

    team_a_players / team_b_players 为 dict，格式：{sid_key: nickname}
    sid_key 是 str(int(steamid))，确保跨列精确匹配。

    awpy 列名：attacker_side / victim_side（小写 'ct' / 't'）。
    """
    first_half = kills_df[kills_df["round_num"] <= 12].copy()

    # 转为字符串 key 列，避免 float64 精度丢失
    first_half["_attacker_sid"] = first_half["attacker_steamid"].apply(_to_sid_key)
    first_half["_victim_sid"] = first_half["victim_steamid"].apply(_to_sid_key)

    ct_df = first_half[first_half["attacker_side"] == "ct"]
    t_df = first_half[first_half["attacker_side"] == "t"]

    a_sids = set(ct_df["_attacker_sid"].dropna().unique())
    b_sids = set(t_df["_attacker_sid"].dropna().unique())

    def build_name_map(df: pd.DataFrame, sids: set) -> dict:
        name_map = {}
        for sid in sids:
            row = df[df["_attacker_sid"] == sid]
            if not row.empty:
                name_map[sid] = row.iloc[0]["attacker_name"]
            else:
                row = df[df["_victim_sid"] == sid]
                if not row.empty:
                    name_map[sid] = row.iloc[0]["victim_name"]
        return name_map

    team_a_players = build_name_map(first_half, a_sids)
    team_b_players = build_name_map(first_half, b_sids)

    return team_a_players, team_b_players


def _classify_first_kills(
    merged: pd.DataFrame,
    team_a_players: dict,
    team_b_players: dict,
) -> dict:
    """
    给定首杀行 + 回合胜者，按 A/B 队归类首杀和被首杀数据。

    核心逻辑：
      - 通过 sid_key（字符串）判断是 A 队还是 B 队的人。
      - 胜负判定：winner == attacker_side（首杀方赢 = 击杀方所在阵营获胜）。

    返回的 first_kill_by_round 列表中，每条记录包含：
      round_num, attacker_name, attacker_team, won
    """
    def rate(wins: int, total: int) -> float | None:
        return round(wins / total, 4) if total > 0 else None

    def build_players(name_map: dict) -> list:
        return [{"steamid": sid, "name": name} for sid, name in name_map.items()]

    rows = []
    first_kill_by_round = []
    for _, row in merged.iterrows():
        winner = row["winner"]
        attacker_sid = _to_sid_key(row["attacker_steamid"])
        victim_sid = _to_sid_key(row["victim_steamid"])
        attacker_name = row.get("attacker_name", "")

        if attacker_sid in team_a_players:
            team = "a"
            won = bool(winner == row["attacker_side"])
            rows.append(("a_fk", won))
        elif attacker_sid in team_b_players:
            team = "b"
            won = bool(winner == row["attacker_side"])
            rows.append(("b_fk", won))
        else:
            team = "unknown"
            won = bool(winner == row["attacker_side"])

        if victim_sid in team_a_players:
            rows.append(("a_lost", winner == row["victim_side"]))
        elif victim_sid in team_b_players:
            rows.append(("b_lost", winner == row["victim_side"]))

        first_kill_by_round.append({
            "round_num": int(row["round_num"]),
            "attacker_name": attacker_name,
            "attacker_team": team,
            "won": won,
        })

    default = {
        "first_kill_rounds": 0, "first_kill_wins": 0,
        "first_kill_win_rate": None, "lost_first_rounds": 0,
        "lost_first_wins": 0, "lost_first_win_rate": None,
    }
    if not rows:
        return {
            "team_a": {**default, "players": build_players(team_a_players)},
            "team_b": {**default, "players": build_players(team_b_players)},
            "first_kill_by_round": first_kill_by_round,
        }

    df = pd.DataFrame(rows, columns=["key", "won"])
    agg = df.groupby("key")["won"].agg(["sum", "count"]).astype(int)
    agg.columns = ["wins", "total"]

    def safe(key):
        if key in agg.index:
            return int(agg.loc[key, "wins"]), int(agg.loc[key, "total"])
        return 0, 0

    a_fk_wins, a_fk_total = safe("a_fk")
    b_fk_wins, b_fk_total = safe("b_fk")
    a_lost_wins, a_lost_total = safe("a_lost")
    b_lost_wins, b_lost_total = safe("b_lost")

    return {
        "team_a": {
            "first_kill_rounds": a_fk_total,
            "first_kill_wins": a_fk_wins,
            "first_kill_win_rate": rate(a_fk_wins, a_fk_total),
            "lost_first_rounds": a_lost_total,
            "lost_first_wins": a_lost_wins,
            "lost_first_win_rate": rate(a_lost_wins, a_lost_total),
            "players": build_players(team_a_players),
        },
        "team_b": {
            "first_kill_rounds": b_fk_total,
            "first_kill_wins": b_fk_wins,
            "first_kill_win_rate": rate(b_fk_wins, b_fk_total),
            "lost_first_rounds": b_lost_total,
            "lost_first_wins": b_lost_wins,
            "lost_first_win_rate": rate(b_lost_wins, b_lost_total),
            "players": build_players(team_b_players),
        },
        "first_kill_by_round": first_kill_by_round,
    }


def analyze(parsed_data: dict) -> dict:
    result = {"advantage_conversion": None}

    try:
        rounds_df = parsed_data.get("rounds")
        kills_df = parsed_data.get("kills")

        if rounds_df is None or rounds_df.empty or kills_df is None or kills_df.empty:
            result["error"] = "missing data"
            return result

        team_a_players, team_b_players = _identify_teams(kills_df)

        if len(team_a_players) != 5 or len(team_b_players) != 5:
            result["error"] = f"team identification failed: A={len(team_a_players)}, B={len(team_b_players)} (expected 5 each)"
            return result

        first_kills = kills_df.loc[
            kills_df.groupby("round_num")["tick"].idxmin()
        ]
        merged = first_kills.merge(
            rounds_df[["round_num", "winner"]],
            on="round_num",
            how="inner"
        )

        result["advantage_conversion"] = _classify_first_kills(
            merged, team_a_players, team_b_players
        )

    except Exception as e:
        result["error"] = str(e)

    return result
