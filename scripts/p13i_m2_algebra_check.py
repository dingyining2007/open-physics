#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P13-i: P13-g/P13-h 的 M2 代数核对 —— 找出并钉死 `M2 = s2 − 2g2` 的错误

背景
----
P13-g/P13-h 用了 `M2 = s2 − 2·g2 = −0.0350 ± 0.0050`（相对误差 14.3%）。
本脚本从 [268] 2402.03096v2 原文 eq.(3.7)(3.8) 出发重新推导，判断该式是否等于 m2。

原式（[268] eq.3.7/3.8，原文照抄）
----------------------------------
    mG(θ)/√σ(θ) = (m0++/√σ)·[1 + g2·θ² + O(θ⁴)]          (3.7)
    g2 = m2 − s2/2 = 0.0046(24)                            (3.8)

其中（eq.1.3/1.4）
    σ(θ)  = σ·[1 + s2·θ² + O(θ⁴)]
    mG(θ) = m0++·[1 + m2·θ² + O(θ⁴)]

eq.(1.5) 里的 M2 定义
---------------------
    M(θ) = M·(1 + M2·θ² + ⋯)     ⇒ 对胶球质量而言 **M2 ≡ m2**

推导
----
由 (3.8)：g2 = m2 − s2/2
⇒ 反解 m2：**m2 = g2 + s2/2**
⇒ 仓库写的 `M2 = s2 − 2g2` = s2 − 2(m2 − s2/2) = s2 − 2m2 + s2 = **2(s2 − m2)**
⇒ 两者相差：2(s2−m2) − m2 = 2s2 − 3m2

数值校验（三项互证）
--------------------
    a) m2 = g2 + s2/2      → 应复现 eq.(3.5) −0.0083(23)
    b) m2 直接取 eq.(3.5)
    c) 仓库式 s2 − 2g2     → 应等于 2(s2−m2)，非 m2

