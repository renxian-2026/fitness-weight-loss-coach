# 09 · HTML 报告导出

把一段聊天变成**一份能存、能打印、能发出去的文件**。这是本技能唯一的「交付物」，不是聊天的补充。

---

## 一、什么时候用

| 用户说 | 做 |
|---|---|
| 「导出报告」「生成 HTML」「做成报告」「发我一份」「给教练看」「打印出来」 | 出报告，见 §三流程 |
| 「导出我的数据」 | 不出报告，走 `00-init-templates.md` §导出（markdown/csv 原始表） |
| 「这周怎么样」 | 先文字周报（≤400 字），末尾问一句「要一份可打印的报告吗？」**不要自动生成** |

**不要自动出报告**：每次对话都生成 HTML 会让目录里堆满文件，也会拖慢回答。只在用户明确要文件时做。

---

## 二、硬性规则（七条，逐条可验证）

1. **单文件自包含**：CSS 内联在 `<style>`，图表内联 SVG，**禁止** `<link>`、`<script src>`、CDN 字体、外链图片。断网、发给别人、三年后打开都必须正常显示。
2. **数字只能来自 `<DATA>` 下的四个 JSON**。缺的写「未记录」，**不许估算填空**，不许为了让表格好看编一个数。
3. **所有占位符必须被替换**。写完用 `grep -c '{{' 文件路径` 验，结果必须是 `0`。
4. **用户文本必须转义**：备注、食物名、动作名里的 `<` `>` `&` `"` 换成 `&lt;` `&gt;` `&amp;` `&quot;`，否则会把页面结构冲烂。
5. **打印优先**：A4 纵向，`@media print` 下去掉阴影/背景色/圆角，章节 `break-inside: avoid`。用户按 Ctrl+P 应直接得到干净的 PDF。
6. **图表复用 `07-charts.md`**：同一套配色与坐标公式，但报告是**浅色底**（打印需求），文字用 `#111827`，不要跟随 IDE 深色主题。
7. **不写营销话术**：不出现「恭喜」「太棒了」「坚持就是胜利」。判断段只能三选一（有效 / 有效但不可持续 / 无效）。

---

## 三、生成流程（五步）

```
1. 读 → 四个 JSON 全读（user-profile / weight-log / diet-log / workout-log）
2. 定范围
   周报  ：本周一 ~ 今天（或用户指定周）
   月报  ：本月 1 日 ~ 今天，且记录 ≥15 天，否则降级为周报并说明
   方案书：无时间范围，改为「方案 + 当前基线」
3. 算 → 按 02-calculators.md 统计区间数据（体重起止/7日均线/日均摄入/蛋白日均/训练次数与容量）
   一次算完写进内存，后面只引用，不重算第二遍
4. 画 → 按 07-charts.md 生成 3 段 SVG（体重趋势 / BMI 分带 / 训练容量），营养用环形
   数据不足的图 → 换成 §六 的空状态卡，不留空白框
5. 写 → 复制 §五模板 → 替换 {{}} → 替换 <!--CHART:*--> 与 <!--ROWS:*--> → Write 落盘
   落盘后跑自检（§七），再告诉用户文件路径
```

**输出路径**

```
<DATA>/export/report-YYYYMMDD-HHMM.html
例：`C:/Users/<用户名>/.workbuddy/fitness-data/export/report-20261115-2130.html`
```

目录不存在就先建。文件名带时分，避免一天内多次导出互相覆盖。

---

## 四、数据契约（每个占位符从哪来）

