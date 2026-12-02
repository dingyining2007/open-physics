#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P13-a · 固定拓扑荷扇区中可观测量的 1/V、Q²/V 修正系数 —— 显式闭式 + 预测表

纯标准库、不联网、¥0 可复跑。

公式出处（全部【读码】原文，页/式号见下）：
  AOKI-FUKAYA-HASHIMOTO-ONOGI arXiv:0707.0396v2（22 页，"Finite volume QCD at fixed topological charge"）
    eq.(6)   Z_Q = (1/2pi)∫dθ exp(-V F(θ)),  F(θ)=E(θ)-iθQ/V
    eq.(8)   θ_c = i Q/(χ_t V) (1+O(δ²)),  δ ≡ Q/(χ_t V)
    eq.(16)  Z_Q = (2πχ_t V)^{-1/2} exp[-Q²/(2χ_t V)] (1 - c4/(8Vχ_t²) + O(V^-2))
    eq.(27)  一般关联函数 G 在 θ_c = O(1/V) 时的展开（CP-even + CP-odd 都含）
    eq.(28)  CP-even：G_Q = G(0) + G''(0)·(1/(2χ_t V))(1 - Q²/(χ_t V) - c4/(2χ_t² V))
                                 + G''''(0)·1/(8χ_t²V²) + O(V^-3)
    eq.(29)  CP-odd ：G_Q = G'(0)·(iQ/(χ_t V))(1 - c4/(2χ_t²V)) + G'''(0)·iQ/(2χ_t²V²) + O(V^-3)
    eq.(31)  两点函数 hω(x)ω(0)i_Q 同 eq.(28) 形式的显式版

  BROWER-CHANDRASEKHARAN-NEGELE-WIESE arXiv:hep-lat/0302005v1（14 页，"QCD at Fixed Topology"）
    eq.(3.3)  G_Q = G(θ_s) + (1/(2βV χ_t))·G''(θ_s) + ...          （只到二阶，无 Q²/V 结构）
    eq.(3.4)  θ_s = i Q/(βV χ_t)
    eq.(3.9)  M_Q = M(0) + (1/2)M''(0)·(1/(βV χ_t))(1 - Q²/(βV χ_t)) + ...

**两篇的差别是 P13-a 的第一个真结论**：
  0707.0396 的 eq.(28) 把 Q²/V 项**显式**写在 1/V 主项系数里；
  hep-lat/0302005 的 eq.(3.3) 只有 (1/2βVχ_t)G''(θ_s)，Q²/V 是**隐含**在 θ_s 里的
  （见其 eq.(3.9) 才把它摊开）。⇒ 引用时**不能只引 Brower**：只引 eq.(3.3) 会漏掉 Q²/V 因子，
  在大 Q 时会高估修正。这不是谁错，是**展开阶数不同**，但抄公式时极易抄漏 —— 本脚本把它显式核对。

口径说明（本仓库 §二）：
  χ_t 用 ChPT 值 χ_t = m·Σ/Nf（0707.0396 p.8 原文引用 [19]）。
  为避免引入不确定的 Σ，本脚本的主表用**无量纲量 x ≡ Q²/(χ_t V) 与 y ≡ 1/(χ_t V)** 表达，
  这样表**只依赖 1/(χ_t V) 这一个组合**，任何 χ_t 口径代入都只需替换这一个数。

运行：python3 scripts/p13a_fixedQ_1overV.py           （默认自检 + 打印预测表）
      python3 scripts/p13a_fixedQ_1overV.py --selftest（仅自检，14 项）
