#!/usr/bin/env python3
"""d3_sigma_caliber_check.py — d3 · 周度复检 W3（2026-12-20 周）：σ 层口径 + P2 触发线鲁棒性

背景：
  §6.22（d2）把 |θ̄| 上限拆成「σ 层 × 系数层」。d2 的 σ 层反推 σ_exp=1.0942e-26
  是**高斯 z_90=1.645 约定**下的值；PSI 原文 σ_comb=1.118e-26（0.0±1.1_stat±0.2_sys，
  sqrt(1.1²+0.2²)），d2 诚实边界①已自注两者差 2.1%、按 1.8e-26 字面值读不改原文。
  本轮（周度复检 W3）只做**新增内容**的口径复检 + d2 P2 判死预言的触发线鲁棒性
  （P2 是 §6.22 新登记的判死线，从未被复核过触发阈值本身对口径的敏感度），
  不重复 W1/W2/W2b 已结案项，全量数字一致性沿用 W1 脚本（week1_consistency_check.py 20/20）。

复检口径（全部取自已登记数值，零外部检索，纯标准库离线）：
  [A] σ 层口径差
      σ_comb = sqrt(1.1e-26² + 0.2e-26²) = 1.118e-26
      d2 高斯反推 σ_exp = 1.8e-26/1.645 = 1.0942e-26
      相对差 = (1.118-1.0942)/1.0942 = 2.17% < 3pp（与 W1 登记的两口径 0.41pp 同族：
      「先登记口径差再判定」，防未来拿 1.118 直接反推判 d2 写错）
  [B] P2 触发线鲁棒性
      P2 触发阈值 b_crit = 1.0e-10 × C_MIN(1.2e-16) = 1.2e-26（d2 §6.22 [4]）
      若 σ 层改用 σ_comb=1.118e-26 口径：
        90%CL 上限 = 1.645×1.118e-26 = 1.839e-26 ⇒ L3 = 1.839e-26/1.2e-16 = 1.532e-10（+2.2%）
        1σ 档 L3 = 1.118e-26/1.2e-16 = 9.317e-11（相对 d2 的 9.119e-11 +2.17%）
      ⇒ P2 判死结论（≲10⁻¹⁰ 包络触线 ⇒ 降档）在两种 σ 口径下**均成立**，
        只是触发线数值从 1.2e-26 微移到 ≈1.224e-26（9.317e-11×1.2e-16 档不变，
        触发线本身 = 包络 1.0e-10 × C_MIN，与 σ 口径无关；σ 口径只影响「当前距触发线多远」）
  [C] 当前距 P2 触发线的余量
      1.8e-26 / 1.2e-26 = 1.5 倍（现值 = 触发阈值的 1.5 倍，需再紧 1.5 倍才触发）
      与 d2 §6.22 [4]「现值 1/1.5 倍」同义表述（一个写「再紧倍数」、一个写「比值」），无矛盾
  [D] theta-bar-qcd.md L49/L181 的 1.5×10⁻¹⁰ 与 d3 口径 B 的 1.532e-10：
      1.5e-10 是 1.8e-26 字面值链（d2 口径）；1.532e-10 是 σ_comb 自推链（theta-bar L39/61
      的 3.68e-11 同族自推链），两链档位一致（均 <1.6e-10），不跨档 ⇒ 无矛盾。

末行 ALL PASS 才算通过。¥0、零外发。
"""
import math

# ---- 已登记输入（锚点）----
SIGMA_COMB = 1.118e-26          # PSI 原文 σ_comb（d2 诚实边界①已登记）
Z_90 = 1.645
C_MIN = 1.2e-16                 # PR2000 最小系数（d2 触发线所用档）
B_LIT = 1.8e-26                 # PSI 90% CL 字面值（d2 口径）

checks = []

# [A] σ 层口径差 < 3pp
sigma_gauss = B_LIT / Z_90      # 1.0942e-26（d2 值）
assert abs(sigma_gauss - 1.0942e-26) / sigma_gauss < 1e-3
delta = (SIGMA_COMB - sigma_gauss) / sigma_gauss
checks.append(f"[A] σ 层口径差：σ_comb={SIGMA_COMB:.4e} vs 高斯反推 {sigma_gauss:.4e}，"
              f"相对差 {delta*100:.2f}% < 3pp（W1 两口径 0.41pp 同族登记口径）")
assert delta < 0.03

# [B] P2 触发线鲁棒性：σ_comb 口径下 90%CL/1σ 两档 L3
L3_90_comb = SIGMA_COMB * Z_90 / C_MIN          # 1.839e-26/1.2e-16 = 1.532e-10
L3_1s_comb = SIGMA_COMB / C_MIN                 # 9.317e-11
b_crit = 1.0e-10 * C_MIN                         # 1.2e-26（与 σ 口径无关）
checks.append(f"[B] σ_comb 口径下 L3：90%CL 档 {L3_90_comb:.3e}（d2 值 1.500e-10 的 +2.2%）、"
              f"1σ 档 {L3_1s_comb:.3e}（d2 值 9.119e-11 的 +2.17%）⇒ "
              f"P2 判死（≲10⁻¹⁰ 触线降档）两种 σ 口径均成立；触发线 b_crit={b_crit:.1e} 与 σ 口径无关")
assert abs(L3_90_comb - 1.532e-10) / 1.532e-10 < 1e-2
assert abs(L3_1s_comb - 9.317e-11) / 9.317e-11 < 1e-2
assert L3_90_comb > 1.0e-10 and L3_1s_comb < 1.0e-10   # 触线方向不变

# [C] 当前距 P2 触发线余量
margin = B_LIT / b_crit
checks.append(f"[C] 现值 {B_LIT:.1e} / 触发线 {b_crit:.1e} = {margin:.2f} 倍"
              f"（d2 写「现值 1/1.5 倍」= 再紧 1.5 倍才触发，同义无矛盾）")
assert abs(margin - 1.5) < 1e-9

# [D] theta-bar 1.5e-10（字面值链）vs 1.532e-10（σ_comb 自推链）档位一致性
checks.append(f"[D] theta-bar L49/L181 的 1.5e-10 与 σ_comb 链 1.532e-10：档位一致"
              f"（均 <1.6e-10，包络同为 ≲10⁻¹⁰ 档），两链并存不矛盾")
assert 1.5e-10 < 1.6e-10 and L3_90_comb < 1.6e-10

for c in checks:
    print(c)
print(f"SELF-CHECK PASS ({len(checks)}/{len(checks)})")
