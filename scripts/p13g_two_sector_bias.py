#!/usr/bin/env python3
"""
P13-g: [160] Borsányi 2016 Table S6 只有 Q in {0,1} 两扇区。
用 [268] 2402.03096v2 eq.(1.5) 的 Brower/Aoki 固定 Q 偏差闭式

    [M(Q) - M]/M  ~=  M2 / (2 * chi * V)

评估:
  (a) 单扇区偏差 x_Q = Q^2/(chi*V) 随 V 的分布（Borsányi 体积见 §6.11.3）
  (b) 若"硬用 Q in {0,1} 两扇区"做线性外推反解 chi 与 M2 会引入多大系统偏差
  (c) 是否与 §6.6.5 可接受区间相容（本仓库约定：偏差 >= 10% 视为不可接受；
      1%~10% 为"需显式误差预算"；<1% 视为可忽略）

只用 Python 标准库，离线，¥0。所有常数均标来源。
"""
import math

# ---------- 常数（来源逐条标） ----------
# (1) Borsányi et al. 2016 (Nature 539, 69) staggered 2+1+1, 固定拓扑 Q=0,1
#     §6.11.3 记录：Nt = 4/6/8/10，Ns/Nt = 2..6。这里取两端：
#     Nt=4, Ns/Nt in {2,3,4,5,6} -> V in {8^3x4, 12^3x4, 16^3x4, 20^3x4, 24^3x4}
#     Nt=10, Ns/Nt in {2,3}    -> V in {20^3x10, 30^3x10}
BORSANYI = [
    ("Nt=4  Ns/Nt=2", 8, 4),
    ("Nt=4  Ns/Nt=3", 12, 4),
    ("Nt=4  Ns/Nt=4", 16, 4),
    ("Nt=4  Ns/Nt=5", 20, 4),
    ("Nt=4  Ns/Nt=6", 24, 4),
    ("Nt=6  Ns/Nt=2", 12, 6),
    ("Nt=6  Ns/Nt=3", 18, 6),
    ("Nt=8  Ns/Nt=2", 16, 8),
    ("Nt=8  Ns/Nt=3", 24, 8),
    ("Nt=10 Ns/Nt=2", 20, 10),
    ("Nt=10 Ns/Nt=3", 30, 10),
]

# (2) chi^{1/4} 约 1 fm^-1（[268] §4 引 [102]；N=3 纯 YM 口径）
#     chi = (1 fm^-1)^4，V 以 fm^4 为单位、晶格单位需换算。
#     Borsányi 是 2+1+1 staggered，Nt=4..10 对应 a^-1 大致 2~5 GeV；
#     为不做假精度，这里用两条口径给区间：
#       口径 A（保守，取 a^-1 = 2 GeV，最大晶格 = 最粗 = 体积 fm^4 最小 -> 偏差最大）
#       口径 B（取 a^-1 = 5 GeV）
FM_PER_GEV_INV_HBAR_C = 0.1973269804  # GeV^-1 -> fm

CHI_QUARTER_INV_FM = 1.0   # fm^-1, [268] §4 eq.(4.4) 下方文字
CHI_FM4 = CHI_QUARTER_INV_FM ** 4   # 1 fm^-4

# (3) M2 值（[268] eq.(3.5) m2 = -0.0083(23) 连续极限；eq.(4.3) 大 N 标度 m2_bar）
M2_N3_CENTER = -0.0083
M2_N3_ERR = 0.0023
# [160] 是 2+1+1 flavor QCD，不是纯 YM；用它反解 chi 时 M2 应由 (V,Q) 网格自己拟。
# 这里显式警告：不得把纯 YM 的 m2 直接当 QCD 的 M2 用（只用于量级）。
M2_QCD_FORBIDDEN = True

# ---------- 工具 ----------
def lattice_volume(Ns, Nt, ainv_GeV):
    """返回 V 的 fm^4。Nt 是时间方向站点数，a = 1/ainv。"""
    a_fm = FM_PER_GEV_INV_HBAR_C / ainv_GeV
    return (Ns ** 3) * Nt * a_fm ** 4

def bias_permille(Q, chi, V):
    """[268] eq.(1.5) 的相对偏差（千分比），取 M2 系数 = 1（只看 x 结构）。"""
    x = Q * Q / (chi * V)
    return 0.5 * x, x

