# 07 · 图表规范（内联 SVG）

## 一、通用规范

- 内联 SVG，`viewBox="0 0 680 H"`，`width="100%"`，`role="img"` + `<title>`
- 绘图区：`x 70 → 640`，`y 60 → 300`（高度按内容调整，H = 最下元素 + 20）
- 字体：`Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif`，正文 12-14px，标题 15-16px
- 配色：主 #4F46E5 ｜ 健康/达标 #10B981 ｜ 警示 #F59E0B ｜ 危险 #EF4444 ｜ 网格 #E5E7EB
- **主题适配**：浅色主题文字 #1A1D23、背景透明；深色主题文字 #F3F4F6。**不要写死浅色背景矩形**
- **体重语义色**：下降 = 绿（#10B981），上升 = 红（#EF4444）。与股市相反，别搞反
- 必须有三件套：标题、坐标轴标签（含单位）、关键数据标注
- 网格线 0.5px，数据线 2px，圆点 r=3

---

## 二、体重趋势图（最常用）

### 数据处理规则

```
n = 记录条数
n < 3        → 不画图，只文字报数值 + 「数据太少，看不出趋势」
3 ≤ n < 7    → 画散点 + 均线，但均线标签写「N 日均线（数据不足 7 天）」
n ≥ 7        → 画散点 + 7 日移动平均
补记的日期按日期排序；同一天多条 → 取晨起值，若都非晨起则取平均并在图注说明
```

**7 日均线算法**：

```
按日期升序遍历，对第 i 天：
  window = 最近 7 个自然日内的记录
  window 内记录数 ≥ 3 → MA = 平均值；否则该点不画
```

**目标线与数据距离过远时**（实测踩坑）：若 |目标 − 数据中位| > 2 kg，按正常 y 轴范围画会把数据点压成一条窄带，趋势根本看不出。处理：**图内不画目标线**，y 轴范围只覆盖数据（上下留 0.5 kg 边距），目标值写进图注（如「目标 75.0，距当前 7.2 kg」）。目标距数据 ≤2 kg 时才画线。

### 完整模板（照此改写）

```svg
<svg viewBox="0 0 680 360" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>近 14 天体重趋势</title>
<text x="40" y="28" font-size="15" font-weight="600" fill="#1A1D23">近 14 天体重趋势</text>
<text x="40" y="46" font-size="12" fill="#6B7280">单位：kg ｜ 虚线为 7 日均线</text>

<!-- 网格与 Y 轴刻度：5 条 -->
<line x1="70" y1="60"  x2="640" y2="60"  stroke="#E5E7EB" stroke-width="0.5"/>
<line x1="70" y1="120" x2="640" y2="120" stroke="#E5E7EB" stroke-width="0.5"/>
<line x1="70" y1="180" x2="640" y2="180" stroke="#E5E7EB" stroke-width="0.5"/>
<line x1="70" y1="240" x2="640" y2="240" stroke="#E5E7EB" stroke-width="0.5"/>
<line x1="70" y1="300" x2="640" y2="300" stroke="#E5E7EB" stroke-width="0.5"/>
<text x="62" y="64"  text-anchor="end" font-size="11" fill="#6B7280">66</text>
<text x="62" y="124" text-anchor="end" font-size="11" fill="#6B7280">65.5</text>
<text x="62" y="184" text-anchor="end" font-size="11" fill="#6B7280">65</text>
<text x="62" y="244" text-anchor="end" font-size="11" fill="#6B7280">64.5</text>
<text x="62" y="304" text-anchor="end" font-size="11" fill="#6B7280">64</text>

<!-- 目标线 -->
<line x1="70" y1="270" x2="640" y2="270" stroke="#10B981" stroke-width="1" stroke-dasharray="6 4"/>
<text x="644" y="274" font-size="11" fill="#10B981">目标 64.0</text>

<!-- 7 日均线 -->
<polyline fill="none" stroke="#4F46E5" stroke-width="2" stroke-dasharray="5 3"
  points="90,150 130,158 170,166 210,172 250,178 290,186 330,192"/>

<!-- 散点 -->
<circle cx="90" cy="140" r="3" fill="#9CA3AF"/>
<circle cx="130" cy="162" r="3" fill="#9CA3AF"/>
<circle cx="170" cy="158" r="3" fill="#9CA3AF"/>
<circle cx="210" cy="180" r="3" fill="#9CA3AF"/>
<circle cx="250" cy="172" r="3" fill="#9CA3AF"/>
<circle cx="290" cy="196" r="3" fill="#9CA3AF"/>
<circle cx="330" cy="188" r="3" fill="#9CA3AF"/>

<!-- 首尾标注 -->
<text x="90" y="128" text-anchor="middle" font-size="11" fill="#1A1D23">65.6</text>
<text x="330" y="176" text-anchor="middle" font-size="11" fill="#1A1D23">64.7</text>

<!-- X 轴 -->
<line x1="70" y1="300" x2="640" y2="300" stroke="#9CA3AF" stroke-width="0.5"/>
<text x="90" y="320" text-anchor="middle" font-size="11" fill="#6B7280">11-01</text>
<text x="330" y="320" text-anchor="middle" font-size="11" fill="#6B7280">11-07</text>
<text x="640" y="320" text-anchor="end" font-size="11" fill="#6B7280">11-14</text>
<text x="40" y="344" font-size="11" fill="#6B7280">14 天变化 −0.9 kg（−1.4%）｜ 周均 −0.45 kg</text>
</svg>
```

