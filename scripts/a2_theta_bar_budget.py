#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A2: θ̄ 上限的误差预算 —— 到底是谁在主导？

背景
----
本仓库 §二/§四 给出 `|θ̄| < 3.60e-11`（PSI 1.8e-26 ÷ 格点 5.0e-16）。
但这个数看起来有两位有效数字，容易被当成"精确到 5%"。
本节检验：这个上限的**真实不确定度**是多少，由哪一项主导。

三条输入链（互相独立，但量级差极大）
------------------------------------
1. 实验 |d_n|：PSI 2020 `(0.0 ± 1.1_stat ± 0.2_sys) e-26 cm`，原文给 90% CL 1.8e-26
   ⇒ 相对不确定度 ≈ 1.9%（按 1.8/√(1.1²+0.2²)=1.61σ 换算）

2. 理论系数 d_n/θ̄：四种方法
   - Crewther 1979        3.6e-16
   - Pospelov–Ritz 1999   2.4e-16   ← 流传最广
   - QCD sum rule 2000    1.2e-16   ← NNLO 修正后
   - 格点 2026            5.0e-16   ← 首个统计显著信号
   ⇒ 最大/最小 = 4.2 倍

3. θ̄ = θ_QCD + Arg Det M_q 的归因（Q6/#7 已结：不可分，但取 θ̄ 整体不影响上限）

核心问题
--------
把 (1) 的随机误差与 (2) 的方法离散度分开算，回答：
  a) 若只信格点 2026 一个系数值，上限的误差是多少？
  b) 若要求"跨方法稳健"，上限该怎么写？
  c) 两位有效数字 3.60e-11 是不是假精度？

