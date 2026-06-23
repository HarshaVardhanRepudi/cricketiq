"""
Core analysis functions for CricketIQ.
All logic derived from IPL 2024 ball-by-ball data.
"""

import pandas as pd
import numpy as np
from typing import Optional


def get_all_players(df: pd.DataFrame) -> list:
    counts = df.groupby('batsmanName').size()
    return sorted(counts[counts >= 30].index.tolist())


def get_all_bowlers(df: pd.DataFrame) -> list:
    counts = df.groupby('bowlerName').size()
    return sorted(counts[counts >= 20].index.tolist())


def get_all_phases() -> list:
    return ["Powerplay", "Middle", "Death"]


def get_player_flaw_profile(
    df: pd.DataFrame,
    player: str,
    phase: Optional[str] = None,
    min_balls: int = 10,
) -> Optional[dict]:
    player_df = df[df['batsmanName'] == player].copy()
    if phase:
        player_df = player_df[player_df['phase'] == phase]
    if len(player_df) < min_balls:
        return None
    return {
        "total_balls":    len(player_df),
        "avg_flaw_score": round(player_df['flaw_score'].mean(), 4),
        "weakness_pct":   round(player_df['text_weakness'].mean() * 100, 2),
        "dot_pct":        round(player_df['is_dot'].mean() * 100, 2),
        "boundary_pct":   round(player_df['is_boundary'].mean() * 100, 2),
        "wickets":        int(player_df['is_wicket'].sum()),
        "total_runs":     int(player_df['batsmanRuns'].sum()),
    }


def get_phase_breakdown(df: pd.DataFrame, player: str) -> Optional[pd.DataFrame]:
    player_df = df[df['batsmanName'] == player]
    if player_df.empty:
        return None
    result = (
        player_df.groupby('phase')
        .agg(
            avg_flaw_score=('flaw_score', 'mean'),
            balls=('flaw_score', 'count'),
            wickets=('is_wicket', 'sum'),
            weakness_pct=('text_weakness', 'mean'),
        )
        .reset_index()
    )
    result['avg_flaw_score'] = result['avg_flaw_score'].round(4)
    result['weakness_pct']   = (result['weakness_pct'] * 100).round(2)
    order = {"Powerplay": 0, "Middle": 1, "Death": 2}
    result['_order'] = result['phase'].map(order)
    return result.sort_values('_order').drop('_order', axis=1).reset_index(drop=True)


def get_bowler_matchup(
    df: pd.DataFrame,
    player: str,
    min_balls: int = 5,
) -> Optional[pd.DataFrame]:
    player_df = df[df['batsmanName'] == player]
    if player_df.empty:
        return None
    result = (
        player_df.groupby('bowlerName')
        .agg(
            balls=('flaw_score', 'count'),
            avg_flaw_score=('flaw_score', 'mean'),
            wickets=('is_wicket', 'sum'),
            dot_pct=('is_dot', 'mean'),
            weakness_pct=('text_weakness', 'mean'),
        )
        .reset_index()
    )
    result = result[result['balls'] >= min_balls].copy()
    result['avg_flaw_score'] = result['avg_flaw_score'].round(4)
    result['dot_pct']        = (result['dot_pct'] * 100).round(2)
    result['weakness_pct']   = (result['weakness_pct'] * 100).round(2)
    return result.sort_values('avg_flaw_score', ascending=False).reset_index(drop=True)


def get_top_weakness_examples(
    df: pd.DataFrame,
    player: str,
    phase: Optional[str] = None,
    n: int = 8,
) -> list:
    player_df = df[(df['batsmanName'] == player) & (df['text_weakness'] == 1)].copy()
    if phase:
        player_df = player_df[player_df['phase'] == phase]
    player_df = player_df.sort_values('flaw_score', ascending=False).head(n)
    results = []
    for _, row in player_df.iterrows():
        comment = str(row.get('full_comment', '')).strip()
        if comment and len(comment) > 20:
            results.append({
                "over":       row['over'],
                "phase":      row['phase'],
                "bowler":     row['bowlerName'],
                "comment":    comment[:250],
                "flaw_score": row['flaw_score'],
            })
    return results
