# 00 · 初始化模板

首次运行（数据目录不存在）时，按下面的内容建目录和文件。用 Write 工具逐个写入，不要用 Bash heredoc。

## 路径（两种模式，先定位再建）

| 模式 | `<DATA>` | 用于 |
|---|---|---|
| **桌面模式** | `C:/Users/<用户名>/.workbuddy/fitness-data/`（macOS/Linux 为 `~/.workbuddy/fitness-data/`） | 本机任务、手机连接电脑 |
| **便携模式** | `<工作区>/.workbuddy/fitness-data/` | 云电脑任务 / 沙箱 / 主目录不可写 |

判定顺序照 `SKILL.md` §1.1 执行：**有桌面档案就用桌面 → 有工作区档案就用工作区 → 都没有时看 `$HOME/.workbuddy` 下有没有 `projects` 或 `skills` 目录**。不确定主目录时先 `echo $HOME`。

便携模式建完要在第一次写入前说一句：「这次是临时档案，任务结束可能就没了，想留就说『导出快照』」。

下文用 `<DATA>` 代指最终选定的绝对路径。

## 创建顺序

1. 目录 `<DATA>/`
2. `user-profile.json`
3. `weight-log.json`
4. `diet-log.json`
5. `workout-log.json`

---

## user-profile.json

冷启动只填已知字段，其余保持 `null`。**不要填默认值冒充真实数据。**

```json
{
  "schema_version": 1,
  "created_at": "2026-11-15T11:40:00+08:00",
  "updated_at": "2026-11-15T11:40:00+08:00",
  "disclaimer_accepted": false,
  "demographics": {
    "age": null,
    "gender": null,
    "height_cm": null,
    "weight_kg": null,
    "waist_cm": null,
    "occupation_type": null
  },
  "physiology": {
    "fitness_level": null,
    "resting_hr": null,
    "body_fat_pct": null,
    "injuries": [],
    "chronic_conditions": [],
    "allergies": [],
    "diet_restrictions": []
  },
  "behavior": {
    "activity_level": null,
    "exercise_preferences": [],
    "equipment_available": ["无器械"],
    "preferred_time": null,
    "weekly_available_min": null,
    "recent_rpe": null
  },
  "psychology": {
    "goal": null,
    "target_weight_kg": null,
    "goal_deadline": null,
    "motivation_type": null,
    "risk_preference": "conservative"
  },
  "derived": {
    "bmi": null,
    "bmi_category": null,
    "bmr": null,
    "tdee": null,
    "daily_calorie_target": null,
    "protein_g": null,
    "fat_g": null,
    "carb_g": null,
    "hr_max": null,
    "hr_target_range": null
  },
  "meta": {
    "user_segment": null,
    "risk_level": null,
    "session_count": 1,
    "notes": ""
  },
  "reminder_settings": {
    "weight_reminder": null,
    "meal_reminders": { "breakfast": null, "lunch": null, "dinner": null }
  }
}
```

`derived` 是算出来的，不要手填。每次档案关键字段变化后整块重算。

---

## weight-log.json

```json
[]
```

追加一条：

```json
{
  "id": "w-20261115-1",
  "date": "2026-11-15",
  "time_of_day": "morning",
  "weight_kg": 64.8,
  "bmi": 22.7,
  "note": "",
  "created_at": "2026-11-15T07:12:00+08:00"
}
```

`id` 规则：`w-YYYYMMDD-序号`。同日多条序号递增。`time_of_day` 取值 `morning|noon|evening|unknown`。

---

## diet-log.json

一条记录 = 一餐（不是一天）。同一天多餐就是多条。

```json
[
  {
    "id": "d-20261115-2",
    "date": "2026-11-15",
    "meal_type": "lunch",
    "items": [
      {
        "name": "米饭",
        "amount_g": 200,
        "state": "熟",
        "kcal": 232,
        "protein_g": 5.2,
        "carb_g": 51.6,
        "fat_g": 0.6,
        "estimated": true
      }
    ],
    "total": { "kcal": 232, "protein_g": 5.2, "carb_g": 51.6, "fat_g": 0.6 },
    "incomplete": false,
    "created_at": "2026-11-15T12:30:00+08:00"
  }
]
```

`incomplete`：这一餐只记了一部分时设 `true`，统计时要标注「≥」。

---

## workout-log.json

```json
[
  {
    "id": "k-20261115-1",
    "date": "2026-11-15",
    "workout_type": "strength",
    "duration_min": 45,
    "exercises": [
      { "name": "高脚杯深蹲", "sets": 4, "reps": 12, "weight_kg": 12, "rpe": 13 }
    ],
    "volume": 576,
    "estimated_kcal": 250,
    "overall_rpe": 13,
    "notes": "",
    "created_at": "2026-11-15T20:10:00+08:00"
  }
]
```

`workout_type` 取值 `strength|cardio|flexibility|hiit|mixed`。
`volume` = Σ(重量×组×次)，自重动作重量记 0，容量按 0 计但要记组次。
`estimated_kcal` 估算时标 `estimated: true` 另加字段。

---

## 重建与修复

- 文件缺失 → 按上面的空模板重建，不报错，一句话告知用户
- JSON 解析失败 → 重命名为 `<name>.corrupt-YYYYMMDD.json` → 按空模板重建 → 告知用户哪部分数据需重录
- 版本号小于当前（1）→ 补缺失字段默认值，保留旧字段，`schema_version` 升到 1

---

## 导出与清空

`<DATA>/export/` 是唯一的导出目录，两种导出都落这里：

| 用户要 | 产物 | 依据 |
|---|---|---|
| 「导出我的数据」「记录给我一份」 | `export/YYYYMMDD-export.md` 或 `.csv`（原始表） | 本节 |
| 「导出报告」「做成 HTML」「给教练看」 | `export/report-YYYYMMDD-HHMM.html`（带图表的成品） | `09-html-report.md` |
| 「导出快照」「换设备」「存一份」 | `export/snapshot-YYYYMMDD-HHMM.json`（可导入的备份） | `10-portable-sync.md` |

### 导出原始数据

用户说「导出我的数据」「把记录给我一份」时，生成 Markdown 表格落到 `<DATA>/export/YYYYMMDD-export.md`：

```
# 健身数据导出 2026-11-15

## 档案
| 项目 | 值 |
| 身高 | 178 cm |
...

## 体重记录（32 条）
| 日期 | 时段 | 体重 | BMI | 备注 |
|---|---|---|---|---|

## 饮食记录（58 条）
| 日期 | 餐次 | 食物 | 克重 | 热量 |
|---|---|---|---|---|

## 训练记录（12 条）
| 日期 | 类型 | 时长 | 动作 | 容量 | RPE |
|---|---|---|---|---|---|
```

要 CSV 就导出 `.csv`（逗号分隔，UTF-8）。导完告诉用户文件路径。

### 清空

**必须先备份 + 二次确认**，两步都不能省：

```
1. 即将清空前，自动建备份：<DATA>/backup-YYYYMMDD-HHMM/
   把 4 个 json 原样复制进去
2. 明确列出要删什么、多少条：「体重 32 条、饮食 58 条、训练 12 条，全部清空」
3. 等用户第二次确认（「确认清空」字样）
4. 按空模板重写文件，保留 user-profile 的档案字段
5. 告知备份位置和恢复方法
```

**只清记录不清档案**，除非用户明确说「连档案一起重置」。清空后不重问全部问题——档案还在。

用户说「恢复上次备份」→ 从最近的 `backup-*` 目录复制回来，先备份当前状态再覆盖。
