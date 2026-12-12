#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P13-h rev.2（订正版）：P13-i 发现 M2 代数错误后，重算精度需求表

P13-i 结论
----------
原 P13-h 用  M2 = s2 − 2g2 = −0.0350 ± 0.0050（14.29%）
真值应为     M2 ≡ m2 = −0.0083 ± 0.0023（27.71%）   [268] eq.(3.5)
理由：eq.(3.8) 是 g2 = m2 − s2/2，反解 m2 = g2 + s2/2，
      s2 − 2g2 = 2(s2 − m2) ≠ m2。

本脚本用正确 M2 重算全部表格，并保留原值作对照（不删原结论，只订正）。
纯标准库、离线、¥0。末行自检。
"""
import math

SEP = "=" * 80

# ---------- 输入 ----------
S2, S2_E = -0.0258, 0.0014        # [268] eq.(3.6)
M2, M2_E = -0.0083, 0.0023        # [268] eq.(3.5)  ← 正确值（= eq.1.5 的 M2）
G2, G2_E = 0.0046, 0.0024         # [268] eq.(3.8)

M2_OLD, M2_OLD_E = S2 - 2 * G2, math.sqrt(S2_E**2 + (2*G2_E)**2)   # 仓库旧值

REL = abs(M2_E / M2)
REL_OLD = abs(M2_OLD_E / M2_OLD)

print(SEP)
print("P13-h rev.2  精度需求表（M2 订正后）")
print(SEP)
print()
print("[0] 输入对照")
print(f"    s2 = {S2:+.4f} ± {S2_E:.4f}                         [268] eq.(3.6)")
print(f"    m2 = {M2:+.4f} ± {M2_E:.4f}  ← 正确 M2       [268] eq.(3.5)")
print(f"    g2 = {G2:+.4f} ± {G2_E:.4f}                         [268] eq.(3.8)")
print()
print(f"    ✗ 旧（错）M2 = s2 − 2g2 = {M2_OLD:+.4f} ± {M2_OLD_E:.4f} ⇒ {REL_OLD*100:.2f}%")
print(f"    ✓ 新（对）M2 = m2       = {M2:+.4f} ± {M2_E:.4f} ⇒ {REL*100:.2f}%")
print(f"    偏差：中心值放大 {abs(M2_OLD/M2):.2f} 倍，相对误差后被低估 {REL/REL_OLD:.2f} 倍")
print()

# ---------- 表1 ----------
print(SEP)
print("[1] 目标 σ(χ)/χ  ⇒  所需 σ(M2)/|M2|（b1、V 设零误差）")
print(SEP)
print(f"{'目标σ(χ)/χ':>10} | {'所需M2精度':>10} | {'旧14.29%':>18} | {'新27.71%':>18}")
print("-" * 80)
for t in [0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 27.71]:
    need = t / 100.0
    o = "✅达" if REL_OLD <= need else f"❌{REL_OLD/need:.2f}倍"
    n = "✅达" if REL <= need else f"❌{REL/need:.2f}倍"
    print(f"{t:>9.2f}% | {need*100:>9.2f}% | {o:>18} | {n:>18}")
print()
print(f"    ⇒ 对 §6.6.5 的 10% 门槛：旧判「差 1.43 倍」，真值「差 {REL/0.10:.2f} 倍」")
print(f"    ⇒ 想做到 10%，M2 需从 {REL*100:.2f}% 提到 10%，即再准 {REL/0.10:.2f} 倍")
print()

# ---------- 表2：反推 s2/g2 ----------
print(SEP)
print("[2] 反推源头：要把 M2 做到目标精度，s2 与 g2 各需多准")
print(SEP)
print("    M2 = g2 + s2/2  ⇒  (σM2)² = σg2² + (σs2/2)²")
print()
for tgt in [0.10, 0.05]:
    each = abs(M2) * tgt / math.sqrt(2)     # 等分预算
    need_s2 = 2 * each                      # σs2/2 ≤ each ⇒ σs2 ≤ 2·each
    need_g2 = each
    print(f"  目标 σ(M2)/|M2| = {tgt*100:.0f}%  （等分预算，每项 ≤ {each:.5f}）")
    print(f"    σs2 需 ≤ {need_s2:.5f}  当前 {S2_E:.5f}  ⇒ 需改善 {S2_E/need_s2:.2f} 倍")
    print(f"    σg2 需 ≤ {need_g2:.5f}  当前 {G2_E:.5f}  ⇒ 需改善 {G2_E/need_g2:.2f} 倍")
    tighter = "g2" if G2_E/need_g2 > S2_E/need_s2 else "s2"
    print(f"    ⇒ 更紧的一环：**{tighter}**")
    print()

# ---------- 表3：b1 侧不可能性 ----------
print(SEP)
print("[3] b1 侧：M2 精度封顶时，目标能不能达到")
print(SEP)
print(f"    σ(χ)/χ = √[(σM2/M2)² + (σb1/b1)² + (σV/V)²] ≥ σM2/M2 = {REL*100:.2f}%")
print(f"    ⇒ 任何目标 < {REL*100:.2f}% 都不可能，无论 b1、V 测多准")
print(f"    ⇒ 旧版说「<14.29% 不可能」，真值应为「<{REL*100:.2f}% 不可能」")
print()

# ---------- 表4：CP-odd 通道 ----------
print(SEP)
print("[4] CP-odd 通道能否绕过 M2？（P13-h 原题第二问，结论不变）")
print(SEP)
print("    CP-odd 量领头项 ∝ iQ/(χ_t V)：不含 M2 ✔（这部分对）")
print("    但它给出的是 1/χ 的相对结构，不是 χ 的绝对值")
print("    ⇒ 绝对定标仍须 M2 ⇒ **不能绕过**。此项结论不受 M2 订正影响")
print()

# ---------- 定句 ----------
print(SEP)
print("[5] 订正后的定句")
print(SEP)
print(f"    E 线真瓶颈仍是 M2 精度，不是扇区数 —— 此定性判断**不变**。")
print(f"    但 M2 自身的相对误差从 14.29% 订正为 **{REL*100:.2f}%**，")
print(f"    与 10% 门槛的差距从 1.43 倍订正为 **{REL/0.10:.2f} 倍**。")
print(f"    结论方向不变（仍远超门槛），量化更不利。")
print()

# ---------- 自检 ----------
print(SEP)
ok1 = abs((G2 + S2 / 2.0) - M2) < 5e-5
ok2 = abs(M2_OLD - 2 * (S2 - M2)) < 5e-5
ok3 = REL > 0.10
ok4 = abs(REL - abs(M2_E / M2)) < 1e-12
print(f"自检 1/4  m2 = g2 + s2/2 复现 eq.(3.5): {'PASS' if ok1 else 'FAIL'}")
print(f"自检 2/4  旧式 == 2(s2−m2) 代数恒等:      {'PASS' if ok2 else 'FAIL'}")
print(f"自检 3/4  订正后仍 > 10% 门槛:            {'PASS' if ok3 else 'FAIL'}")
print(f"自检 4/4  相对误差算式自洽:               {'PASS' if ok4 else 'FAIL'}")
print(f"自检：{'PASS 4/4' if all([ok1,ok2,ok3,ok4]) else 'FAIL'}")
print(SEP)