**坐标映射公式**（自己算，别目测）：

```
x(i) = 90 + i × (550 / (n − 1))
y(v) = 300 − (v − vmin) / (vmax − vmin) × 240
vmin = min(值, 目标) − 0.3
vmax = max(值, 目标) + 0.3
```

---

## 三、BMI 分带图

```
分区填色（半透明，别用高饱和）：
< 18.5      偏瘦  #93C5FD
18.5–23.9   正常  #A7F3D0
24–27.9     超重  #FDE68A
≥ 28        肥胖  #FECACA
```
画法：横向四条色带 + 用户当前 BMI 的竖线/圆点 + 标注「当前 25.9（超重），距正常上限 2.0」。

---

## 四、营养结构环形图

```svg
<svg viewBox="0 0 680 260" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>本周三大营养素供能占比</title>
<circle cx="150" cy="140" r="70" fill="none" stroke="#E5E7EB" stroke-width="24"/>
<circle cx="150" cy="140" r="70" fill="none" stroke="#4F46E5" stroke-width="24"
  stroke-dasharray="176 264" transform="rotate(-90 150 140)"/>
<circle cx="150" cy="140" r="70" fill="none" stroke="#10B981" stroke-width="24"
  stroke-dasharray="132 308" stroke-dashoffset="-176" transform="rotate(-90 150 140)"/>
<circle cx="150" cy="140" r="70" fill="none" stroke="#F59E0B" stroke-width="24"
  stroke-dasharray="132 308" stroke-dashoffset="-308" transform="rotate(-90 150 140)"/>
<text x="150" y="134" text-anchor="middle" font-size="18" font-weight="600" fill="#1A1D23">40/30/30</text>
<text x="150" y="152" text-anchor="middle" font-size="11" fill="#6B7280">碳水/蛋白/脂肪</text>
</svg>
```

**dasharray 算法**：周长 `C = 2πr ≈ 439.8`（r=70）；段长 = `占比 × C`；第二段起 `stroke-dashoffset = -前几段长度之和`。

对比区文字（图右侧三行）逐项标「达标 / 偏高 / 偏低」：
- 碳水 45-65% ｜ 蛋白 15-25%（减脂可到 30%）｜ 脂肪 20-35%

---

## 五、训练容量柱状图

- 每周一根柱，柱高 = Σ(重量×组×次)
- 柱顶标数值；周增幅 >10% 用警示橙 #F59E0B
- 图下补一行「本周各部位组数：腿 12 ｜ 背 8 ｜ 胸 6 ｜ 肩 0 ｜ 核心 4」，标出 0 的部位

---

## 六、空状态（重要）

数据不足时**不要画假图**，用文字卡：

| 情况 | 输出 |
|---|---|
| 无记录 | 「还没有体重记录。从明天早上空腹称一次开始，我帮你画趋势。」 |
| 1-2 条 | 「目前只有 2 条记录（64.8 / 64.5）。至少 3 条才能看趋势，建议连续记录 3-7 天。」 |
| 缺某餐 | 日总量写「≥ 1450 kcal（午餐未记录）」 |
| 无训练 | 周报训练段写「本周无训练记录」，不填 0、不写"休息" |

---

## 七、周报文字结构

```
本周（11-08 ~ 11-14）
体重：64.8 → 64.2（−0.6 kg，−0.9%），7 日均线下降
饮食：记录 6/7 天，日均 1580 kcal（目标 1798），蛋白日均 98 g（目标 131 g，偏低）
训练：3 次，共 115 min，估算消耗 620 kcal
下周三点：
1. 蛋白补到 130 g（早加 2 个蛋 / 午加 100 g 鸡胸）
2. 周五那次有氧改到早上，晚上你更容易跳过
3. 体重看 7 日均线，别看单日
```

数字全部来自记录；缺的写"未记录"，**不许估算填空**。

§七 是**会话内**的文字周报。要生成可打印/可转发的文件版，走 `09-html-report.md`（同一套数据与配色，改成单文件 HTML）。

---

## 八、月度复盘

周报看执行，月报看**方向和阶段**。结构固定五段：

```
【本月小结】11-01 ~ 11-30

1 趋势
  体重 66.2 → 64.8（−1.4 kg，−2.1%）｜ 月均 65.4
  7 日均线整体下行 ｜ 最大单日波动 +1.2（11-18，聚餐后）
  腰围 86 → 84（若用户有记录；无记录就写"未记录"）

2 执行率
  饮食记录 24/30 天（80%）｜ 训练 11 次 / 计划 12 次（92%）
  平均每日摄入 1720 kcal（目标 1798）｜ 蛋白日均 112 g（目标 131，偏低）

3 阶段判断
  按 05 的冷启动分期：当前处于「个性化校准期」
  → 下月可以开始按 RPE 微调，不需要再补基础信息

4 判断结论（三选一，必须选一个）
  ✅ 有效且可持续：继续，微调蛋白
  ⚠️ 有效但不可持续（执行率 <60%）：降难度，不加量
  ❌ 无效（连续 4 周均线不动）：按 05 §九 平台期排查

5 下月一个重点（只给一个）
  蛋白补到 130 g —— 早加 2 个蛋，午加 100 g 鸡胸
```

**铁律**：
- 只给**一个**下月重点。给三条等于没给。
- 阶段判断必须给，这是月报和周报的唯一区别。
- 数据不足一个月（<15 天记录）→ 写「本月记录不足，先看周报」，不硬做月报。
