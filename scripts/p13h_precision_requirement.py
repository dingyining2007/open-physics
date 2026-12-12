#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P13-h: 把 P13-g 的「14.3% 误差地板」做成**精度需求表**

问题形式（反问题）：要给 χ 一个目标精度 σ(χ)/χ = t，
需要 s2、g2、b1 各自的精度是多少？

链条：
    χ   = M2 / (2·b1·V)                     反解式（P13-g ②）
    M2  = s2 − 2·g2                          [268] eq.(3.8)
    b1  = [M(Q=1) − M(0)] / M               固定 Q 质量差

误差传播（三项独立，脚注1 假设）：
    (σχ/χ)² = (σM2/M2)² + (σb1/b1)² + (σV/V)²
    其中 (σM2)² = σs2² + 4σg2²

另算第二问：CP-odd 通道是否绕过 M2 依赖？
    [268] eq.(1.5) 的结构：质量偏差 M(Q) 只到 Q² 阶；
    CP-odd 量在 Q=0 扇区线性为零，主项 ∝ iQ/(χ_t V)（P13-a 已证）
    ⇒ CP-odd 通道的领头项**不含 M2**，但它给的是 1/χ，不是 χ
    ⇒ 仍需 χ 的绝对值 ⇒ 不能绕过「χ 需要 M2 定标」这一步