| 占位符 | 来源 | 缺失时 |
|---|---|---|
| `{{REPORT_TITLE}}` | 本周报告 / 本月复盘 / 减脂方案书 | 必填 |
| `{{PERIOD}}` | `2026-11-08 ~ 2026-11-14` | 方案书写「当前基线」 |
| `{{GENERATED_AT}}` | 生成时刻 `2026-11-15 21:30` | 必填 |
| `{{USER_LABEL}}` | 有昵称用昵称，否则「你」 | 默认「你」 |
| `{{WEIGHT_START}}` `{{WEIGHT_END}}` | 区间首末条体重（晨起优先） | 任一缺失 → 该卡显示「未记录」 |
| `{{WEIGHT_DELTA}}` | 末 − 首，保留 1 位，带正负号 | 同上 |
| `{{WEIGHT_DELTA_PCT}}` | Δ / 首 × 100，保留 1 位 | 同上 |
| `{{BMI}}` `{{BMI_CATEGORY}}` | `derived.bmi` + 中国标准分档 | 身高体重缺失 → `—` |
| `{{BODY_FAT}}` | `physiology.body_fat_pct` | `—` |
| `{{WAIST}}` | `demographics.waist_cm` | `—` |
| `{{KCAL_TARGET}}` | `derived.daily_calorie_target` | 缺失 → 按 `02` 现算并**回填档案**后使用，图注标「按档案现算」；二级医疗档 → `—`（不给数字，见 `06` §八） |
| `{{KCAL_AVG}}` | 区间总热量 ÷ 有记录天数 | 无饮食记录 → 「未记录」 |
| `{{PROTEIN_AVG}}` `{{PROTEIN_TARGET}}` | 同上 / `derived.protein_g` | 「未记录」；有热量但记录未拆营养素 → 也写「未拆分」，不算 0 |
| `{{TRAIN_COUNT}}` `{{TRAIN_MIN}}` `{{TRAIN_KCAL}}` | 区间内 workout-log 聚合 | 无记录 → 「本周无训练记录」，**不填 0** |
| `{{LOG_DAYS}}/{{TOTAL_DAYS}}` | 有饮食记录的天数 / 区间天数 | 必填 |
| `{{CARB_PCT}}` `{{PROTEIN_PCT}}` `{{FAT_PCT}}` | 三大营养素供能占比（4/4/9 kcal per g） | 无记录 → 环形图换空状态 |
| `{{VERDICT_CLASS}}` | `ok` / `warn` / `bad` | 必填 |
| `{{VERDICT_TEXT}}` | 三选一的完整判断句 | 必填 |
| `{{NEXT_FOCUS}}` | **只给一个**下期重点，一句话 | 必填 |
| `{{DATA_NOTE}}` | 数据完整度说明，例：「饮食记录 4/7 天，周三、周六未记录」 | 无缺项写「本期记录完整」 |
| `{{RISK_CLASS}}` | `low` / `mid` / `high` | 必填 |
| `{{RISK_TEXT}}` | 🟢 常规 / 🟡 注意 / 🔴 转介 + 一句说明 | 必填 |

**判断段规则**（只能三选一，必须选）：

```
ok   有效且可持续   体重下行 + 执行率 ≥60% → 继续，微调
warn 有效但不可持续 执行率 <60%           → 降难度，不加量
bad  无效           连续 4 周均线不动      → 按 05 §九 排查平台期
```

---

