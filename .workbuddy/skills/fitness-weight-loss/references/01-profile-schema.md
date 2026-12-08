# 01 · 用户档案字段说明与采集规则

## 一、字段表

### demographics

| 字段 | 类型 | 取值 | 必填 | 用途 |
|---|---|---|---|---|
| age | int | 10-100 | 是（算 BMR 必需） | BMR、HRmax、年龄适配 |
| gender | enum | `male` / `female` | 是 | BMR 公式、方案差异 |
| height_cm | number | 120-220 | 是 | BMI、BMR、理想体重 |
| weight_kg | number | 30-250 | 是 | 全部计算 |
| waist_cm | number | 50-200 | 否，但强烈建议 | 中心性肥胖判定 |
| occupation_type | enum | `sedentary` / `physical` / `flexible` | 否 | 活动系数校正 |

### physiology

| 字段 | 类型 | 取值 | 用途 |
|---|---|---|---|
| fitness_level | enum | `beginner` / `intermediate` / `advanced` | 方案难度、起始量 |
| resting_hr | int | 40-100 | 靶心率精确计算 |
| body_fat_pct | number | 3-60 | 可选；仅记录，不用于方案决策 |
| injuries | string[] | 自由文本，如 `["左膝半月板损伤"]` | 动作过滤 |
| chronic_conditions | string[] | 如 `["高血压"]` | 安全分级 |
| allergies | string[] | 如 `["花生"]` | 食谱过滤 |
| diet_restrictions | string[] | 如 `["不吃牛羊","乳糖不耐"]` | 食谱过滤 |

### behavior

| 字段 | 类型 | 取值 | 用途 |
|---|---|---|---|
| activity_level | enum | `sedentary` `light` `moderate` `high` `very_high` | TDEE 系数 |
| exercise_preferences | string[] | 跑步/力量/游泳/瑜伽/球类 | 方案排序 |
| equipment_available | string[] | 无器械/哑铃/弹力带/杠铃/健身房 | 动作过滤（硬约束） |
| preferred_time | enum | `morning` `noon` `evening` | 计划安排 |
| weekly_available_min | int | 分钟/周 | 时间过滤 |
| recent_rpe | number | 6-20 | 动态调整 |

### psychology

| 字段 | 类型 | 取值 | 用途 |
|---|---|---|---|
| goal | enum | `fat_loss` `muscle_gain` `shaping` `fitness` `maintain` | 路由 |
| target_weight_kg | number | — | 达期估算、目标线 |
| goal_deadline | string | `3months` `6months` `1year` | 现实性校验 |
| motivation_type | enum | `intrinsic` / `extrinsic` | 话术风格 |
| risk_preference | enum | `conservative` / `aggressive` | 保守档就压速度 |

---

## 二、采集优先级（缺字段时按序补，每次最多问 2-3 个）

| 优先级 | 字段 | 什么时候问 |
|---|---|---|
| P0 | goal、height_cm、weight_kg、fitness_level | 冷启动三问，必问 |
| P1 | age、gender | 要算热量时必须问（「算热量要年龄和性别，方便说吗」） |
| P2 | injuries、chronic_conditions | 第一次出训练方案前问（「有没有膝盖腰肩的旧伤？」） |
| P3 | equipment_available、weekly_available_min | 出具体计划前 |
| P4 | waist_cm、body_fat_pct、resting_hr | 有机会顺手问，不专门开问 |
| P5 | exercise_preferences、preferred_time、diet_restrictions | 第二轮之后 |

**补采话术原则**：顺手问一句、给「不答也能继续」的出口、绝不一次抛 5 个问题。

> 反例：请提供你的年龄、性别、身高、体重、体脂率、腰围、伤病、器械、每周时长、饮食禁忌。
> 正例：要算你每天该吃多少，还得知道年龄和性别，方便说吗？（其他信息以后用到再问）

### 2.1 一次性建档清单（用户主动一次填完时给这份）

用户说「我想一次填完」或一下子报了一大串信息时，把下面 12 项一次列给他，**允许用一段自然语言回答**：

```
1 年龄  2 性别  3 身高  4 体重  5 腰围（可选）
6 目标（减脂/增肌/塑形/提升体能）
7 目标体重（可选）  8 运动水平（不运动/偶尔/规律）
9 每周能练几次、每次多久
10 有什么器械（无/哑铃/弹力带/杠铃/健身房）
11 有没有旧伤或慢性病  12 忌口或过敏
```

解析规则：
- 从一段话里抽字段，**不要求用户按顺序或按格式回答**
- 只补问实在缺的 1-2 项，**已答过的绝不重复核对**
- 数字与单位混写要容错：「一米七五」「130 斤」「三天/周」
- 全部落盘后回显一份「已记录」摘要，让用户能一眼看出哪里填错了

---

## 三、写入规则

1. **只改变化字段**，其余原样保留，不整块重建
2. 每次写入更新 `updated_at`
3. 关键字段（height/weight/age/gender/goal/fitness_level/activity_level）变化后，**必须重算 `derived` 整块**
4. 未知写 `null`，不写 `0`、不写 `""`
5. 数组字段用追加语义，去重
6. `session_count` 每次会话 +1
7. `disclaimer_accepted` 只在用户明确表示了解后设 `true`，之后不再重复声明

---

## 四、派生值重算清单

档案变化后按顺序重算：

```
bmi = weight_kg / (height_cm/100)^2
bmi_category = 中国标准
bmr = Mifflin-St Jeor（见 02）
tdee = bmr × 活动系数
daily_calorie_target = 按目标调整 + 四道约束（见 02 §4.2）
protein_g / fat_g / carb_g = 按目标与体重分配
hr_max = 220 - age（有实测优先）
hr_target_range = [(hr_max-rhr)×0.40+rhr, (hr_max-rhr)×0.60+rhr]
risk_level = 按 06 分级
user_segment = 按 05 §5 匹配
```

`resting_hr` 为空时，`hr_target_range` 写 `null`，强度改用 RPE 表达。

---

## 五、提醒设置

只能写配置，**不能承诺主动推送**。用户要提醒时这样答：

> 提醒我这边推不了（我不能主动发消息）。两个办法：手机闹钟设 7:00；或者让我帮你在这个工作区配一个定时任务，到点自动跑一次。

`reminder_settings` 只是记录用户偏好，供用户自己设置时参考，不是技能的执行依据。