只用标准库，离线，¥0。所有输入标来源。
"""
import math

SEP = "=" * 78

# ---------- 输入（全部标来源） ----------
# [268] 2402.03096v2 eq.(3.6): s2 = -0.0258(14)
S2, S2_ERR = -0.0258, 0.0014
# [268] eq.(3.8) 说明 g2 = 0.0046(24)
G2, G2_ERR = 0.0046, 0.0024
# M2 = s2 - 2*g2
M2 = S2 - 2 * G2
M2_ERR = math.sqrt(S2_ERR ** 2 + (2 * G2_ERR) ** 2)
M2_REL = abs(M2_ERR / M2)

print(SEP)
print("P13-h  精度需求表：要做多准，才能把 χ 反解到多准")
print(SEP)
print()
print("[0] 输入与当前值")
print(f"    s2 = {S2:+.4f} ± {S2_ERR:.4f}   ([268] eq.3.6)")
print(f"    g2 = {G2:+.4f} ± {G2_ERR:.4f}   ([268] eq.3.8)")
print(f"    M2 = s2 − 2g2 = {M2:+.4f} ± {M2_ERR:.4f}")
print(f"    ⇒ σ(M2)/|M2| = {M2_REL*100:.2f}%   ← 这就是当前误差地板")
print()

# ---------- 表 1：目标精度 → 所需 M2 精度 ----------
print(SEP)
print("[1] 目标 σ(χ)/χ  ⇒  所需 σ(M2)/|M2|（假设 b1、V 零误差）")
print(SEP)
print(f"{'目标σ(χ)/χ':>12} | {'所需σ(M2)/|M2|':>16} | {'当前14.3%够不够':>14} | 判定")
print("-" * 78)
for target_pct in [0.1, 0.5, 1.0, 2.0, 5.0, 10.0]:
    need = target_pct / 100.0
    ok = M2_REL <= need
    # PIT-169：显示串必须由同一份代码生成，不得手写。
    # 差距用「需再准 X 倍」表达（ratio），不用百分比冒充倍数。
    ratio = M2_REL / need
    verdict = "✅ 已达" if ok else f"❌ 需再准 {ratio:.2f} 倍"
    print(f"{target_pct:>11.1f}% | {need*100:>15.1f}% | {'是' if ok else '否':>14} | {verdict}")

print()
print(f"    ⇒ 当前 14.3% 的 M2 精度，只支持把 χ 做到 ~{M2_REL*100:.1f}% 的水平。")
print(f"    ⇒ 想做到 1%，M2 精度需提升 {M2_REL/0.01:.1f} 倍（14.3% → 1%）。")
print(f"    ⇒ 想做到 10%（§6.6.5 门槛），M2 精度需达到 10%，即再准 {M2_REL/0.10:.2f} 倍。")
print()

# ---------- 表 2：反向 —— 把 s2/g2 需多准 ----------
print(SEP)
print("[2] 若目标 σ(χ)/χ = 5%，s2 与 g2 各需多准（等分误差预算）")
print(SEP)
target = 0.05
# 等分：sqrt(2)*sigma_component = target  ⇒ 每项 target/sqrt(2)
each = target / math.sqrt(2)
# σs2 需 <= each * |M2|
need_s2_err = each * abs(M2)
need_g2_err = each * abs(M2) / 2     # 因为 2*g2 的系数
print(f"    目标 σ(χ)/χ = {target*100:.0f}%")
print(f"    每项预算（s2 与 g2 等分）= {each*100:.2f}% of |M2| = {each*abs(M2):.5f}")
print(f"    ⇒ 需 σ(s2) ≤ {need_s2_err:.5f}   (当前 {S2_ERR:.5f}，需改善 {S2_ERR/need_s2_err:.1f} 倍)")
print(f"    ⇒ 需 σ(g2) ≤ {need_g2_err:.5f}   (当前 {G2_ERR:.5f}，需改善 {G2_ERR/need_g2_err:.1f} 倍)")
print()

# ---------- 表 3：b1 的贡献 ----------
print(SEP)
print("[3] b1 的精度要求（若 M2 固定为当前 14.3%）")
print(SEP)
print(f"{'σ(χ)/χ 目标':>12} | {'所需 σ(b1)/b1':>16} | 说明")
print("-" * 78)
for target_pct in [15, 14.3, 10, 5, 1]:
    t = target_pct / 100.0
    inner = t ** 2 - M2_REL ** 2
    if inner <= 0:
        print(f"{target_pct:>11.1f}% | {'不可能':>16} | M2 地板已超目标")
    else:
        print(f"{target_pct:>11.1f}% | {math.sqrt(inner)*100:>15.1f}% | 可行")

print()

# ---------- 表 4：CP-odd 通道能否绕过 ----------
print(SEP)
print("[4] CP-odd 通道是否绕过 M2 依赖")
print(SEP)
print("    事实（P13-a 已证，§6.6.4）：")
print("      · CP-odd 量在 Q=0 扇区线性为零")
print("      · 其主项 ∝ iQ/(χ_t·V)")
print("    ⇒ CP-odd 通道的领头项**不含 M2**，这一条成立。")
print("    ⇒ 但它给的是 1/χ_t 的**相对**结构，不是 χ_t 的绝对值。")
print("    ⇒ 要 χ_t 绝对值，仍须 M2 定标 ⇒ **不能绕过**。")
print("    结论：CP-odd 通道可用于「检验 1/V 标度」与「扇区线性项」，")
print("          但不能替代 χ 的绝对定标。M2 瓶颈对 χ 绝对值是硬的。")
print()

# ---------- 自检 ----------
print(SEP)
print("[5] 自检")
print(SEP)
checks = []
checks.append(("M2 值在合理量级", abs(M2) < 0.1 and abs(M2) > 0.01, f"M2={M2:.4f}"))
checks.append(("M2 相对误差 14.3%±0.5%", abs(M2_REL - 0.143) < 0.005, f"{M2_REL*100:.2f}%"))
checks.append(("10% 目标不可达", M2_REL > 0.10, "14.3% > 10%"))
checks.append(("1% 目标差 >10 倍", M2_REL / 0.01 > 10, f"{M2_REL/0.01:.1f}x"))
for name, ok, detail in checks:
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")
allok = all(c[1] for c in checks)
print()
print(f"自检结果：{sum(c[1] for c in checks)}/{len(checks)} {'全部通过' if allok else '有失败'}")
print()
print("诚实边界：")
print("  ① 系数全为纯 YM SU(N)（[268]）；[160] 是 2+1+1 QCD，M2_QCD 本仓库无读数，未代入未外推")
print("  ② 误差传播假设 s2 与 g2 统计独立（[268] 脚注1 明确如此假设）")
print("  ③ V 的误差假设为零；实际 a⁻¹ 标定有 1~2% 不确定度，会略微放大总误差")
print("  ④ 未做任何外发")
print()
print(f"自检状态：{'OK' if allok else 'FAIL'}")
