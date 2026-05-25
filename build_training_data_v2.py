#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
build_training_data_v2.py - 生成基于动态攻防特征的训练数据
版本: V2 (2026-05-21)
原理:
  遍历 football.db 中所有比赛，为每一场计算：
  - 30维赔率+盘口特征（从数据库原始字段提取）
  - 8维攻防效率（用 dynamic_team_stats.py 按比赛日期动态计算）
  输出: training_data_v2.pkl
"""

import os, sys, pickle, json
import sqlite3
import numpy as np
import pandas as pd
from datetime import datetime

# 导入动态攻防引擎
from dynamic_team_stats import get_team_efficiency

DB_PATH = 'football.db'
OUTPUT_PATH = 'training_data_v2.pkl'

POST_MATCH_MEDIANS = {
    'HS': 13, 'AS': 11, 'HST': 5, 'AST': 4,
    'HF': 12, 'AF': 12, 'HC': 5, 'AC': 4, 'HY': 2, 'AY': 2,
}

FEATURE_NAMES = [
    'B365H', 'B365D', 'B365A',
    'B365CH', 'B365CD', 'B365CA',
    'BWH', 'BWD', 'BWA',
    'BWCH', 'BWCD', 'BWCA',
    'AHh', 'AHCh',
    'B365AHH', 'B365AHA',
    'B365CAHH', 'B365CAHA',
    'B365>2.5', 'B365<2.5',
    'HS', 'AS', 'HST', 'AST',
    'HF', 'AF', 'HC', 'AC', 'HY', 'AY',
    'home_gf', 'home_ga',
    'away_gf', 'away_ga',
    'home_atk_eff', 'away_atk_eff',
    'exp_home_gd', 'exp_away_gd',
]


def extract_all_matches():
    """从 football.db 提取所有比赛记录"""
    conn = sqlite3.connect(DB_PATH)
    tables_df = pd.read_sql(
        "SELECT name FROM sqlite_master WHERE type='table'", conn
    )
    tables = tables_df['name'].tolist()

    all_matches = []
    for table in tables:
        try:
            query = f"""
                SELECT Date, HomeTeam, AwayTeam, FTHG, FTAG,
                       B365H, B365D, B365A,
                       B365CH, B365CD, B365CA,
                       BWH, BWD, BWA,
                       BWCH, BWCD, BWCA,
                       AHh, B365AHH, B365AHA,
                       AHCh, B365CAHH, B365CAHA,
                       [B365>2.5], [B365<2.5]
                FROM [{table}]
                WHERE B365H IS NOT NULL
            """
            df = pd.read_sql(query, conn)
            if not df.empty:
                df['source_table'] = table
                all_matches.append(df)
        except Exception:
            continue

    conn.close()

    if not all_matches:
        return None

    combined = pd.concat(all_matches, ignore_index=True)
    # 统一日期格式
    combined['Date'] = combined['Date'].astype(str).str.replace('/', '-')
    combined['Date'] = pd.to_datetime(combined['Date'], dayfirst=True, errors='coerce')
    combined = combined.dropna(subset=['Date'])

    # 填充缺失的赔率特征
    for col in ['B365CH', 'B365CD', 'B365CA']:
        base_col = col.replace('C', '')
        combined[col] = combined[col].fillna(combined[base_col])
    for col in ['BWH', 'BWD', 'BWA']:
        base_col = col.replace('BW', 'B365')
        combined[col] = combined[col].fillna(combined[base_col])
    for col in ['BWCH', 'BWCD', 'BWCA']:
        combined[col] = combined[col].fillna(combined[col.replace('C', '')])
    for col in ['AHCh']:
        combined[col] = combined[col].fillna(combined['AHh'])
    for col in ['B365CAHH', 'B365CAHA']:
        base_col = col.replace('C', '')
        combined[col] = combined[col].fillna(combined[base_col])
    for col in ['B365>2.5', 'B365<2.5']:
        combined[col] = combined[col].fillna(1.85 if '>' in col else 1.95)
    for col in ['B365AHH', 'B365AHA', 'B365CAHH', 'B365CAHA']:
        combined[col] = combined[col].fillna(0.90)

    # 推断缺失的 AHh
    mask = combined['AHh'].isna()
    if mask.any():
        diff = combined.loc[mask, 'B365A'] - combined.loc[mask, 'B365H']
        combined.loc[mask, 'AHh'] = diff.apply(
            lambda d: -1.5 if d > 2.0 else (-1.0 if d > 1.0 else (-0.75 if d > 0.5 else (-0.5 if d > 0.2 else (0.0 if d > -0.2 else (0.25 if d > -0.5 else (0.5 if d > -1.0 else 1.0))))))
        )
    if combined['AHCh'].isna().any():
        combined['AHCh'] = combined['AHCh'].fillna(combined['AHh'])

    print(f"[extract] {len(combined)} matches from {len(tables)} tables")
    return combined


def build_training_data():
    """主函数：生成训练数据"""
    print("[1/3] Extracting matches from football.db...")
    matches = extract_all_matches()
    if matches is None:
        print("[ERROR] No matches found")
        return

    print("[2/3] Computing dynamic attack/defense features...")
    features_list = []
    labels = []

    total = len(matches)
    for idx, (_, row) in enumerate(matches.iterrows()):
        if idx % 1000 == 0:
            print(f"  Processing {idx}/{total} ({idx*100/total:.0f}%)")

        match_date = row['Date'].strftime('%Y-%m-%d')
        home = row['HomeTeam']
        away = row['AwayTeam']

        # 构建赔率特征（前30维）
        feats = [
            row['B365H'], row['B365D'], row['B365A'],
            row['B365CH'], row['B365CD'], row['B365CA'],
            row['BWH'], row['BWD'], row['BWA'],
            row['BWCH'], row['BWCD'], row['BWCA'],
            row['AHh'], row['AHCh'],
            row['B365AHH'], row['B365AHA'],
            row['B365CAHH'], row['B365CAHA'],
            row['B365>2.5'], row['B365<2.5'],
        ]
        for fname in ['HS', 'AS', 'HST', 'AST', 'HF', 'AF', 'HC', 'AC', 'HY', 'AY']:
            feats.append(POST_MATCH_MEDIANS[fname])

        # 动态攻防特征（核心改进）
        home_gf, home_ga, home_eff, home_ok = get_team_efficiency(
            home, match_date, venue='home'
        )
        away_gf, away_ga, away_eff, away_ok = get_team_efficiency(
            away, match_date, venue='away'
        )

        atkdef_ok = home_ok and away_ok
        exp_home_gd = home_gf - away_ga if atkdef_ok else 0.0
        exp_away_gd = away_gf - home_ga if atkdef_ok else 0.0

        feats.extend([
            home_gf, home_ga,
            away_gf, away_ga,
            home_eff, away_eff,
            exp_home_gd, exp_away_gd,
        ])

        # 标签：主胜=0，平局=1，客胜=2
        if row['FTHG'] > row['FTAG']:
            label = 0
        elif row['FTHG'] == row['FTAG']:
            label = 1
        else:
            label = 2

        features_list.append(feats)
        labels.append(label)

    print("[3/3] Saving training data...")
    features_array = np.array(features_list, dtype=np.float32)
    labels_array = np.array(labels, dtype=np.int32)

    training_data = {
        'features': features_array,
        'labels': labels_array,
        'feature_names': FEATURE_NAMES,
        'num_samples': len(features_array),
        'label_distribution': {
            'home_win': int((labels_array == 0).sum()),
            'draw': int((labels_array == 1).sum()),
            'away_win': int((labels_array == 2).sum()),
        },
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }

    with open(OUTPUT_PATH, 'wb') as f:
        pickle.dump(training_data, f)

    print(f"\\n[完成] 训练数据已保存到 {OUTPUT_PATH}")
    print(f"  样本数: {training_data['num_samples']}")
    print(f"  标签分布: {training_data['label_distribution']}")


if __name__ == '__main__':
    build_training_data()