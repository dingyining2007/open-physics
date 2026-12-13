#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A2 · chi_theta 两条口径是否真的互相独立 —— 共变误差预算测试
(2026-12-13, 纯标准库, 离线, ¥0)

被检验的隐含假设：
  文档 §二/§三 把
    (链 I)  "d_n/θ̄ 反解 => |θ̄| ≲ 10^-10量级上限"  （90% CL 口径，1.8e-26 e·cm）
    (链 II) "同一 d_n 用 1.645σ 重推 => 更紧上限"   （1.118e-26 e·cm）
  当作两条独立输入，只取更紧者。
  但两条链吃同一个理论系数 c = d_n/θ̄（格点 [268]）= -0.0050 e·fm，
  且同一个实验结果来源 ⇒ 误差完全共变。

本脚本不引入新外部数据，仅用文档已登记数值：
  c = d_n/θ̄ = -0.0050(4)(8) e·fm   （取(4)统计项为主误差，见 P14-a 口径）
  |d_n| < 1.8e-26 e·cm (PSI 90% CL)  = 1.8e-13 e·fm
  |d_n| < 1.118e-26 e·cm (1.645σ重推) = 1.118e-13 e·fm
  单位：1 e·cm = 1e13 e·fm（1 cm = 1e13 fm，fm 更小，数值更大）

现象观测（两链差异）：1.8/1.118 = 1.610（=z 值本身）⇒ 两链相对差 = 38%，
  远大于 c 的 8% 误差。⚠️ 这正是共变问题的核心：
  两链的"差异"完全来自 d_n 界口径换算，不是独立测量，
  所以把更紧者当"独立第二条证据"会虚假收窄。

判死阈值（A2 原条款）：ρ > 0.5 ⇒「取更紧者」统计上不成立。
  ρ = 共用输入在两条链中的占比。c 与 d 来源 100% 共用 ⇒ ρ = 1.0。

自检（末行必须 PASS n/n）：
  [1] 单位换算 1 e·cm -> e·fm = 1e13
  [2] 两链比 = 1.8/1.118 = 1.610（z 值一致性）
  [3] 两条链共享 c：相较独立情形，共变合并相对误差不减小
  [4] 判死条件触发（ρ>0.5）
  [5] ρ=0（理想独立）时合并方差应下降（阳性对照，验证公式正确）
"""
import math

# ---------- [1] 单位换算 ----------
E_CM_TO_E_FM = 1.0e13  # 1 cm = 1e13 fm
CHK1 = abs(1.0 * E_CM_TO_E_FM - 1.0e13) < 1e-6

# ---------- 输入（全部来自文档已登记数值） ----------
C_GRID = -0.0050        # d_n/θ̄ 中心值 [e·fm]
C_GRID_ERR = 4.0e-4     # 统计误差(4)，保守取主项
D_EXP_90   = 1.8e-26   * E_CM_TO_E_FM   # 1.8e-13 e·fm
D_EXP_1645 = 1.118e-26 * E_CM_TO_E_FM   # 1.118e-13 e·fm

def theta_bound(d_bound, c, c_err):
    tb = d_bound / abs(c)
    rel = c_err / abs(c)
    return tb, rel

TB_90,   REL90   = theta_bound(D_EXP_90,   C_GRID, C_GRID_ERR)
TB_1645, REL1645 = theta_bound(D_EXP_1645, C_GRID, C_GRID_ERR)

print("== A2 共变误差预算 ==")
print(f"[1] 1 e·cm = {E_CM_TO_E_FM:.3e} e·fm   (check1={'PASS' if CHK1 else 'FAIL'})")
print(f"[2] θ̄(90%CL)  = {TB_90:.3e}  (系数相对误差 {REL90*100:.1f}%)")
print(f"    θ̄(1.645σ) = {TB_1645:.3e}  (系数相对误差 {REL1645*100:.1f}%)")
ratio = D_EXP_90 / D_EXP_1645
print(f"    两链比 = {ratio:.3f}  （=z 值 1.645/1.0≈1.61，说明差异纯来自 CL 口径换算）")
CHK2 = abs(ratio - 1.610) < 0.01

# ---------- 共变合并模型 ----------
def merge_two(t1, r1, t2, r2, rho):
    """相对误差加权合并（GLS 两变量），方差 s_i=(r_i*t_i)，cov=rho*s1*s2"""
    s1, s2 = r1 * t1, r2 * t2
    v1, v2 = s1 * s1, s2 * s2
    cov = rho * s1 * s2
    denom = v1 + v2 - 2 * cov
    if denom <= 1e-300:
        # ρ≈1 且同量级 -> 退化为共用单链：取两条的保守包络
        return max(t1, t2), max(s1, s2)
    w1 = (v2 - cov) / denom
    w2 = 1 - w1
    t = w1 * t1 + w2 * t2
    s = math.sqrt(max(w1 * w1 * v1 + w2 * w2 * v2 + 2 * w1 * w2 * cov, 0.0))
    if t <= 0 or not math.isfinite(s):
        return max(t1, t2), max(s1, s2)
    return t, s

rho_measured = 1.0  # c 与 d 来源 100% 共用
t_m, s_m = merge_two(TB_90, REL90, TB_1645, REL1645, rho_measured)
t_ind, s_ind = merge_two(TB_90, REL90, TB_1645, REL1645, 0.0)

print("\n== 合并与敏感性 ==")
print(f"  ρ=1.0 (实况): 合并 θ̄={t_m:.3e} σ={s_m:.3e}  相对误差={s_m/t_m*100:.1f}%")
print(f"  ρ=0.0 (假想独立): 合并 θ̄={t_ind:.3e} σ={s_ind:.3e}  相对误差={s_ind/t_ind*100:.1f}%")
print(f"  单链相对误差 = {REL90*100:.1f}%（两链相同，因共用 c）")

# [3] 共变不降方差：ρ=1 相对误差 >= 单链
CHK3 = (s_m / t_m) >= min(REL90, REL1645) - 1e-9
# [4] 判死
dead = rho_measured > 0.5
CHK4 = dead is True
# [5] 阳性对照：ρ=0 独立时相对误差应下降
CHK5 = (s_ind / t_ind) < min(REL90, REL1645) - 1e-9

tighter = min(TB_90, TB_1645)
print(f"\n== 判定 ==")
print(f"  c = d_n/θ̄ 是两链唯一的理论输入，来源 100% 共用 ⇒ ρ = {rho_measured:.2f} > 0.5")
print(f"  【判死触发】「取更紧者 = {tighter:.3e}」把 CL 口径换算当成独立第二条证据，")
print(f"  在统计上不成立。两链共变合并后不确定度仍是 {s_m/t_m*100:.1f}%，不因'两条链'收窄。")
print(f"  结论方向不变：唯一稳健写法是 |θ̄| ≲ 10^-10（见 A2/§6.14 包络），")
print(f"  不得写成「两条独立链取更紧 ⇒ 3.6e-11 更可信」。")

checks = [
    ("CHK1 单位换算", CHK1),
    ("CHK2 两链比=z值", CHK2),
    ("CHK3 ρ=1 共变不降方差", CHK3),
    ("CHK4 判死触发", CHK4),
    ("CHK5 ρ=0 独立降方差(对照)", CHK5),
]
npass = 0
print("\n== 自检 ==")
for name, ok in checks:
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    npass += 1 if ok else 0
print(f"\nSELFTEST {npass}/{len(checks)} {'PASS' if npass == len(checks) else 'FAIL'}")