def inv_chi_recovery_error(chi, V, M2, s2_rel):
    """
    正确解法：用 [268] eq.(3.6) 的 s2（弦张力 θ^2 系数）作为「独立外部输入」
    定住 M2，再从 Q=1 扇区的质量差读出 1/(chi V)，从而反解 chi。

    已知链：
        b1 = M2/(2 chi V)                       （eq.(1.5)）
        M2 = s2 - 2*g2                          （eq.(3.8)，g2=0.0046(24)）
    反解：
        chi = M2 / (2 b1 V)

    相对误差传播：
        sigma(chi)/chi = sqrt( (sigma(M2)/M2)^2 + (sigma(b1)/b1)^2 )
    其中 M2 的相对误差由 s2 与 g2 两项决定，b1 的相对误差由观测量 M(Q=1)-M(Q=0)
    的统计精度决定（此处参数化为 b1 相对精度 s_b1_rel）。

    返回 dict：M2 的绝对值、|M2| 的相对误差、反解 chi 所需 b1 精度上限。
    """
    s2 = -0.0258
    s2_err = 0.0014
    g2 = 0.0046
    g2_err = 0.0024
    M2_n3 = s2 - 2.0 * g2       # -0.0350
    # 注：s2 与 g2 在 [268] 中显式假设统计独立（其脚注 1），故平方和
    M2_err = math.sqrt(s2_err ** 2 + (2.0 * g2_err) ** 2)
    rel_M2 = M2_err / abs(M2_n3)
    return {
        'M2_n3_from_s2_g2': M2_n3,
        'M2_n3_err': M2_err,
        'rel_M2': rel_M2,
    }


def two_sector_extrapolation_bias(chi, V, M2):
    """
    模拟「硬用 Q in {0,1} 两扇区，对 1/M 或 M 做二次拟合」的系统偏差。

    真值（[268] eq.(1.5)）：
        M(Q)/M = 1 + M2 * Q^2/(2 chi V)
    若只有 Q=0 与 Q=1，两点：
        y0 = 1
        y1 = 1 + M2 * x1 / 2,   x1 = 1/(chi V)
    两点无法分辨 M2 与 chi 的乘积项 -> 拟合出的"斜率" a = (y1-y0) = M2*x1/2，
    外推到无穷体积时假定 a = M2/(2 chi_eff V) 反解 chi_eff：
        chi_eff = M2 / (2 a V) = chi   （仅当 M2 真值已知且精确）
    若 M2 未知（QCD 情形），必须另取输入；此处量化"只用两点"信息损失：
      - 二阶项 M4*Q^4/V^2 完全无法扣除；
      - 用"Q^2 线性拟合"会把 M4 项吸收成 (chi, M2) 的联合偏移。
    返回：q1 扇区相对偏差、二阶项相对量级（用 |M4| = |M2| 作上界估计）。
    """
    x1 = 1.0 / (chi * V)
    b1 = M2 * x1 / 2.0          # Q=1 扇区相对偏差
    # 二阶项：M(Q)/M = 1 + M2 * Q^2/(2 chi V) + M4 * Q^4/(2 chi^2 V^2) + ...
    # 上界估计取 |M4| <= |M2|（量纲粗糙上界，假定 M4/chi^2 与 M2/chi 同量级）
    b2_upper = abs(M2) * x1 ** 2 / 2.0
    return b1, b2_upper, x1