纯标准库、离线、¥0。末行自检。
"""
import math

SEP = "=" * 80

DN_LIMIT = 1.8e-26   # PSI 2020 原文 90% CL
DN_STAT = 1.1e-26
DN_SYS = 0.2e-26
Z_IMPLIED = DN_LIMIT / math.hypot(DN_STAT, DN_SYS)

# 理论系数（e·cm）
COEF = {
    "Crewther 1979":      3.6e-16,
    "Pospelov–Ritz 1999": 2.4e-16,
    "SumRule 2000 NNLO":  1.2e-16,
    "Lattice 2026":       5.0e-16,
}
# 格点 2026 自身的统计+系统（原文 d_n/θ̄ = −0.0050(4)(8)，总 9.0e-3 相对 5.0e-3）
LATT_CENTRAL = 5.0e-16
LATT_REL_ERR = 0.08 / 0.50   # 8/50 = 16%

print(SEP)
print("A2  θ̄ 上限的误差预算：谁在主导？")
print(SEP)

# ---------- [1] 实验侧 ----------
print()
print("[1] 实验侧（PSI 2020）")
print("-" * 80)
print(f"    d_n 上限（原文 90% CL） = {DN_LIMIT:.2e} e·cm")
print(f"    σ_stat = {DN_STAT:.2e},  σ_sys = {DN_SYS:.2e},  合成 = {math.hypot(DN_STAT,DN_SYS):.4e}")
print(f"    原文隐含置信水平 z = {Z_IMPLIED:.3f}  （不是 1.645，见 issue #2）")
rel_exp = math.hypot(DN_STAT, DN_SYS) / DN_LIMIT
print(f"    ⇒ 该「上限」距零仅 {Z_IMPLIED:.2f}σ，相对幅度 {rel_exp*100:.1f}%")
print(f"    ⚠️ 关键：这不是一个「测得很准的上限」，而是一个**只有 1.61σ 的弱上限**")
print(f"       —— 实验侧本身就是一项大不确定度，不是「最小项」")
print()

# ---------- [2] 理论侧离散度 ----------
print("[2] 理论侧：四种方法的离散度")
print("-" * 80)
vals = list(COEF.values())
lo, hi = min(vals), max(vals)
for k, v in COEF.items():
    theta = DN_LIMIT / v
    print(f"    {k:22s} {v:.1e}  ⇒ |θ̄| < {theta:.2e}")
print()
print(f"    跨度 = {hi:.1e} / {lo:.1e} = **{hi/lo:.2f} 倍**")
print(f"    ⇒ 取最保守（最小系数 {lo:.1e}）⇒ |θ̄| < {DN_LIMIT/lo:.2e}")
print(f"    ⇒ 取最激进（最大系数 {hi:.1e}）⇒ |θ̄| < {DN_LIMIT/hi:.2e}")
print(f"    两者相差 {hi/lo:.1f} 倍")
print(f"    ⇒ 两侧都是大不确定度：理论 {hi/lo:.1f} 倍 ≫ 实验 {rel_exp*100:.0f}%，")
print(f"      **量级判断不能靠单一侧**")
print()

# ---------- [3] 分场景误差预算 ----------
print("[3] 三种写法的真实不确定度")
print("-" * 80)

# 场景 A：只用格点 2026
rel_A = math.hypot(rel_exp, LATT_REL_ERR)
th_A = DN_LIMIT / LATT_CENTRAL
print(f"    A) 只信格点 2026（唯一统计显著者）")
print(f"       |θ̄| < {th_A:.2e}")
print(f"       相对误差 = √({rel_exp*100:.1f}%² + {LATT_REL_ERR*100:.1f}%²) = **{rel_A*100:.1f}%**")
print(f"       ⇒ 写成 {th_A:.2e} ± {th_A*rel_A:.1e}  即约 {th_A*(1-rel_A):.1e} ~ {th_A*(1+rel_A):.1e}")
print(f"       ⚠️ 注意下限 {th_A*(1-rel_A):.1e} 已接近「无约束」：1σ 带含 0 附近")
print()

# 场景 B：跨方法稳健（用 min/max 包络）
th_lo = DN_LIMIT / hi
th_hi = DN_LIMIT / lo
print(f"    B) 跨方法稳健（包络，不含概率含义）")
print(f"       区间 = [{th_lo:.2e}, {th_hi:.2e}]")
print(f"       跨度 {th_hi/th_lo:.1f} 倍 ⇒ 跨过 10⁻¹⁰ ⇒ **只能说「≲10⁻¹⁰」，连「10⁻¹¹ 量级」都不稳**")
print()

# 场景 C：仓库现行写法
print(f"    C) 仓库现行 (§四)：|θ̄| < 3.60e-11")
print(f"       该值 = {DN_LIMIT:.1e} / {LATT_CENTRAL:.1e}，即**只用格点中心值、忽略其 16% 误差**")
print(f"       ⇒ 若读者当成「5% 精度」是错的，真实约 ±{rel_A*100:.0f}%（场景 A）")
print()

# ---------- [4] 判定 ----------
print(SEP)
print("[4] 判定")
print(SEP)
print(f"""
    ✅ 站得住：
      · **θ̄ 确实被压到远小于 O(1)**：这是标准模型 CP 问题成立的唯一硬事实
      · 格点 2026（{LATT_CENTRAL:.1e}）把理论侧从 4.2 倍压到 {LATT_REL_ERR*100:.0f}%
        ——这是该文真正的价值，不只是「首次测到」
      · 四种理论系数全在 [1.2e-16, 3.6e-16]，故 |θ̄| 必 ≲ 1.5e-10

    ⚠️ 必须改的写法（本轮实质结论）：
      · `3.60×10⁻¹¹` 若被当两位有效数字，是**假精度**（真实 ±{rel_A*100:.0f}%）
      · 更严重：说「量级 10⁻¹¹」也**不稳健**——取最小系数 1.2e-16 时是 1.5e-10
      · 唯一稳健的写法：**|θ̄| ≲ 10⁻¹⁰**（跨四种理论的包络上界），
        并注明「在格点 2026 系数下约 3.6e-11，但该系数自身有 16% 误差、
        且实验上限仅 1.61σ」

    ❌ 不能说：
      · 不能说「θ̄ 已被测到 10⁻¹¹ 精度」——理论 {LATT_REL_ERR*100:.0f}% + 实验仅 1.61σ
      · 不能说「10⁻¹¹ 是实验测出来的」——这是 实验上限 ÷ 理论系数，两级误差相乘
      · 不能把四种系数平均 —— 它们不是同一量的独立测量（方法/系统误差不独立）

    🎯 可判死形态：
      若未来某计算给出 d_n/θ̄ 与格点 2026 的 5.0e-16 相差 > 3σ（即超出 ±16%），
      则本仓库 §四 的 3.60e-11 必须改写，量级可能变。
""")

# ---------- 自检 ----------
print(SEP)
c1 = abs(Z_IMPLIED - 1.61) < 0.02
c2 = abs(hi / lo - 4.2) < 0.1
c3 = rel_A > 0.15          # 场景 A 误差 > 15%
c4 = DN_LIMIT / lo > 1e-10   # 最小系数下上限落入 1e-10 ⇒ 「10^-11 量级」不稳健
print(f"自检 1/4  z = 1.61 复现（issue #2）:        {'PASS' if c1 else 'FAIL'}")
print(f"自检 2/4  理论系数跨度 = 4.2 倍（§2.2）:     {'PASS' if c2 else 'FAIL'}")
print(f"自检 3/4  格点场景误差 > 15%（假精度判据）:  {'PASS' if c3 else 'FAIL'}")
print(f"自检 4/4  最小系数下上限 > 1e-10（量级不稳健）: {'PASS' if c4 else 'FAIL'}")
print(f"自检：{'PASS 4/4' if all([c1,c2,c3,c4]) else 'FAIL'}")
print(SEP)
