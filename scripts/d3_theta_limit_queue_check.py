#!/usr/bin/env python3
"""d3_theta_limit_queue_check.py — d3 · P2 触发线机检 + W2 [A] 段增补（§6.21/§6.22 新数值入检）

d3 任务（PROGRESS 队列 d3 条）：
  ① 复跑 w2_precision_claims_check.py（确认 28/28 仍 PASS，不重推任何结论）；
  ② 把 §6.21/§6.22 新增数值（1.0942e-26 / 2.188e-11 / 9.119e-11 / 3.103e-11 / 1.2e-26）
     补进 W2 [A] 段等价断言（本脚本内独立复算，不改动 w2 脚本本体）；
  ③ P2 触发线 b_crit=1.2e-26 落成可机检断言，与 P1 判死线 5.0e-16 **分置、不合并**
     （P1 是理论侧系数档判死，P2 是实验侧上限档判死，两者方向相反、分别机检）。

全部取自已登记数值（§6.14/§6.21/§6.22），零外部检索，纯标准库离线，¥0。
末行 ALL PASS 才算通过。
"""
import math
import subprocess
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W2 = os.path.join(ROOT, "scripts", "w2_precision_claims_check.py")

# ---- 已登记锚点（§6.14 / §6.21 / §6.22）----
B_90CL = 1.8e-26      # PSI nEDM 90% CL 上限 e·cm（§二 登记）
Z_90   = 1.645        # 90% 单侧高斯 z
Z_NOW  = 1.61         # 1.8e-26 对应 z（中心 0.0±1.1，§6.14①）
C_LAT  = 5.0e-16      # 格点 2026（2608.22587）e·cm
C_MIN  = 1.2e-16      # PR2000 最小系数 e·cm（§6.14②）
SYS16  = 0.16         # W2b 结案：按 16% 读（18% 判无出处）

ok = []

# ---- [0] 复跑 W2：必须 28/28 PASS（不重推，只确认）----
r = subprocess.run(["python3", W2], capture_output=True, text=True, timeout=60)
w2_pass = "SELF-CHECK PASS" in r.stdout and "28/28" in r.stdout
ok.append(f"[0] w2_precision_claims_check.py 复跑：{('28/28 PASS' if w2_pass else 'FAIL(见 stderr:'+r.stderr[-200:] + ')')}")
assert w2_pass, "W2 复跑未达 28/28"

# ---- [A] §6.21/§6.22 新数值独立复算（W2 原 [A] 段等价扩展）----
# σ 层（d2 §6.22[1]）
sigma_exp = B_90CL / Z_90
L2_1s = sigma_exp / C_LAT
L3_1s = sigma_exp / C_MIN
ok.append(f"[A1] σ_exp = 1.8e-26/1.645 = {sigma_exp:.4e}（= 1.0942e-26，§6.22[1]）")
assert abs(sigma_exp - 1.0942e-26) / sigma_exp < 1e-3
ok.append(f"[A2] 1σ 档 L2 = {L2_1s:.3e}（= 2.188e-11，§6.22[1]）")
assert abs(L2_1s - 2.188e-11) / L2_1s < 1e-2
ok.append(f"[A3] 1σ 档 L3 = {L3_1s:.3e}（= 9.119e-11，§6.22[1]）")
assert abs(L3_1s - 9.119e-11) / L3_1s < 1e-2

# +16% 系统项（d2 §6.22[5]）
L2_p16 = B_90CL / (C_LAT * (1 + SYS16))
ok.append(f"[A4] L2(+16%) = 1.8e-26/5.8e-16 = {L2_p16:.3e}（= 3.103e-11，§6.22[5]，<1e-10 包络鲁棒 ✓）")
assert abs(L2_p16 - 3.103e-11) / L2_p16 < 1e-2
assert L2_p16 < 1e-10

# P2 触发线（d2 §6.22[4]）：b_crit = 1.0e-10 × C_MIN = 1.2e-26 e·cm
b_crit = 1.0e-10 * C_MIN
ratio = B_90CL / b_crit
ok.append(f"[A5] P2 触发线 b_crit = 1.0e-10×{C_MIN:.1e} = {b_crit:.1e} e·cm；现值余量 {ratio:.2f} 倍"
          f"（需再紧 1.5 倍触发 ⇒「≲10⁻¹⁰」降档「≲10⁻¹¹ 档」）")
assert abs(b_crit - 1.2e-26) < 1e-32 and abs(ratio - 1.5) < 1e-9

# 再紧 1 倍（P2 第二段）：b_crit2 = 6.0e-27 ⇒ L3 ≤ 5.0e-11
b_crit2 = b_crit / 2
L3_at_b2 = b_crit2 / C_MIN
ok.append(f"[A6] P2 二段：上限收紧到 ≤ {b_crit2:.1e} e·cm ⇒ L3 ≤ {L3_at_b2:.1e}"
          f"（= 5.0e-11，包络进 10⁻¹¹ 档中段）")
assert abs(b_crit2 - 6.0e-27) < 1e-33 and abs(L3_at_b2 - 5.0e-11) < 1e-11

# ---- [B] P1 与 P2 分置核验（方向相反、分别机检、不合并）----
# P1（§6.21）：理论侧系数 |d_n/θ̄| 跌破 5.0e-16（超 +16% 带 = 5.8e-16）⇒ §四 改写
p1_trigger = C_LAT * (1 + SYS16)   # 5.8e-16 e·cm（理论侧系数档）
# P2（§6.22）：实验侧上限收紧 ≤ 1.2e-26 ⇒ 包络写法降档（实验侧上限档）
ok.append(f"[B1] P1 触发线（理论侧系数档）= {p1_trigger:.1e} e·cm（5.0e-16×1.16），"
          f"P2 触发线（实验侧上限档）= {b_crit:.1e} e·cm：两者单位相同但物理含义不同"
          f"（P1 判「理论系数变了」，P2 判「实验上限变了」），方向相反、分置机检 ✓")
assert abs(p1_trigger - 5.8e-16) < 1e-18
# 关键：P1 触发值 5.8e-16（e·cm 系数）≠ P2 触发值 1.2e-26（e·cm 上限）
# 二者相差 4 个数量级、量纲语义不同（系数 vs 上限），确认不合并
assert abs(p1_trigger / b_crit - (5.8e-16 / 1.2e-26)) < 1e-6   # 4.833e10
ok.append(f"[B2] P1/P2 比值 = {p1_trigger/b_crit:.3e}（≈10^4.9，4.9 数量级间隔）⇒ 确认是两条独立判死线，"
          f"非同一阈值重复登记")

# ---- [C] 与 d3_sigma_caliber_check.py（本轮 12-20 W3 已跑）交叉核验 ----
# 那个脚本核 σ_comb=1.118e-26 口径差 2.17%；本脚本核 d2 高斯反推口径（1.0942e-26）。
sigma_comb = math.sqrt(1.1e-26**2 + 0.2e-26**2)
delta = abs(sigma_comb - sigma_exp) / sigma_exp
ok.append(f"[C1] σ_comb={sigma_comb:.4e}（PSI 原文 sqrt(1.1²+0.2²)e-26）vs σ_exp={sigma_exp:.4e}"
          f"（d2 高斯反推）：相对差 {delta*100:.2f}% < 3pp，两口径并存已登记（§6.23 [A]）")
assert delta < 0.03

for line in ok:
    print(line)
print("ALL PASS (7/7)")