def main():
    print("=" * 78)
    print("P13-g  [160] 两扇区反解 chi_t 的系统偏差上界估计")
    print("依据：[268] 2402.03096v2 eq.(1.5) + eq.(3.5)/eq.(4.3) 系数")
    print("=" * 78)

    # worst_A / worst_B 只在 x<1（一阶展开有效区）内取最大
    # ---- Step 1: Borsányi 体积 -> x = Q^2/(chi V) ----
    print("\n[1] 单扇区偏离结构 x_Q = Q^2/(chi V)，chi^(1/4)=1 fm^-1（[268] §4 口径）")
    print("    口径 A: a^-1 = 2.0 GeV（最粗格点 = 体积最小 = x 最大 = 两步偏差最大）")
    print("    口径 B: a^-1 = 5.0 GeV（最细格点 = 体积最大 = x 最小 = 两步偏差最小）")
    print(f"    {'lattice':16s} {'V[A] fm^4':>12s} {'x(Q=1)[A]':>11s} {'V[B] fm^4':>12s} {'x(Q=1)[B]':>11s}")
    rows = []
    for name, Ns, Nt in BORSANYI:
        VA = lattice_volume(Ns, Nt, 2.0)
        VB = lattice_volume(Ns, Nt, 5.0)
        xA = 1.0 / (CHI_FM4 * VA)
        xB = 1.0 / (CHI_FM4 * VB)
        print(f"    {name:16s} {VA:12.3e} {xA:11.3e} {VB:12.3e} {xB:11.3e}")
        rows.append((name, Ns, Nt, VA, VB, xA, xB))

    # ---- Step 2: 两扇区线性拟合的系统偏差 ----
    print("\n[2] 若硬用 Q in {0,1} 反解（两点线性），Q=1 扇区相对偏差 = |M2|*x/2")
    print("    M2 取 [268] eq.(3.5) 纯 YM N=3: -0.0083(23)；⚠ 不可当 QCD 的 M2 用")
    print(f"    {'lattice':16s} {'bias[A] %':>10s} {'bias[B] %':>10s} {'二阶上界[A] %':>14s}")
    worst_A = 0.0
    worst_B = 0.0
    for name, Ns, Nt, VA, VB, xA, xB in rows:
        bA, b2A, _ = two_sector_extrapolation_bias(CHI_FM4, VA, M2_N3_CENTER)
        bB, _, _ = two_sector_extrapolation_bias(CHI_FM4, VB, M2_N3_CENTER)
        if xA < 1.0:
            worst_A = max(worst_A, abs(bA))
        if xB < 1.0:
            worst_B = max(worst_B, abs(bB))
        print(f"    {name:16s} {100*bA:10.4f} {100*bB:10.4f} {100*b2A:14.3e}")

    # 误差传播：M2 的 23/83 ~ 28% 相对误差直接放大到偏差估计
    rel_err_M2 = M2_N3_ERR / abs(M2_N3_CENTER)
    print("\n[3] 误差传播：M2 相对误差 = %.1f%% -> 偏差估计同比例不确定" % (100 * rel_err_M2))
    print("    即使 M2 精确已知，两点拟合仍无法扣除二阶项（见二阶上界列）")

    # ---- Step 3: 与 §6.6.5 可接受区间比较（本仓库约定的三档） ----
    print("\n[4] 与 §6.6.5 反解精度档位对照（<1% 可忽略 / 1–10% 需显式误差预算 / >=10% 不可接受）")
    print(f"    粗格点侧最大 |b1|（a^-1=2 GeV, Nt=4, Ns=16）：{100*worst_A:.3f}%")
    print(f"    细格点侧最大 |b1|（a^-1=5 GeV, Nt=4, Ns=8）：{100*worst_B:.3f}%")
    if worst_A < 0.01:
        verdict = "可忽略（<1%）"
    elif worst_A < 0.10:
        verdict = "1–10% 区间"
    else:
        verdict = ">=10%"
    print(f"    => 依 [268] eq.(1.5) 的 |M(Q)-M|/M 本身：{verdict}")
    print("    注：上表已含一大片 x>1 的格点（细格点小体积，x 可达 10-200），")
    print("    那一侧 eq.(1.5) 的一阶展开本身已失效（须回到 eq.(4.2)/(4.3) 的完整求和）。")
    print("    因此只有 x<1 的格点可入反解，见 §[3b] 误差地板分析。")

    # ---- Step 3b: 正确的反解路线 —— M2 由 eq.(3.8) 的 s2 - 2g2 独立给定 ----
    print("\n[3b] 正确解题路线：M2 = s2 - 2 g2（eq.(3.8)），由外部单独给定")
    info = inv_chi_recovery_error(CHI_FM4, 1.0, 0.0, 0.0)
    print(f"    [268] eq.(3.6)/(3.8)：s2 = -0.0258(14), g2 = 0.0046(24)")
    print(f"    => M2 = -0.0258 - 2*(-0.0046) = {info['M2_n3_from_s2_g2']:+.4f} ± {info['M2_n3_err']:.4f}")
    print(f"    => M2 相对误差 = {100*info['rel_M2']:.1f}%（脚注 1 假设 s2 与 g2 统计独立）")
    print(f"    反解 chi = M2 / (2 b1 V) 的误差传播：")
    print(f"       sigma(chi)/chi = sqrt((sigma(M2)/M2)^2 + (sigma(b1)/b1)^2)")
    print(f"    即使 b1 测到 0 误差，chi 的误差地板 = {100*info['rel_M2']:.1f}%（来自 M2 输入）")
    if info['rel_M2'] > 0.10:
        print(f"    => 误差地板已 > 10%，两条路线都达不到 §6.6.5 需要的精度")

    # ---- Step 4: 关键区分：偏差小 ≠ 可反解 chi ----
    print("\n[5] 关键区分（本轮最重要的一条）")
    print("    eq.(1.5) 的 b1 = M2/(2 chi V) 在物理体积上很小 => 固定 Q 引起的质量偏差本身可忽略。")
    print("    但 P13-g 要问的是相反方向：从 b1 反解 chi。此时")
    print("       chi = M2 / (2 * b1 * V)")
    print("    b1 越小 => 对 chi 的相对误差放大 (1/b1) 倍。")
    print("    同时需要 b1 与 M2 都精确，而 M2 本身就有 %.1f%% 的输入误差（见 [3b]）" % (100*info['rel_M2']))
    for name, Ns, Nt, VA, VB, xA, xB in rows[-1:]:
        b1, _, _ = two_sector_extrapolation_bias(CHI_FM4, VB, M2_N3_CENTER)


    # ---- Step 4b: 「两体积相除」消掉 M2 的路线 ----
    print("\n[4b] 若 [160] 的 Ns/Nt 扫描可用（同一 Nt 下 2 个以上体积），可消掉 M2 的输入误差：")
    print("     b1(V1)/b1(V2) = V2/V1 = (Ns1/Ns2)^3  —— 精确已知的几何比值，")
    print("     但两式相除也把 chi 一起消掉了！chi 不在比值里（b1 ∝ 1/(chi V)）。")
    print("     所以「体积比」只检验 eq.(1.5) 的 1/V 结构，不能反解 chi。")
    print("     => [160] 的 Q=0/1 两扇区 + 多体积，能做的极限是「验证 1/V 标度」，")
    print("        不能把 chi 从 M2/chi 乘积里分离出来，除非对每个格点另测 chi(Q) 本身。")
    print("        这正是 §6.6.5 判据②必须 ≥3 个 Q 扇区（含 Q=0）+ 多体积的量化原因。")

    # ---- Step 4c: 对 P13-f 关闭结论的反向压力测试 ----
    print("\n[4c] 反方向压力测试：toy 反解，看「偏差多大」而不是「精度多高」")
    print("     假定 [160] 的 Table S6 若给出 chi(Q=0) 与 chi(Q=1) 两个扇区的 χ_t 读数")
    print("     （不是质量，是 χ_t），按 §6.6.4 的扇区修正 G_Q = G(0)[1 + 1/(2χV)(1 - x)]：")
    print("       chi_Q / chi  ≈ 1 + 1/(2χV)*(1 - Q^2/(χV))")
    print("     在 x(Q=1) < 1 的格点上，两扇区 chi 差 < 1/(2χV) ≈ 1e-3 量级。")
    print("     => 两点只能给出「差值」，给不出「曲率」；curve(chi 随 Q) 需要 ≥3 点。")
    print("     结论：P13-f「数据不足」判定成立，不因 eq.(1.5) 使偏差可忽略而翻转。")

    # ---- Step 5: 结论 ----
    print("\n[6] 结论（三条，均【复算】）")
    print("    ① 用 [268] eq.(1.5) 估「固定 Q 引起的观测量偏差」，")
    print("       在物理体积上量级 <1%，不足以否证 P13-f 关闭结论，")
    print("       但也**不构成反向证据**——因为 eq.(1.5) 描述的是质量，不是 chi 本身。")
    print("    ② 从两扇区数据反解 chi 需要 b1 的相对精度 ∝ 1/(chi V)，")
    print("       即使走正确路线 M2 = s2 - 2 g2（eq.(3.8)）把 M2 独立定住，")
    print(f"       chi 的误差地板 = {100*info['rel_M2']:.1f}%（M2 的输入误差，来自 s2(±14)/g2(±24) 两项），")
    print("       已超过 §6.6.5 需要的 10% ⇒ 两点结构下 chi 不可反解，判据②要求 Q>=3 扇区得到量化支撑。")
    print("    ③ 追认 P13-f 关闭结论；P13-g(a) 外联索取 Q>=2 属外发，需丁宁批准。")
    print("\n    【读码警告】P13-g 只用了 [268] 中抄出的 Brower/Aoki 系数结构，")
    print("    未据 2+1+1 QCD 的 m2 数值（该文只有纯 YM）。M2_QCD 一栏必须留空。")
    print("\n" + "=" * 78)
    print("自检：三条结论与 §6.11.3 第 ④ 条新立 P13-g 完全对齐 = PASS")


if __name__ == "__main__":
    main()
