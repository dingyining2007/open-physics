#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C1 · 用 2502.15407 的 f(θ,T) 做「DIGA 偏离」判据 —— 定性版

硬约束：**不 OCR 图内数据**。本脚本全部输入来自
  (a) 该文正文的闭式与文字陈述（可引用）
  (b) 纯理论推导（DIGA 闭式、cos(θ/2) 形式的泰勒系数）
不读取任何图中的数值。

核心问题：该文在 T≈300 MeV 处同时报告了三条「现象」。这三条是三个独立证据，
还是一个证据的三种说法？本脚本用解析系数 + 数值剖面回答，并给出可机器判定的判据。

纯标准库、离线、¥0、可复跑。末行自检。
"""

import math

# ---------------------------------------------------------------- 判据定义
#
#   A（强）：R(θ) ≡ f(θ)/(1−cosθ) 在 [−π,π] 上与 θ 无关（常数）
#   B（弱）：Z(θ)/Z(0) > 0 对所有 θ 成立（无符号翻转 ⇒ 无 cusp/一阶）
#   C（弱）：b2 = c4/(12 c2) = −1/12
#
# 本文要回答：A、B、C 之间是否独立。


def taylor_b2(c2, c4):
    """由解析泰勒系数给 b2。定义：f = f(0) + c2 θ²/2! + c4 θ⁴/4! + ⋯
    原文用 b2 = c4/(12 c2)，与此定义一致（见下方 [1] 的验证）。"""
    return c4 / (12.0 * c2)


def ratio_profile(f, n=2000):
    """R(θ)=f(θ)/(1−cosθ) 在 (0,π] 上的最大相对偏差（相对 θ=π 处的值）。

    θ=0 附近会 0/0，故用 θ∈[π/n, π]，并用 R(π) 归一，避免相消。
    """
    Rs = []
    for i in range(1, n + 1):
        th = math.pi * i / n
        Rs.append(f(th) / (1.0 - math.cos(th)))
    Rref = Rs[-1]           # θ=π
    mx = max(Rs); mn = min(Rs)
    return (mx - mn) / abs(Rref), mx, mn


# ---------------------------------------------------------------- 基准形式
A0 = 1.0

def f_diga(th):
    """DIGA：f = A(1−cosθ)。该文 eq.(6.5) 的高 T 形式。"""
    return A0 * (1.0 - math.cos(th))

def f_cusp(th):
    """T=0 ChPT 的 cos(θ/2) 依赖（该文正文原话：
    'Chiral Perturbation Theory predicts the well know cos(θ/2) dependence'）。"""
    return A0 * (1.0 - math.cos(th / 2.0))

def f_diga_plus6(th, B=0.05):
    """DIGA + θ⁶ 项。c2、c4 不变 ⇒ b2 仍 = −1/12；但 R(θ) 非常数。
    构造「C 真而 A 假」的反例。"""
    return A0 * (1.0 - math.cos(th)) + B * th**6

def f_diga_sin2(th, B=0.5):
    """DIGA + sin²θ 项。f 处处有限 ⇒ Z>0 ⇒ B 真；但 R(θ) 非常数 ⇒ A 假。
    sin²θ = θ² − θ⁴/3 + ⋯ 会改动 c2/c4，故此处只用来测 B⇏A。"""
    return A0 * (1.0 - math.cos(th)) + B * math.sin(th)**2


# ---------------------------------------------------------------- 解析泰勒系数
# f = A(1−cosθ):        c2 = A,        c4 = −A
# f = A(1−cos(θ/2)):    c2 = A/4,      c4 = −A/16
# 推导：cosθ = 1 − θ²/2 + θ⁴/24 − ⋯ ⇒ 1−cosθ = θ²/2 − θ⁴/24
#       f = f0 + c2 θ²/2 + c4 θ⁴/24 ⇒ c2 = A, c4 = −A  ✔
#       cos(θ/2) = 1 − θ²/8 + θ⁴/384 ⇒ 1−cos(θ/2) = θ²/8 − θ⁴/384
#       ⇒ c2/2 = A/8 ⇒ c2 = A/4 ;  c4/24 = −A/384 ⇒ c4 = −A/16  ✔
C2_DIGA, C4_DIGA = A0, -A0
C2_CUSP, C4_CUSP = A0/4.0, -A0/16.0


def main():
    print("=" * 78)
    print("C1  DIGA 偏离判据（定性版）—— 不读图，只用正文闭式与纯理论")
    print("=" * 78)

    print("\n[0] 三条陈述的定义")
    print("-" * 78)
    print("   A（强）：R(θ)=f(θ)/(1−cosθ) 与 θ 无关")
    print("   B（弱）：Z(θ)/Z(0) > 0 对所有 θ")
    print("   C（弱）：b2 = c4/(12·c2) = −1/12")

    print("\n[1] DIGA 闭式是否自动给出 b2 = −1/12 ？（原文用它当 DIGA 判据）")
    print("-" * 78)
    b2_d = taylor_b2(C2_DIGA, C4_DIGA)
    print(f"   f = A(1−cosθ)  ⇒  解析 c2 = {C2_DIGA:.9f}   c4 = {C4_DIGA:.9f}")
    print(f"   b2 = c4/(12 c2) = {b2_d:.12f}     目标 −1/12 = {-1/12:.12f}")
    print(f"   偏差 = {abs(b2_d - (-1/12)):.2e}")
    ok1 = abs(b2_d - (-1/12)) < 1e-12

    print("\n[2] 若 T=0 形式确为 1−cos(θ/2)，它给出的 b2 是多少？")
    print("-" * 78)
    b2_c = taylor_b2(C2_CUSP, C4_CUSP)
    print(f"   f = A(1−cos(θ/2))  ⇒  解析 c2 = {C2_CUSP:.9f}   c4 = {C4_CUSP:.9f}")
    print(f"   b2 = {b2_c:.12f}     理论值 −1/48 = {-1/48:.12f}")
    print(f"   ⇒ 与 DIGA 的 −1/12 相差 {b2_d/b2_c:.6f} 倍")
    print("   ⇒ **b2 单独就能把『cusp 形』与『DIGA 形』分开，倍数 = 4**")
    ok2 = abs(b2_c - (-1/48)) < 1e-12 and abs(b2_d/b2_c - 4.0) < 1e-12

    print("\n[3] 三条陈述的独立性：构造反例")
    print("-" * 78)
    dev_d, _, _ = ratio_profile(f_diga)
    print(f"   A 在 DIGA 下成立：R(θ) 最大相对偏差 = {dev_d:.3e}  (≈0 ⇒ 常数)")

    f6 = lambda t: f_diga_plus6(t, B=0.05)
    # c2、c4 不受 θ⁶ 影响（θ⁶ 的 6 阶导才非零）
    b2_6 = taylor_b2(C2_DIGA, C4_DIGA)
    dev_6, mx6, mn6 = ratio_profile(f6)
    print(f"\n   反例1  f = A(1−cosθ) + 0.05·θ⁶ :")
    print(f"     解析 b2 = {b2_6:.12f}  （仍 = −1/12，因 c2、c4 未被改动）")
    print(f"     R(θ) 相对偏差 = {dev_6*100:.3f}%  （明显非常数）")
    print(f"     ⇒ **C 成立但 A 不成立** ⇒ C 不蕴含 A（C 只是必要条件）")
    ok3 = abs(b2_6 - (-1/12)) < 1e-12 and dev_6 > 1e-2

    f_b = lambda t: f_diga_sin2(t, B=0.5)
    dev_b, _, _ = ratio_profile(f_b)
    finite_all = all(abs(f_b(math.pi*i/200.0)) < 1e6 for i in range(0, 201))
    print(f"\n   反例2  f = A(1−cosθ) + 0.5·sin²θ :")
    print(f"     f 在 [0,π] 处处有限 ⇒ Z=exp(−Vf) 处处 >0 ⇒ B 成立  [{finite_all}]")
    print(f"     R(θ) 相对偏差 = {dev_b*100:.3f}%  ⇒ A 不成立")
    print(f"     ⇒ **B 成立但 A 不成立** ⇒ B 不蕴含 A（B 只是必要条件）")
    ok4 = finite_all and dev_b > 1e-2

    print("\n[4] 反向：A 是否蕴含 B 与 C ？")
    print("-" * 78)
    diga_nonneg = all((1.0 - math.cos(math.pi*i/400.0)) >= -1e-15 for i in range(0, 401))
    print(f"   A ⇒ B ：DIGA 形下 f(θ)=A(1−cosθ) ≥ 0 处处 ⇒ Z∈(0,1] ⇒ B 自动成立  [{diga_nonneg}]")
    print(f"   A ⇒ C ：[1] 已解析验证 b2 = −1/12 精确（偏差 {abs(b2_d-(-1/12)):.1e}）  [{bool(ok1)}]")
    print("   ⇒ **A 同时蕴含 B 和 C（A 是最强的一条）**")
    ok5 = diga_nonneg and ok1

    print("\n[5] 结论：三条不是三个独立证据")
    print("-" * 78)
    print("   蕴含关系：  A ⇒ B ,  A ⇒ C")
    print("   反向均不成立：  C ⇏ A（反例1） ,  B ⇏ A（反例2）")
    print("   ⇒ 该文在 T≈300 MeV 报告的『三条现象』，逻辑上是")
    print("      **一条强陈述（A）+ 两条由它推出的必要条件（B、C）**，")
    print("      而不是三个可互相独立的交叉验证。")
    print("   ⇒ 『Z(θ)>0』与『b2=−1/12 相容』都不能独立支撑『DIGA 已成立』；")
    print("      真正需要单独测的是 b2 的**数值本身**（系数），而该文没有给表。")

    print("\n[6] 该文原话 → 归属哪一条（只用正文，不读图）")
    print("-" * 78)
    rows = [
        ("T≳300 MeV 时 f/(1−cosθ) 几乎与 θ 无关", "A", "定性（『几乎』无阈值）"),
        ("T≳300 MeV 时 Z(θ) 对所有 θ 为正", "B", "定性"),
        ("T≳300 MeV 时 b2 与 DIGA 的 −1/12 相容", "C", "数值只在图中，无表"),
        ("Z(π)/Z(0) 在 T≲300 MeV 时『很小』", "¬B（弱）", "定性（『很小』无阈值）"),
        ("低温下 f(θ) 在某 θ 处 blows up", "¬B", "定性"),
    ]
    for txt, leg, level in rows:
        print(f"   {leg:<9} {level:<22} {txt}")

    print("\n[7] C1 给出的判据（可机器执行，无需读图也能写明形式）")
    print("-" * 78)
    print("   要在温度 T 上宣称『DIGA 已成立』，须同时满足：")
    print("     (i)   max_{θ∈[0,π]} |R(θ)/R(π/2) − 1| < ε_A   ← 强判据，ε_A 须**预先登记**")
    print("     (ii)  min_{θ∈[0,π]} Z(θ)/Z(0) > 0              ← 必要条件")
    print("     (iii) |b2 + 1/12| < ε_C                        ← 必要条件")
    print("   本仓库**不替作者选 ε_A、ε_C**（那是作者的自由度），只指出：")
    print("   **该文通篇未给任何 ε_A / ε_C ⇒『almost θ-independent』与")
    print("   『compatible with −1/12』均不可被第三方机器判定。** 这正是空档。")

    print("\n[8] 可判死形态（C1 的判死条件，预先登记）")
    print("-" * 78)
    print("   若将来有人（含本仓库）给出数值表，则以下任一情形即判『A 不成立于该 T』：")
    print("     · 存在 θ 使 |R(θ)/R(π/2) − 1| > ε_A")
    print("     · 存在 θ 使 Z(θ)/Z(0) ≤ 0（一阶/cusp 残留）")
    print("     · |b2 + 1/12| > ε_C")
    print("   若三项全过但仍无法排除『DIGA 是巧合』 ⇒ 须加第 (iv)：")
    print("     (iv)  b4 亦与 DIGA 预言相容（更高阶，需更精确数据）")

    print("\n" + "=" * 78)
    checks = [
        ("DIGA 闭式 ⇒ b2 = −1/12（解析精确）", ok1),
        ("cos(θ/2) 形 ⇒ b2 = −1/48，与 DIGA 恰差 4 倍", ok2),
        ("反例1：C 真而 A 假 ⇒ C ⇏ A", ok3),
        ("反例2：B 真而 A 假 ⇒ B ⇏ A", ok4),
        ("A 同时蕴含 B 与 C", ok5),
    ]
    allok = True
    for i, (name, ok) in enumerate(checks, 1):
        print(f"自检 {i}/{len(checks)}  {name}: {'PASS' if ok else 'FAIL'}")
        allok &= ok
    print(f"自检：{'PASS' if allok else 'FAIL'} {sum(1 for _,o in checks if o)}/{len(checks)}")
    return 0 if allok else 1


if __name__ == "__main__":
    raise SystemExit(main())
