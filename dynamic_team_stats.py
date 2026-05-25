#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
dynamic_team_stats.py — 动态攻防特征计算引擎 V2
核心改进:
  1. 新增 calculate_from_records() — 直接从比赛记录列表计算攻防效率
  2. 保留原有的数据库查询函数作为备选
  3. 无论球队名是否在数据库中，只要提供了近期战绩就能工作
"""

import os
import sqlite3
import pandas as pd
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'football.db')
WEIGHTS = [1.0, 0.87, 0.76, 0.66, 0.57, 0.50, 0.43, 0.38, 0.33, 0.29]


def get_team_recent_matches(team_name, match_date, n=10):
    """从数据库查询球队近期比赛（原函数，保留）"""
    if not os.path.exists(DB_PATH):
        print(f"[dynamic_team_stats] WARNING: football.db not found at {DB_PATH}")
        return None

    conn = sqlite3.connect(DB_PATH)
    tables_df = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", conn)
    tables = tables_df['name'].tolist()

    all_matches = []
    for table in tables:
        try:
            query = f"""
                SELECT Date, HomeTeam, AwayTeam, FTHG, FTAG
                FROM [{table}]
                WHERE (HomeTeam = ? OR AwayTeam = ?)
                AND Date < ?
            """
            df = pd.read_sql(query, conn, params=(team_name, team_name, match_date))
            if not df.empty:
                df.columns = ['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG']
                all_matches.append(df)
        except Exception:
            continue
    conn.close()

    if not all_matches:
        return None

    combined = pd.concat(all_matches, ignore_index=True)
    combined['Date'] = combined['Date'].astype(str).str.replace('/', '-')
    combined['Date'] = pd.to_datetime(combined['Date'], dayfirst=True, errors='coerce')
    combined = combined.dropna(subset=['Date'])
    combined = combined.sort_values('Date', ascending=False).head(n)
    return combined


def calculate_efficiency(matches, team_name, venue='home'):
    """
    从比赛 DataFrame 计算攻防效率（保留原有逻辑）。
    """
    if venue == 'home':
        venue_matches = matches[matches['HomeTeam'] == team_name].copy()
    else:
        venue_matches = matches[matches['AwayTeam'] == team_name].copy()

    n = len(venue_matches)
    if n < 3:
        return 0.0, 0.0, 0.0, False

    venue_matches = venue_matches.sort_values('Date', ascending=False).head(10)
    n = min(len(venue_matches), 10)
    weights = WEIGHTS[:n]

    weighted_gf = 0.0
    weighted_ga = 0.0
    total_weight = sum(weights)

    for i, (_, row) in enumerate(venue_matches.iterrows()):
        w = weights[i]
        if venue == 'home':
            weighted_gf += float(row['FTHG']) * w
            weighted_ga += float(row['FTAG']) * w
        else:
            weighted_gf += float(row['FTAG']) * w
            weighted_ga += float(row['FTHG']) * w

    gf = weighted_gf / total_weight
    ga = weighted_ga / total_weight
    eff = gf / ga if ga > 0 else gf / 0.5

    return round(gf, 4), round(ga, 4), round(eff, 4), True


def calculate_from_records(records, venue='home'):
    """
    ★核心新增函数★
    直接从比赛记录列表计算攻防效率，完全不依赖球队名称。
    
    参数:
        records: list of dict, 每条记录格式:
                 {'date': '2026-05-16', 'goals_for': 4, 'goals_against': 1}
                 或 {'date': '2026-05-16', 'gf': 4, 'ga': 1}
        venue: 'home' 或 'away' (用于信息展示，不影响计算)
    
    返回:
        (gf, ga, eff, ok)
    """
    if not records or len(records) < 3:
        return 0.0, 0.0, 0.0, False

    # 统一字段名
    parsed = []
    for r in records:
        date_str = r.get('date', '')
        gf_val = r.get('goals_for', r.get('gf', 0))
        ga_val = r.get('goals_against', r.get('ga', 0))
        parsed.append({
            'date': pd.to_datetime(date_str, dayfirst=True, errors='coerce'),
            'gf': float(gf_val),
            'ga': float(ga_val)
        })

    # 转为 DataFrame 并排序
    df = pd.DataFrame(parsed)
    df = df.dropna(subset=['date'])
    df = df.sort_values('date', ascending=False).head(10)

    n = min(len(df), 10)
    weights = WEIGHTS[:n]

    weighted_gf = 0.0
    weighted_ga = 0.0
    total_weight = sum(weights)

    for i, (_, row) in enumerate(df.iterrows()):
        w = weights[i]
        weighted_gf += row['gf'] * w
        weighted_ga += row['ga'] * w

    gf = weighted_gf / total_weight
    ga = weighted_ga / total_weight
    eff = gf / ga if ga > 0 else gf / 0.5

    return round(gf, 4), round(ga, 4), round(eff, 4), True


def get_team_efficiency(team_name, match_date, venue='home'):
    """从数据库获取攻防效率（原函数，保留）"""
    matches = get_team_recent_matches(team_name, match_date, n=10)
    if matches is None or len(matches) < 3:
        return 0.0, 0.0, 0.0, False
    return calculate_efficiency(matches, team_name, venue)


if __name__ == '__main__':
    # 测试1：从数据库查询
    print("=== 测试1：从数据库查询 ===")
    gf, ga, eff, ok = get_team_efficiency("Aston Villa", "2026-05-21", venue='away')
    print(f"Aston Villa (away): GF={gf:.4f}, GA={ga:.4f}, EFF={eff:.4f}, OK={ok}")

    # 测试2：从手动记录计算
    print("\\n=== 测试2：从手动记录计算 ===")
    test_records = [
        {'date': '2026-05-10', 'gf': 2, 'ga': 2},
        {'date': '2026-05-04', 'gf': 1, 'ga': 2},
        {'date': '2026-04-25', 'gf': 0, 'ga': 1},
        {'date': '2026-04-12', 'gf': 3, 'ga': 0},
        {'date': '2026-04-10', 'gf': 3, 'ga': 1},
    ]
    gf, ga, eff, ok = calculate_from_records(test_records, venue='away')
    print(f"Manual team (away): GF={gf:.4f}, GA={ga:.4f}, EFF={eff:.4f}, OK={ok}")