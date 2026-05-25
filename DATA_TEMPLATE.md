# 足球比赛预测 - 实时数据输入模板 V2.0

## 比赛基本信息（必填）

```yaml
match: "主队名 vs 客队名"
date: "YYYY-MM-DD"

# ═══ 新增：联赛/杯赛信息 ═══
league:
  name: "English Premier League"   # 联赛名称
  type: "league"                  # league(联赛) 或 cup(杯赛)

cup:                                # 如果是杯赛，填写此项
  name: "UEFA Champions League"
  stage: "Group Stage" | "Round of 16" | "Quarter Final" | "Semi Final" | "Final"

weather:
  temperature: 15        # 摄氏度
  weather_condition: "normal"  # normal/rain/snow/storm/hot/cold
```

---

## 双方近10场数据（必填，按主客角色填写）

### 主队近10场（主队填主场数据）
```yaml
home_recent:
  # 近10场综合战绩
  wins: X          # 赢了几场
  draws: X         # 平了几场  
  losses: X        # 输了几场
  total_goals_for: X    # 10场总进球
  total_goals_against: X # 10场总失球
  total_shots: X         # 10场总射门
  total_shots_target: X  # 10场总射正
  total_corners: X       # 10场总角球
  total_fouls: X         # 10场总犯规
  total_opponent_shots: X # 10场对手总射门
  
  # ═══ 新增：零封/双方进球/大球率 ═══
  clean_sheets: X        # 零封场次（近10场）
  both_score: X          # 双方进球场次（近10场）
  over_2_5: X          # 大2.5球场次（近10场）
  
  # 近10场主场战绩（主队必填）
  home_wins: X
  home_draws: X  
  home_losses: X
  home_goals_for: X      # 主场总进球
  home_goals_against: X   # 主场总失球
  home_shots: X           # 主场总射门
  home_shots_target: X    # 主场总射正
  home_opponent_shots: X  # 主场对手总射门
  home_corners: X
  home_fouls: X
  home_clean_sheets: X    # 主场零封场次
  home_both_score: X      # 主场双方进球场次
  
  # 近10场客场战绩（主队填，供计算主场龙虫指数）
  away_wins: X
  away_draws: X
  away_losses: X
  away_goals_for: X
  away_goals_against: X
  away_shots: X
  away_shots_target: X
  away_opponent_shots: X
  away_clean_sheets: X
```

### 客队近10场（客队填客场数据）
```yaml
away_recent:
  # 近10场综合战绩（同上结构）
  wins: X
  draws: X
  losses: X
  total_goals_for: X
  total_goals_against: X
  total_shots: X
  total_shots_target: X
  total_corners: X
  total_fouls: X
  total_opponent_shots: X
  clean_sheets: X
  both_score: X
  over_2_5: X
  
  # 近10场客场战绩（客队必填）
  away_wins: X
  away_draws: X
  away_losses: X
  away_goals_for: X
  away_goals_against: X
  away_shots: X
  away_shots_target: X
  away_opponent_shots: X
  away_corners: X
  away_fouls: X
  away_clean_sheets: X
  away_both_score: X
  
  # 近10场主场战绩（客队填，供计算客场龙虫指数）
  home_wins: X
  home_draws: X
  home_losses: X
  home_goals_for: X
  home_goals_against: X
  home_shots: X
  home_shots_target: X
  home_opponent_shots: X
  home_clean_sheets: X
```

---

## 双方全季数据（必填）

```yaml
home_season:
  games_played: X
  wins: X
  draws: X
  losses: X
  goals_for: X
  goals_against: X
  home_wins: X       # 主场胜场
  home_games: X       # 主场总场次
  away_wins: X        # 客场胜场
  away_games: X       # 客场总场次

away_season:
  games_played: X
  wins: X
  draws: X
  losses: X
  goals_for: X
  goals_against: X
  home_wins: X
  home_games: X
  away_wins: X
  away_games: X
```

---

## 交锋历史（必填，近2赛季）

```yaml
h2h:
  games: X           # 近2赛季交锋场数
  home_wins: X       # 主队胜场（作为主队时）
  draws: X
  away_wins: X       # 客队胜场（作为客队时）
  goals_for: X       # 主队总进球
  goals_against: X   # 主队总失球
```

---

## 战意（必填）

```yaml
home_motivation:
  rest_days: X           # 休息天数
  games_last_14days: X   # 近14天比赛场数
  season_phase: X         # 赛季阶段（1-争冠 2-欧战 3-中游 4-保级）
  recent_points_trend: X  # 近期积分趋势（-3 to +3）

away_motivation:
  rest_days: X
  games_last_14days: X
  season_phase: X
  recent_points_trend: X
```

---

## 赔率（必填）

```yaml
odds:
  initial_home: X.X    # 初始主胜赔率
  initial_draw: X.X    # 初始平局赔率
  initial_away: X.X    # 初始客胜赔率
  closing_home: X.X    # 即时主胜赔率（收盘）
  closing_draw: X.X    # 即时平局赔率
  closing_away: X.X    # 即时客胜赔率
```

---

## Elo评分（选填，默认1500）

```yaml
home_elo: 1721
away_elo: 1725
```

---

## 天气（选填）

```yaml
weather:
  temperature: 15        # 摄氏度
  weather_condition: "normal"  # normal/rain/snow/storm/hot/cold
```

---

## 联赛/杯赛（选填，影响赔率修正）

```yaml
league:
  name: "English Premier League"
  type: "league"   # league 或 cup

cup:
  name: ""          # 如果是杯赛，填写杯赛名称
  stage: ""         # Group Stage / KO Stage / Final
```

---

## 数据完整性检查清单

预测前请确认：
- [ ] `home_recent` 所有字段已填写（含新增 `clean_sheets`/`both_score`/`over_2_5`）
- [ ] `away_recent` 所有字段已填写（含新增）
- [ ] `home_season` / `away_season` 已填写
- [ ] `h2h` 已填写（近2赛季数据）
- [ ] `home_motivation` / `away_motivation` 已填写
- [ ] `odds` 已填写（初始 + 即时）
- [ ] `league` / `cup` 已填写（新增）
- [ ] `weather` 已填写（新增）

---

*模板版本: V2.0（新增天气/联赛/杯赛/零封/大球率支持）*
