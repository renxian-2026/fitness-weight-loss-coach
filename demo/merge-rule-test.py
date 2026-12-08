"""验证 10-portable-sync.md §五 的合并规则是否自洽。
只用标准库；仅用于测试规范，不随技能分发。
"""
import json
from copy import deepcopy

def fp_weight(e):
    return (e["date"], e["time_of_day"], round(float(e["weight_kg"]), 2))

def fp_diet(e):
    names = "|".join(i["name"] for i in e.get("items", []))
    return (e["date"], e["meal_type"], names, round(float(e["total"]["kcal"]), 1))

def fp_workout(e):
    return (e["date"], e["workout_type"], int(e["duration_min"]))

FP = {"weight_log": fp_weight, "diet_log": fp_diet, "workout_log": fp_workout}

def next_id(local, date, prefix):
    used = [e["id"] for e in local if e.get("date") == date]
    nums = [int(i.split("-")[-1]) for i in used if i.split("-")[-1].isdigit()]
    return f"{prefix}-{date.replace('-', '')}-{max(nums, default=0) + 1}"

def merge_logs(local, incoming, kind):
    fp = FP[kind]
    seen = {fp(e) for e in local}
    added, skipped, reid = [], 0, []
    out = deepcopy(local)
    for e in incoming:
        if fp(e) in seen:
            skipped += 1
            continue
        e = deepcopy(e)
        if any(x["id"] == e["id"] for x in out):
            old = e["id"]
            e["id"] = next_id(out, e["date"], {"weight_log": "w", "diet_log": "d", "workout_log": "k"}[kind])
            reid.append(f"{old} -> {e['id']}")
        seen.add(fp(e))
        out.append(e)
        added.append(e)
    return out, len(added), skipped, reid

def merge_profile(local, incoming):
    out = deepcopy(local)
    notes = []
    for section, val in incoming.items():
        if not isinstance(val, dict):
            out[section] = val if out.get(section) in (None, "", [], {}) else out.get(section)
            continue
        out.setdefault(section, {})
        for k, v in val.items():
            cur = out[section].get(k)
            if cur in (None, "", [], {}):
                out[section][k] = v
            elif v not in (None, "", [], {}) and cur != v:
                if str(incoming.get("updated_at", "")) > str(local.get("updated_at", "")):
                    out[section][k] = v
                    notes.append(f"{section}.{k}: {cur} -> {v}")
    out["created_at"] = min(local.get("created_at", "9"), incoming.get("created_at", "9")) \
        if local.get("created_at") and incoming.get("created_at") else local.get("created_at")
    out["updated_at"] = max(str(local.get("updated_at", "")), str(incoming.get("updated_at", ""))) or local.get("updated_at")
    out.setdefault("meta", {})
    out["meta"]["session_count"] = (local.get("meta", {}).get("session_count") or 0) + \
                                   (incoming.get("meta", {}).get("session_count") or 0)
    out["disclaimer_accepted"] = bool(local.get("disclaimer_accepted") or incoming.get("disclaimer_accepted"))
    return out, notes

# ---- 构造场景：本地 3 条，快照 4 条（1 条重复、1 条 id 撞车、2 条全新） ----
local_weight = [
    {"id": "w-20261114-1", "date": "2026-11-14", "time_of_day": "morning", "weight_kg": 80.9},
    {"id": "w-20261115-1", "date": "2026-11-15", "time_of_day": "morning", "weight_kg": 80.6},
    {"id": "w-20261115-2", "date": "2026-11-15", "time_of_day": "evening", "weight_kg": 81.2},
]
snap_weight = [
    {"id": "w-20261115-1", "date": "2026-11-15", "time_of_day": "morning", "weight_kg": 80.6},  # 重复
    {"id": "w-20261115-2", "date": "2026-11-13", "time_of_day": "morning", "weight_kg": 80.7},  # id 撞车、内容不同
    {"id": "w-20261115-3", "date": "2026-11-12", "time_of_day": "morning", "weight_kg": 81.0},
    {"id": "w-20261115-4", "date": "2026-11-15", "time_of_day": "morning", "weight_kg": 80.4},  # 同日同段不同值 → 两条都留
]

out, added, skipped, reid = merge_logs(local_weight, snap_weight, "weight_log")
print(f"[体重] 合并后 {len(out)} 条（本地 3 → 新增 {added}、跳过 {skipped}）")
print(f"      改 id: {reid or '无'}")

# 断言
assert len(out) == 6, "应为 6 条"
assert skipped == 1, "应有 1 条重复被跳过"
assert sum(1 for e in out if e["date"] == "2026-11-13") == 1, "11-13 应只进 1 条"
assert len({e["id"] for e in out}) == len(out), "id 必须唯一"

# 档案合并
local_p = {"created_at": "2026-11-01T09:00:00+08:00", "updated_at": "2026-11-15T10:00:00+08:00",
           "disclaimer_accepted": False,
           "demographics": {"height_cm": 178, "weight_kg": 80.6, "age": 25, "gender": "male"},
           "meta": {"session_count": 6}}
snap_p = {"created_at": "2026-10-28T08:00:00+08:00", "updated_at": "2026-11-15T12:00:00+08:00",
          "disclaimer_accepted": True,
          "demographics": {"height_cm": 178, "weight_kg": 80.4, "age": 26, "gender": "male"},
          "meta": {"session_count": 3}}
merged, notes = merge_profile(local_p, snap_p)
print(f"[档案] created_at 取更早 = {merged['created_at']}（应为 10-28）")
print(f"      updated_at 取更晚 = {merged['updated_at']}")
print(f"      session_count 相加 = {merged['meta']['session_count']}（应为 9）")
print(f"      disclaimer = {merged['disclaimer_accepted']}（应为 True）")
print(f"      字段覆盖: {notes}")

assert merged["created_at"].startswith("2026-10-28")
assert merged["meta"]["session_count"] == 9
assert merged["disclaimer_accepted"] is True
assert merged["demographics"]["age"] == 26  # updated_at 更晚，采用快照值
print("\n全部断言通过：合并规则自洽")
