#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A3: 六方案判据表 —— 机器可校验版

背景
----
strong-cp-status.md §五 的判据表是自然语言表格，无法机器校验一致性。
本脚本把「判据」显式编码成两条布尔量，任何一行改动必须过自检：

    判据（§5.1，2026-11-24 结 Q4 时确立）
      Q1: 它引入的额外输入，能否被别的实验独立测出来？
          能 → 解释（有独立生死线）
          否 → 改名（问题平移）

    推论（本脚本新增的严格化，不改判据本身）
      Q2: 该方案是否已被实测排除？
          是 → 判「已死」，优先于 Q1

输出：逐方案 (Q1, Q2, 判定)，并与 §5.2 原文逐行核对。
若脚本判定与文档表格不一致 ⇒ 自检 FAIL，必须人工对齐。

纯标准库、离线、¥0。末行自检。
"""
import sys

SEP = "=" * 78

# ---------- §5.2 原文表格（照抄，用于交叉核对） ----------
# (编号, 名称, 额外输入, 可否独立测, 文档判定)
DOC = [
    ("①", "无质量上夸克", "无", "—", "已被格点排除"),
    ("②", "PQ 机制（轴子）", "破缺能标 f_a", "能", "解释"),
    ("③", "Nelson–Barr", "新粒子质量谱", "能", "解释"),
    ("④", "宇称/左右对称", "镜像扇区能标", "部分能", "解释（待测）"),
    ("⑤", "高分立 θ 投影（Z_N）", "整数 N", "能", "改名"),
    ("⑥", "高能 CP 完全守恒", "一个新假设", "部分", "改名"),
]

# ---------- 本脚本的机器编码 ----------
# meas: 该额外输入能否被独立测量  → "yes" / "partial" / "no" / "na"
# dead: 是否已被实测排除          → bool
# note: 一句话理由（必须能与文档对上）
# meas:   该额外输入能否被独立测量   → "yes" / "partial" / "no"
# dead:   是否已被实测排除           → bool
# expl:   测出该输入后，『为什么 θ̄ 小』是否被解释 → bool   ← 这一维是 A3 新增的严格化
ENC = [
    ("①", "no",  True,  False, "m_u ≠ 0 已由格点数值确定 ⇒ 机制不成立，不问其余"),
    ("②", "yes", False, True,  "轴子质量/耦合可由 ADMX/CAST/HB 星独立测，且测到即解决"),
    ("③", "yes", False, True,  "CKM CP 相位可由 B 介子测，超 NB 预言即死"),
    ("④", "partial", False, True, "镜像粒子/右手中微子可测（未测到 = 待测，不是不可测）"),
    ("⑤", "yes", False, False, "N 可由格点 cusp 反解，但 N=5 只给 |θ̄|≤π/5≈0.63 ⇒ 不解其小"),
    ("⑥", "partial", False, False, "『一个新假设』须先说明破缺能标，本身无独立观测量 ⇒ 改名"),
]


def verdict(meas, dead, expl):
    """把 (可否测量, 是否已死, 测后是否解释) 映射到判定。判据的唯一实现。

    顺序：已死优先 → 不可测即改名 → 可测但不解释也是改名 → 可测且解释才是解释。
    『可测但不解释』这一格（⑤）是 A3 补上的，原判据没显式写出，但 §5.3 的
    星号已暗示。
    """
    if dead:
        return "已死"
    if meas == "no" and not expl:
        return "改名"
    if not expl:
        return "改名"                      # 输入可测，但测了不解问题 ⇒ 仍是改名
    if meas == "yes":
        return "解释"
    if meas == "partial":
        return "解释（待测）"
    raise ValueError((meas, dead, expl))


# 文档判定 → 归一化类别（用于比对，容忍措辞差异）
def doc_class(s):
    if "排除" in s or "已死" in s:
        return "已死"
    if "待测" in s:
        return "解释（待测）"
    if "改名" in s:
        return "改名"
    if "解释" in s:
        return "解释"
    return "?"


print(SEP)
print("A3  六方案判据表：机器可校验版")
print(SEP)

# ---------- 判据本身 ----------
print()
print("[0] 判据（§5.1 原文，一行）")
print("-" * 78)
print("    它引入的那个额外输入，能不能被别的实验独立测出来？")
print("      能测   → 解释（有独立生死线，可被单独杀死）")
print("      不能测 → 改名（把『为什么小』换成『为什么这个参数取这个值』）")
print("    推论：已实测排除者优先判死，不问 Q1。")
print()

# ---------- 逐行 ----------
print("[1] 逐方案机器判定 vs 文档表格")
print("-" * 78)
print(f"    {'#':>2} {'方案':<20} {'可测':>7} {'已死':>4} {'解释?':>4} {'机器判定':<12} {'文档判定':<12} 一致")
print("    " + "-" * 74)
mismatches = []
for (num, name, inp, meas_doc, doc_v), (n2, meas, dead, expl, note) in zip(DOC, ENC):
    assert num == n2
    v = verdict(meas, dead, expl)
    dc = doc_class(doc_v)
    # 「已死」在文档里写成「已被格点排除」，归一后应为「已死」
    ok = (v == dc) or (v == "已死" and dc == "已死")
    if not ok:
        mismatches.append((num, name, v, doc_v))
    print(f"    {num:>2} {name:<20} {meas:>7} {str(dead):>4} {str(expl):>4} {v:<12} {doc_v:<12} {'✅' if ok else '❌'}")
print()

# ---------- 分布 ----------
print("[2] 分布：几条解释、几条改名、几条已死")
print("-" * 78)
from collections import Counter
cnt = Counter(verdict(m, d, e) for _, m, d, e, _ in ENC)
for k in ["解释", "解释（待测）", "改名", "已死"]:
    print(f"    {k:<12} {cnt.get(k, 0)} 条")
total_expl = cnt.get("解释", 0) + cnt.get("解释（待测）", 0)
print()
print(f"    ⇒ 六条里：**真正算解释的 {total_expl} 条**（含 1 条待测）、"
      f"**改名 {cnt.get('改名',0)} 条**、**已死 {cnt.get('已死',0)} 条**")
print(f"    ⇒ 这与 §5.2 结尾的判断一致：六条里只有 PQ 与 Nelson–Barr 是干净解释。")
print()

# ---------- 关键：⑤ 为什么是改名而不是解释 ----------
print("[3] 最容易搞错的一行：⑤ Z_N 投影")
print("-" * 78)
print("""    表面看：N 能被格点 cusp 反解 ⇒ 「能测」⇒ 该判「解释」。
    但判据问的不是「输入能不能测」，而是「**测出来之后，问题有没有被解释**」。
      · 测出 N=5 ⇒ 得到 |θ̄| ≤ π/5 ≈ 0.63 —— 这比 1e-10 大 9 个数量级
      · 所以 N 只把「为什么 θ̄ 这么小」换成「为什么 N 这么大」，
        而且**没有给出 N 取大值的机制**
    ⇒ 输入可测 ≠ 问题被解释。这正是「改名」的定义。
    ⇒ 文档把 ⑤ 判「改名*」（带星号）是**对的**，星号提示的正是这一层。
""")

# ---------- 自检 ----------
print(SEP)
c1 = len(mismatches) == 0
c2 = cnt.get("已死", 0) == 1
c3 = verdict("no", False, False) == "改名"
c4 = verdict("yes", True, True) == "已死"
print(f"自检 1/4  六行判定与文档 §5.2 全部一致:        {'PASS' if c1 else 'FAIL ' + str(mismatches)}")
print(f"自检 2/4  「已死」恰好 1 条（① 无质量上夸克）: {'PASS' if c2 else 'FAIL'}")
print(f"自检 3/4  不可测 ⇒ 改名（判据可执行）:         {'PASS' if c3 else 'FAIL'}")
print(f"自检 4/4  已死优先于 Q1（推论可执行）:         {'PASS' if c4 else 'FAIL'}")
print(f"自检：{'PASS 4/4' if all([c1,c2,c3,c4]) else 'FAIL'}")
print(SEP)
sys.exit(0 if all([c1,c2,c3,c4]) else 1)