## 五、模板（整段复制，只替换 `{{}}` 与 `<!--CHART:*-->`）

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{REPORT_TITLE}} · {{PERIOD}}</title>
<style>
  :root{
    --ink:#111827; --ink-2:#4B5563; --ink-3:#9CA3AF;
    --line:#E5E7EB; --line-2:#F3F4F6; --bg:#FFFFFF; --bg-2:#F9FAFB;
    --brand:#4F46E5; --ok:#10B981; --warn:#F59E0B; --bad:#EF4444;
  }
  *{box-sizing:border-box}
  body{margin:0;padding:32px 24px 64px;background:var(--bg);color:var(--ink);
    font:14px/1.65 "Noto Sans CJK SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif;
    -webkit-font-smoothing:antialiased}
  .wrap{max-width:860px;margin:0 auto}

  /* 页头 */
  .hd{border-bottom:2px solid var(--ink);padding-bottom:16px;margin-bottom:28px}
  .hd h1{margin:0 0 6px;font-size:25px;letter-spacing:-.3px}
  .hd .sub{color:var(--ink-2);font-size:13px}
  .hd .sub b{color:var(--ink);font-weight:600}

  /* 章节 */
  section{margin:0 0 26px;break-inside:avoid;page-break-inside:avoid}
  h2{font-size:15px;margin:0 0 12px;padding-left:9px;border-left:3px solid var(--brand);
    letter-spacing:.2px}

  /* 指标卡 */
  .cards{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
  .card{border:1px solid var(--line);border-radius:8px;padding:12px 13px;background:var(--bg-2)}
  .card .k{font-size:11.5px;color:var(--ink-2);letter-spacing:.3px}
  .card .v{font-size:21px;font-weight:650;margin-top:3px;letter-spacing:-.4px}
  .card .d{font-size:11.5px;margin-top:2px;color:var(--ink-3)}
  .down{color:var(--ok)} .up{color:var(--bad)} .flat{color:var(--ink-3)}

  /* 图表容器 */
  .fig{border:1px solid var(--line);border-radius:8px;padding:14px 10px 6px;background:var(--bg)}
  .fig figcaption{font-size:11.5px;color:var(--ink-2);padding:4px 6px 2px;line-height:1.6}
  .grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}

  /* 空状态 */
  .empty{border:1px dashed var(--line);border-radius:8px;padding:26px 18px;text-align:center;
    color:var(--ink-2);font-size:13px;background:var(--bg-2)}
  .empty b{display:block;color:var(--ink);margin-bottom:5px;font-size:13.5px}

  /* 表格 */
  table{width:100%;border-collapse:collapse;font-size:13px}
  th,td{padding:7px 9px;text-align:left;border-bottom:1px solid var(--line)}
  th{font-size:11.5px;color:var(--ink-2);font-weight:600;background:var(--bg-2);
    border-bottom:1px solid var(--line)}
  td.num{text-align:right;font-variant-numeric:tabular-nums}
  tr:last-child td{border-bottom:none}
  .muted{color:var(--ink-3)}

  /* 判断块 */
  .verdict{border-radius:8px;padding:14px 16px;font-size:13.5px;border:1px solid}
  .verdict .lab{font-size:11.5px;font-weight:700;letter-spacing:.6px;margin-bottom:5px}
  .verdict.ok{border-color:#A7F3D0;background:#F0FDF4}
  .verdict.ok .lab{color:#047857}
  .verdict.warn{border-color:#FDE68A;background:#FFFBEB}
  .verdict.warn .lab{color:#B45309}
  .verdict.bad{border-color:#FECACA;background:#FEF2F2}
  .verdict.bad .lab{color:#B91C1C}

  /* 徽章 */
  .badge{display:inline-block;padding:2px 9px;border-radius:99px;font-size:11.5px;
    font-weight:600;border:1px solid}
  .badge.low{color:#047857;border-color:#A7F3D0;background:#F0FDF4}
  .badge.mid{color:#B45309;border-color:#FDE68A;background:#FFFBEB}
  .badge.high{color:#B91C1C;border-color:#FECACA;background:#FEF2F2}

  /* 重点条 */
  .focus{border-left:3px solid var(--brand);background:var(--bg-2);padding:12px 15px;
    border-radius:0 8px 8px 0;font-size:13.5px}
  .focus b{display:block;font-size:11.5px;color:var(--brand);letter-spacing:.6px;margin-bottom:4px}

  /* 页脚 */
  .ft{margin-top:34px;padding-top:14px;border-top:1px solid var(--line);
    font-size:11.5px;color:var(--ink-3);line-height:1.8}

  @media print{
    body{padding:0;font-size:12.5px}
    .wrap{max-width:none}
    .card,.fig,.verdict,.focus,.empty{background:#fff!important;box-shadow:none!important}
    section{break-inside:avoid;page-break-inside:avoid}
    .hd{break-after:avoid}
    h1{font-size:21px}
    @page{size:A4;margin:15mm 14mm}
  }
</style>
</head>
<body>
<div class="wrap">

  <div class="hd">
    <h1>{{REPORT_TITLE}}</h1>
    <div class="sub">{{USER_LABEL}} ｜ 统计区间 <b>{{PERIOD}}</b> ｜ 生成于 {{GENERATED_AT}}</div>
  </div>

  <!-- 一、关键指标 -->
  <section>
    <h2>关键指标</h2>
    <div class="cards">
      <div class="card">
        <div class="k">体重</div>
        <div class="v">{{WEIGHT_END}} <span style="font-size:12px;font-weight:400;color:#9CA3AF">kg</span></div>
        <div class="d {{WEIGHT_CLASS}}">{{WEIGHT_DELTA}} kg（{{WEIGHT_DELTA_PCT}}%）</div>
      </div>
      <div class="card">
        <div class="k">BMI</div>
        <div class="v">{{BMI}}</div>
        <div class="d">{{BMI_CATEGORY}}</div>
      </div>
      <div class="card">
        <div class="k">体脂率</div>
        <div class="v">{{BODY_FAT}}<span style="font-size:12px;font-weight:400;color:#9CA3AF"> %</span></div>
        <div class="d muted">{{BODY_FAT_NOTE}}</div>
      </div>
      <div class="card">
        <div class="k">腰围</div>
        <div class="v">{{WAIST}}<span style="font-size:12px;font-weight:400;color:#9CA3AF"> cm</span></div>
        <div class="d muted">{{WAIST_NOTE}}</div>
      </div>
    </div>
  </section>

  <!-- 二、体重趋势：替换为 SVG 或空状态 -->
  <section>
    <h2>体重趋势</h2>
    <!--CHART:WEIGHT-->
  </section>

  <!-- 三、BMI 定位 -->
  <section>
    <h2>BMI 定位</h2>
    <!--CHART:BMI-->
  </section>

  <!-- 四、营养结构 -->
  <section>
    <h2>营养结构</h2>
    <div class="grid2">
      <!--CHART:NUTRITION-->
      <div>
        <table>
          <tr><th>项目</th><th style="text-align:right">本期</th><th style="text-align:right">目标</th><th>评价</th></tr>
          <tr><td>热量 kcal/天</td><td class="num">{{KCAL_AVG}}</td><td class="num">{{KCAL_TARGET}}</td><td>{{KCAL_EVAL}}</td></tr>
          <tr><td>蛋白 g/天</td><td class="num">{{PROTEIN_AVG}}</td><td class="num">{{PROTEIN_TARGET}}</td><td>{{PROTEIN_EVAL}}</td></tr>
          <tr><td>碳水 / 蛋白 / 脂肪</td><td class="num" colspan="2">{{CARB_PCT}} / {{PROTEIN_PCT}} / {{FAT_PCT}}</td><td>{{MACRO_EVAL}}</td></tr>
          <tr><td>记录完整度</td><td class="num" colspan="2">{{LOG_DAYS}} / {{TOTAL_DAYS}} 天</td><td>{{LOG_EVAL}}</td></tr>
        </table>
      </div>
    </div>
  </section>

  <!-- 五、训练 -->
  <section>
    <h2>训练</h2>
    <!--CHART:TRAINING-->
  </section>

  <!-- 六、明细 -->
  <section>
    <h2>记录明细</h2>
    <table>
      <tr><th>日期</th><th>时段</th><th style="text-align:right">体重 kg</th><th style="text-align:right">BMI</th><th>备注</th></tr>
      <!--ROWS:WEIGHT-->
    </table>
  </section>

  <!-- 七、判断 -->
  <section>
    <h2>本期判断</h2>
    <div class="verdict {{VERDICT_CLASS}}">
      <div class="lab">{{VERDICT_LABEL}}</div>
      {{VERDICT_TEXT}}
    </div>
    <div class="focus" style="margin-top:12px">
      <b>下期只改一件事</b>
      {{NEXT_FOCUS}}
    </div>
  </section>

  <!-- 八、安全 -->
  <section>
    <h2>安全边界</h2>
    <p style="margin:0 0 8px"><span class="badge {{RISK_CLASS}}">{{RISK_TEXT}}</span></p>
    <p style="margin:0;color:#4B5563;font-size:13px">{{SAFETY_TEXT}}</p>
  </section>

  <div class="ft">
    <div>{{DATA_NOTE}}</div>
    <div>数据来源：本机 <code>.workbuddy/fitness-data/</code> 记录。热量与消耗为估算值，与实测可能有 ±10–20% 偏差。</div>
    <div>本报告为一般性健康参考，不构成医疗诊断或治疗建议。出现胸痛、晕厥、持续关节疼痛、月经紊乱等情况请就医。</div>
  </div>

</div>
</body>
</html>
```

---

## 六、图表插入规则

### 1. `<!--CHART:WEIGHT-->` 体重趋势

直接复用 `07-charts.md` §二 的模板，改三处：

- 标题改为区间描述，如「11-08 ~ 11-14 体重」
- 去掉「深色主题」适配，文字固定 `#111827` / `#6B7280`
- 目标线标签放在**线内右端上方**（`x=638 text-anchor="end"`，y = 线 −6），**不要**放 x>640 —— SVG 会裁掉出界文字
- 外层包一层 `<figure class="fig">…<figcaption>…</figcaption></figure>`，figcaption 写「14 天变化 −0.9 kg（−1.4%）｜ 周均 −0.45 kg」

**记录 < 3 条** → 换成空状态卡：

```html
<div class="empty"><b>体重记录不足</b>目前只有 {{N}} 条记录（{{WEIGHT_LIST}}）。至少 3 条才能看趋势，建议连续记录 3–7 天。</div>
```

### 2. `<!--CHART:BMI-->` BMI 分带

横向四色带（`< 18.5` / `18.5–23.9` / `24–27.9` / `≥28`），用户当前值用竖线 + 圆点标出，右侧标「当前 25.9（超重），距正常上限 2.0」。参考 `07-charts.md` §三。

**布局防撞规则**（实测踩过的坑）：分档名（偏瘦/正常/超重/肥胖）放色带**下方** y=120；边界值（18.5/23.9/27.9）放色带**上方** y=62；「当前 X」标注 y=46。三者不能同层，否则当前值圆点会压住「超重」两个字。

体重或身高缺失 → 空状态：「补上身高体重就能定位」。

### 3. `<!--CHART:NUTRITION-->` 营养环形

`07-charts.md` §四 的环形图，`r=70`，`C≈439.8`，段长 = 占比 × C。中心两行写占比与「碳水/蛋白/脂肪」。**无饮食记录** → 空状态：「本期没有饮食记录，无法计算营养结构」。**有热量但未拆营养素**（最常见中间态）→ 不画环形图，换一行说明：「本期日均 X kcal（Y 天），但记录未拆分三大营养素——下次记餐时带上份量，我就能算蛋白碳水脂肪」。**不要用估算的宏量占比硬画环形图**。

### 4. `<!--CHART:TRAINING-->` 训练

- 有记录 → 柱状图（周容量）+ 下方一行「各部位组数：腿 12 ｜ 背 8 ｜ 胸 6 ｜ 肩 0」（标出 0 的部位），再补一张三列表：次数/总时长/估算消耗
- **记录颗粒度不足要标注**：某次训练只记了时长或部分动作（`exercises` 数量与 `title` 明显不符，如「全身力量 A」只录了 1 个动作）→ 该部位组数写「未逐项记录」，容量汇总处加一句「容量仅含已记录动作，实际训练量高于此值」——**不要让「胸 0 背 0」看起来像用户没练**
- **无记录** → 空状态：「本周无训练记录」。**不要写 0 次 0 分钟**，也不要用「休息周」美化

### 5. `<!--ROWS:WEIGHT-->` 明细行

每行一条：

```html
<tr><td>11-14</td><td>晨起</td><td class="num">64.2</td><td class="num">20.3</td><td class="muted">—</td></tr>
```

超过 30 条只保留最近 30 条，末尾加一行 `<tr><td colspan="5" class="muted">仅显示最近 30 条，完整数据见 export/ 目录的 CSV</td></tr>`。

---

## 七、落盘后自检（五条，必跑）

```bash
f="<DATA>/export/report-YYYYMMDD-HHMM.html"
test -f "$f" && echo "文件存在"                       # 1 真的写出来了
grep -c '{{' "$f" || echo "无残留占位符"               # 2 应为 0
grep -cE '<script|cdn\.|https?://[^"]*\.(js|css)' "$f" # 3 应为 0（自包含）
grep -c '<section' "$f"                                # 4 应 ≥ 7
grep -c 'CHART:\|ROWS:' "$f"                           # 5 应为 0（槽位都填了）
```

任一不通过 → 修完再重跑，**不要告诉用户「已生成」却是个半成品**。

跑完告诉用户：

> 报告已生成：`C:/Users/…/export/report-20261115-2130.html`
> 双击用浏览器打开，Ctrl+P 可直接存成 PDF 发人。

---

## 八、三种报告的差异

| | 周报 | 月报 | 方案书 |
|---|---|---|---|
| 标题 | 本周报告 | 本月复盘 | 减脂方案书 |
| 区间 | 周一~今天 | 1 日~今天 | 当前基线 |
| 必含 | 4 图 + 明细 + 3 条建议 | 4 图 + **阶段判断** + 1 个下月重点 | **训练课表** + 吃法 + 安全提示 |
| 训练段 | 本周执行情况 | 全月执行率 | 下 4 周计划表（周/日/动作/组次/RPE） |
| 图表 | 全 4 张 | 全 4 张 | 只画 BMI 分带，其余用表格 |
| 数据门槛 | ≥3 条体重 | ≥15 天记录，否则降级周报 | 身高体重必填，缺则不出 |

**方案书**额外要求：课表必须是可执行的（周一做什么、几组几次、组间多久），不许写「适量有氧」。参考 `08-templates.md` §二。