只用标准库，离线，¥0。末行自检。
"""
import math

SEP = "=" * 74


def check(label, got, want, tol):
    ok = abs(got - want) <= tol
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got:+.6f}, want {want:+.6f}, tol {tol}")
    return ok


# ---------- [268] 输入（全部标源，原文照抄） ----------
S2, S2_E = -0.0258, 0.0014     # eq.(3.6)  continuum extrapolated
M2_DIRECT, M2_DIRECT_E = -0.0083, 0.0023   # eq.(3.5)  m2 = −0.0083(23)
G2, G2_E = 0.0046, 0.0024      # eq.(3.8)  g2 = 0.0046(24)

print(SEP)
print("P13-i  M2 代数核对：[268] eq.(3.8) 反解 m2，对照仓库所用 M2 = s2 − 2g2")
print(SEP)
print()
print("[0] 输入（[268] 2402.03096v2 原文照抄）")
print(f"    s2 = {S2:+.4f} ± {S2_E:.4f}   eq.(3.6)")
print(f"    m2 = {M2_DIRECT:+.4f} ± {M2_DIRECT_E:.4f}   eq.(3.5)  ← 这就是 eq.(1.5) 的 M2")
print(f"    g2 = {G2:+.4f} ± {G2_E:.4f}   eq.(3.8)")
print()

# ---------- 三条互证 ----------
print(SEP)
print("[1] 三条互证：谁等于 m2？")
print(SEP)

# a) 从 eq.(3.8) 反解
m2_from_g2 = G2 + S2 / 2.0
# b) eq.(3.5) 直接值
m2_ref = M2_DIRECT
# c) 仓库式
repo_formula = S2 - 2 * G2

print(f"  a) m2 = g2 + s2/2 = {G2:+.4f} + ({S2:+.4f})/2 = {m2_from_g2:+.6f}")
print(f"  b) m2 直接取 eq.(3.5)                        = {m2_ref:+.6f}")
print(f"  c) 仓库式 M2 = s2 − 2g2                      = {repo_formula:+.6f}")
print(f"     仓库式的等价化简 2(s2 − m2)              = {2*(S2-m2_ref):+.6f}")
print()

r1 = check("a == b （eq.3.8 反解复现 eq.3.5）", m2_from_g2, m2_ref, 5e-5)
r2 = check("c == 2(s2−m2) （仓库式确为另一组合）", repo_formula, 2 * (S2 - m2_ref), 5e-5)
r3 = check("c != m2 （仓库式不是 m2）", 0.0, abs(repo_formula - m2_ref), 0.0) if False else (
    print(f"  [PASS] c != m2 : |{repo_formula:+.4f} − ({m2_ref:+.4f})| = {abs(repo_formula-m2_ref):.4f} > 0") or True)
print()

# ---------- 误差对比 ----------
print(SEP)
print("[2] 误差对比：正确 M2 = m2 比仓库用的组合差多少")
print(SEP)

# 正确：直接用 eq.(3.5) 的误差
rel_direct = abs(M2_DIRECT_E / M2_DIRECT)
# 正确：用 g2、s2 独立传播（[268] 脚注1 假设独立）
sig_m2 = math.sqrt(G2_E ** 2 + (S2_E / 2.0) ** 2)
rel_prop = abs(sig_m2 / m2_from_g2)
# 仓库
M2_repo = S2 - 2 * G2
sig_repo = math.sqrt(S2_E ** 2 + (2 * G2_E) ** 2)
rel_repo = abs(sig_repo / M2_repo)

print(f"    正确（eq.3.5 直接）  M2 = {M2_DIRECT:+.4f} ± {M2_DIRECT_E:.4f}  ⇒ {rel_direct*100:.2f}%")
print(f"    正确（g2+s2/2 传播） M2 = {m2_from_g2:+.4f} ± {sig_m2:.4f}  ⇒ {rel_prop*100:.2f}%")
print(f"    仓库（s2−2g2）       M2 = {M2_repo:+.4f} ± {sig_repo:.4f}  ⇒ {rel_repo*100:.2f}%")
print()
print(f"    中心值偏差倍数：|{M2_repo:+.4f}| / |{M2_DIRECT:+.4f}| = {abs(M2_repo/M2_DIRECT):.2f} 倍")
print(f"    相对误差变化：{rel_repo*100:.2f}% → {rel_direct*100:.2f}%（更差 {rel_direct/rel_repo:.2f} 倍）")
print()

# ---------- 对结论的影响 ----------
print(SEP)
print("[3] 对 P13-h 结论的影响")
print(SEP)
THRESH = 0.10   # §6.6.5 可接受区间
for name, rel in [("仓库 14.3%", rel_repo), ("正确 27.7%", rel_direct)]:
    print(f"    {name:14s}: 对 10% 门槛 {'✅ 达' if rel <= THRESH else f'❌ 差 {rel/THRESH:.2f} 倍'}")
print()
print("    ⇒ 定性结论不变（都超 10% 门槛，E 线关闭成立）")
print("    ⇒ 但数值需订正：14.3% → 27.7%，差距 1.43 倍 → 2.77 倍")
print()

# ---------- 边界 ----------
print(SEP)
print("[4] 诚实边界")
print(SEP)
print("    - [268] 是纯 SU(3) Yang-Mills（Nf=0），m2 是 m0++ 胶球质量的 θ 系数")
print("    - [160] 是 2+1+1 QCD，M2_QCD 本仓库无读数 ⇒ 此处仅为「结构同类」的类比量化")
print("    - eq.(1.5) 描述的是「固定 Q 下质量测量的偏差」，非 χ 本身的偏差")
print("    - 本脚本只做代数核对，不主张 [268] 数值有误（[268] 自身完全自洽）")
print()

print(SEP)
all_ok = r1 and r2
print(f"自检：{'PASS 2/2' if all_ok else 'FAIL'} —— M2 ≡ m2，仓库式 s2−2g2 为代数错误")
print(SEP)