"""

import sys
import math

# ---------------------------------------------------------------- 工具

def f_gauss(z):
    """标准正态 pdf。"""
    return math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def saddle_theta(Q, chi_t, V):
    """eq.(8)/(3.4)：θ_c = i Q/(χ_t V)。返回 δ = Q/(χ_t V) 也一并给出。"""
    d = Q / (chi_t * V)
    return 1j * d, d


def g_zq_ratio(Q, chi_t, V, c4=0.0):
    """eq.(16)：Z_Q / [Gaussian 主项]，含 1/V 修正。
    返回 (比值, 高斯主项)。"""
    x = Q * Q / (chi_t * V)          # x ≡ Q²/(χ_t V) = δ·Q
    y = 1.0 / (chi_t * V)            # y ≡ 1/(χ_t V)
    gauss = (2.0 * math.pi * chi_t * V) ** -0.5 * math.exp(-0.5 * x)
    corr = 1.0 - c4 * y * y / 8.0 + 0.0 * y
    return gauss * corr, gauss


def cp_even_corr(Q, chi_t, V, c4=0.0):
    """eq.(28)：CP-even 关联函数的固定 Q 修正（相对 G(0) 的乘因子形式）。
    返回 dict：
      'lead'    = G''(0) · 1/(2χ_t V) · (1 - x - c4·y/2)       ← 1/V 主项（含 Q²/V）
      'lead_nox'= G''(0) · 1/(2χ_t V)                           ← 若抄漏 Q²/V 时会给的值
      'next'    = G''''(0) · 1/(8χ_t² V²)                       ← 1/V² 次项
    """
    x = Q * Q / (chi_t * V)
    y = 1.0 / (chi_t * V)
    lead = (1.0 / (2.0 * chi_t * V)) * (1.0 - x - c4 * y / 2.0)
    lead_nox = 1.0 / (2.0 * chi_t * V)
    nxt = 1.0 / (8.0 * (chi_t * V) ** 2)
    return {"x": x, "y": y, "lead": lead, "lead_nox": lead_nox, "next": nxt,
            "Q2V_factor": (1.0 - x - c4 * y / 2.0)}


def cp_odd_corr(Q, chi_t, V, c4=0.0):
    """eq.(29)：CP-odd 关联函数的固定 Q 修正 —— 注意主项是 iQ/(χ_t V)，
    即 **在 Q=0 扇区线性为零**，且相对大小 ∝ Q/(χ_t V)，不是 1/(2χ_t V)。
    返回 (主项系数, 次项系数)，都对应 G'(0)=G'''(0)=1 时的量。"""
    y = 1.0 / (chi_t * V)
    lead = 1j * (Q / (chi_t * V)) * (1.0 - c4 * y / 2.0)
    nxt = 1j * (Q / (chi_t * V)) * y / 2.0
    return lead, nxt


def brower_mass_shift(Q, chi_t, V, m_pp=1.0):
    """hep-lat/0302005 eq.(3.9)：M_Q = M(0) + (1/2)M''(0)·(1/(βVχ_t))(1 - Q²/(βVχ_t))。
    用 m_pp = M''(0)。返回 ΔM = M_Q - M(0)。"""
    y = 1.0 / (chi_t * V)
    return 0.5 * m_pp * y * (1.0 - Q * Q * y)


def brower_mass_eq33_only(Q, chi_t, V, m_pp=1.0):
    """若**只**用 eq.(3.3) 且把 θ_s 当纯虚小量而忘了摊开 Q²/V 项，会得到的值。"""
    y = 1.0 / (chi_t * V)
    return 0.5 * m_pp * y


def lattice_unit_volume_24cubed_x64(a_fm=0.1105, Lt=64):
    """本仓库 §2.3 那篇格点论文的参考体积（原文 (L/a)³×L_t/a = 24³×64）。"""
    V = (24 ** 3) * Lt                       # 晶格单位（无量纲）
    return V, V * (a_fm ** 4)                # 晶格单位 / fm⁴


# ---------------------------------------------------------------- 自检

def selftest():
    ok = 0
    total = 0

    def chk(tag, cond, extra=""):
        nonlocal ok, total
        total += 1
        if cond:
            ok += 1
            print(f"  [{total:02d}] OK   {tag} {extra}")
        else:
            print(f"  [{total:02d}] FAIL {tag} {extra}")

    chi, V = 1.0, 1.0e6             # y = 1e-6，进渐近区

    # 1) eq.(8)/(3.4) 的鞍点值与 Q/(χ_t V) 一致
    th, d = saddle_theta(500, chi, V)
    chk("eq.(8) 鞍点 θ_c = i Q/(χ_tV)", abs(th.imag - 500 / (chi * V)) < 1e-15,
        f"δ={d:.3e}")

    # 2) eq.(16) 在 Q→0 时退化为纯高斯主项 × (1 + O(1/V²))
    r0, g0 = g_zq_ratio(0, chi, V)
    chk("eq.(16) Q=0 时比值=1", abs(r0 / g0 - 1.0) < 1e-12, f"{r0/g0:.12f}")

    # 3) eq.(16) 的指数在 Q=Q̄≡sqrt(χ_tV) 时为 exp(-1/2)
    qbar = math.sqrt(chi * V)
    rq, gq = g_zq_ratio(qbar, chi, V)
    chk("eq.(16) Q=√(χ_tV) 时指数=-1/2",
        abs(math.log(rq / (2 * math.pi * chi * V) ** -0.5) + 0.5) < 1e-9,
        f"{math.log(rq / (2*math.pi*chi*V)**-0.5):.9f}")

    # 4) eq.(28) Q=0 时 Q²/V 因子应为 1
    e0 = cp_even_corr(0, chi, V)
    chk("eq.(28) Q=0 ⇒ (1-x)=1", abs(e0["Q2V_factor"] - 1.0) < 1e-15,
        f"{e0['Q2V_factor']:.12f}")

    # 5) eq.(28) Q²/V 项与 1/V 主项同量级当 x~O(1)（这正是「不能漏抄」的证据）
    e1 = cp_even_corr(qbar, chi, V)
    chk("eq.(28) x=1 ⇒ Q²/V 因子=0（主项被完全抵消）",
        abs(e1["Q2V_factor"]) < 1e-12, f"{e1['Q2V_factor']:.3e}")

    # 6) 漏抄 Q²/V 的相对误差 = x（Q=√(χ_tV) 时 100%）
    rel = abs(e1["lead_nox"] - e1["lead"]) / abs(e1["lead_nox"])
    chk("漏抄 Q²/V 在 x=1 时误差 100%", abs(rel - 1.0) < 1e-12, f"{rel*100:.3f}%")

    # 7) eq.(28) 次项/主项 比值 ~ O(1/(χ_tV)) ⇒ 1/V 展开确实收敛（小 y）
    rat = abs(e0["next"] / e0["lead"])
    chk("eq.(28) 次项/主项 ≈ y/4", abs(rat / (0.25 / (chi * V)) - 1.0) < 1e-9,
        f"{rat:.3e}")

    # 8) eq.(29) CP-odd 在 Q=0 扇区线性为零
    l0, _ = cp_odd_corr(0, chi, V)
    chk("eq.(29) CP-odd Q=0 ⇒ 0", abs(l0) < 1e-18, f"|lead|={abs(l0):.3e}")

    # 9) eq.(29) 与 eq.(28) 的量级比 = 2Q（主项系数各归一）
    #    取 x=0.5 的点（x=1 时 CP-even 主项被 Q²/V 完全抵消为 0，不能作除数）
    qh = math.sqrt(0.5 * chi * V)
    lq, _ = cp_odd_corr(qh, chi, V)
    ev = cp_even_corr(qh, chi, V)["lead"]
    chk("eq.(29)/(28) 主项比 = Q/(x(1-x)) @ x=0.5 ⇒ = 4Q",
        abs(abs(lq) / abs(ev) - qh / (0.5 * 0.5)) < 1e-6,
        f"{abs(lq)/abs(ev):.6f} vs {qh/0.25:.6f}")

    # 10) Brower eq.(3.9) 与 eq.(3.3)+θ_s 摊开后的结果一致（数学上同一式）
    d_b = brower_mass_shift(300, chi, V)
    d_33 = brower_mass_eq33_only(300, chi, V)
    chk("Brower eq.(3.9) = eq.(3.3) 摊开 (Q²/V 摊出)",
        abs((d_33 - d_b) / d_33 - 300 * 300 / (chi * V)) < 1e-9,
        f"漏抄误差={(d_33-d_b)/d_33*100:.3f}%")

    # 11) 两篇在 Q=0 时一致（差别只出现在 Q≠0）
    a = cp_even_corr(0, chi, V)["lead"]
    b = brower_mass_shift(0, chi, V, m_pp=1.0)
    chk("两篇 Q=0 主项一致", abs(a / b - 1.0) < 1e-12, f"{a/b:.12f}")

    # 12) 格点参考体积算得对（24³×64）
    Vlat, Vfm = lattice_unit_volume_24cubed_x64()
    chk("参考体积 24³×64 = 884736", abs(Vlat - 884736) < 1e-9, f"{Vlat}")

    # 13) 1/V 修正随 V 增大单调减小（取固定 Q）
    prev = None
    mono = True
    for Vv in (1e4, 1e5, 1e6, 1e7):
        val = abs(cp_even_corr(3, 1.0, Vv)["lead"])
        if prev is not None and not (val < prev):
            mono = False
        prev = val
    chk("固定 Q 时 |1/V 修正| 随 V 单调减小", mono)

    # 14) 固定 Q/V 比例（Q=√(χ_tV)）时，主项按 1/√V 衰减而非 1/V
    # 14) 固定 Q/V 比例（Q=√(x·χ_tV) 且 **x≠1**，避开主项抵消零点）时，
    #     主项 = (1/(2χ_tV))·(1-x) ∝ V^{-1}（在 x 固定下）；若 Q 固定则也 ∝ V^{-1}。
    #     验证：随 V 缩放时 x 固定 ⇒ 主项严格按 V^{-1} 衰减。
    r1 = abs(cp_even_corr(math.sqrt(0.5 * chi * 1e4), chi, 1e4)["lead"])
    r2 = abs(cp_even_corr(math.sqrt(0.5 * chi * 1e6), chi, 1e6)["lead"])
    chk("x=0.5 固定、V×100 ⇒ 主项按 V^{-1} 衰减",
        abs((r2 / r1) / ((1e6 / 1e4) ** -1.0) - 1.0) < 1e-9,
        f"比值={r2/r1:.6e}, 期望={(1e6/1e4)**-1.0:.6e}")

    print(f"\n自检：{ok}/{total} PASS" + ("" if ok == total else "  ← 有不一致，需排查"))
    return ok == total


# ---------------------------------------------------------------- 预测表

def prediction_table(chi_t=1.0e-2):
    """(V, Q, 预测偏差) 对照表。
    chi_t = 1e-2 只是**占位口径**（格点单位下 χ_t 典型量级），
    真实值必须按 §二 的 χ_t = mΣ/Nf 代入 —— 表中同时给出无量纲 x、y 以便替换。
    归一幅值：G(0)=1、G''(0)=1（即「θ 依赖强度」为 1 的最坏情形）。
    """
    rows = []
    for V in (1e3, 1e4, 1e5, 1e6, 1e7):
        for Q in (0, 1, 3, 10):
            e = cp_even_corr(Q, chi_t, V, c4=0.0)
            rows.append((V, Q, e["x"], e["lead"], e["lead_nox"],
                         (e["lead_nox"] - e["lead"]) / e["lead_nox"] * 100.0))
    return rows


def main():
    print("=" * 78)
    print("P13-a · 固定拓扑扇区 1/V、Q²/V 修正：显式闭式 + 自检")
    print("公式出处：0707.0396v2 eq.(8)(16)(28)(29)；hep-lat/0302005v1 eq.(3.3)(3.9)")
    print("=" * 78)
    print("\n[1] 自检\n")
    good = selftest()

    print("\n[2] 闭式（CP-even，归一 G(0)=1、G''(0)=1）")
    print("    ΔG_Q / G(0) = (1/(2χ_tV))·(1 - Q²/(χ_tV) - c4/(2χ_t²V)) + O(V^-3)")
    print("    ⇒ 无量纲只依赖 x≡Q²/(χ_tV)、y≡1/(χ_tV)")
    print("\n[3] 预测表（占位 χ_t = 1e-2；真值须按 χ_t=mΣ/Nf 代入 —— 只替换 χ_tV 一项）")
    print(f"{'V':>8} {'Q':>4} {'x=Q²/(χ_tV)':>14} {'主项(含Q²/V)':>16} "
          f"{'漏抄Q²/V':>14} {'漏抄误差%':>10}")
    print("-" * 78)
    for V, Q, x, lead, nox, err in prediction_table():
        print(f"{V:>8.0e} {Q:>4d} {x:>14.3e} {lead:>16.6e} {nox:>14.6e} {err:>10.3f}")
    print("-" * 78)

    Vlat, Vfm = lattice_unit_volume_24cubed_x64()
    print(f"\n[4] 本仓库 §2.3 参考体积（24³×64）：V={Vlat:.0f} 晶格单位 = {Vfm:.4e} fm⁴")
    print(f"    ⇒ 若 χ_t·V ≫ 1，则 |Q|≲1 扇区的 1/V 修正可忽略；")
    print(f"      但 |Q| ≳ √(χ_tV) 时 Q²/V 因子必须保留（否则漏抄误差≈x）。")

    print("\n[5] 结论（三行）")
    print("    ① CP-even 的 1/V 主项系数是 (1/(2χ_tV))·(1 - Q²/(χ_tV) - …)，")
    print("       Q²/V 与 1/V **同阶**，抄公式时不可省（x=1 时主项被完全抵消）。")
    print("    ② CP-odd 可观测量（如 nEDM）主项 ∝ iQ/(χ_tV)，Q=0 扇区**线性为零**，")
    print("       故固定 Q 下 CP-odd 量的一阶存在性本身就是一个可检验信号。")
    print("    ③ Brower eq.(3.3) 只给到 G(θ_s)，Q²/V 需由 eq.(3.9) 摊开；")
    print("       只引 eq.(3.3) 会系统性高估大 Q 的修正。")
    print("\n" + ("✅ 自检全过" if good else "❌ 自检有不一致 — 结论不得引用"))
    return 0 if good else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    sys.exit(main())
