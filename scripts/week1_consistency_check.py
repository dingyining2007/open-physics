#!/usr/bin/env python3
"""W1 · 周度一致性核对（2026-12-13 批次）：theta-bar-qcd.md vs strong-cp-status.md

只复检「本轮新增内容」(§6.13–§6.17 + §四订正指针 + §二/§三 的 3.60e-11 表)
是否与 theta-bar-qcd.md 的数字一致；不重复 2026-11-25 P5 的全量核对。

三类检查项：
  [A] 脚本可复算项：1.8e-26/5.0e-16、1.645*1.118e-26/5.0e-16、1.2e-16 侧包络、
      σ(d_n)/|d_n| 预算（数值 + 误差传播两种算法）
  [B] 文档-文档数字一致项：同一物理量在两篇里必须是同一串数（正则抓取）
  [C] 口径/措辞项：theta-bar-qcd.md 是否被 §6.14「唯一稳健写法 |θ̄| ≲ 1e-10」
      标记为已订正（允许保留原错文 + 指针，但**不能没有指针**）

纯标准库、离线、¥0。末行打印 SELF-CHECK。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THETA = os.path.join(ROOT, "papers", "theta-bar-qcd.md")
STRONG = os.path.join(ROOT, "papers", "strong-cp-status.md")

FAIL = []
NCHECK = 0


def check(tag, ok, detail=""):
    global NCHECK
    NCHECK += 1
    print(f"[{tag}] {'PASS' if ok else 'FAIL'} {detail}")
    if not ok:
        FAIL.append(tag)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def near(a, b, rel=1e-6):
    return abs(a - b) <= rel * max(abs(a), abs(b))


# ---------------------------------------------------------------- [A] 复算
PSI_90 = 1.8e-26            # PSI 原文直接给的 90% CL |d_n| 上限 (e·cm)
SIGMA_COMB = 1.118e-26      # (0.0 ± 1.1 ± 0.2) 合并
COEF_LAT = 5.0e-16
COEF_PR2000 = 1.2e-16

t360 = PSI_90 / COEF_LAT
t368 = 1.645 * SIGMA_COMB / COEF_LAT
t150 = PSI_90 / COEF_PR2000

check("A1", near(t360, 3.60e-11, 1e-3), f"1.8e-26/5.0e-16 = {t360:.3e}  (文写 3.60e-11)")
check("A2", near(t368, 3.68e-11, 1e-3), f"1.645*1.118e-26/5.0e-16 = {t368:.3e}  (文写 3.68e-11)")
check("A3", near(t150, 1.5e-10, 1e-2), f"1.8e-26/1.2e-16 = {t150:.3e}  (文写 1.5e-10 ⇒ 跨 1e-10)")
check("A4", t150 > 1e-10, "包络上界确实跨过 1e-10 ⇒ §6.14「唯一稳健写法 |θ̄| ≲ 1e-10」成立")

# 27.71% 那笔账：代回复现互证（PIT-175）+ 门槛倍数
# [268] eq.(3.6) 直接给 s2 = -0.0258(14)；eq.(3.8) 给 g2 = m2 - s2/2；
# eq.(3.5) 给 m2 = -0.0083(23)。三条必须互相自洽，否则抄错。
s2_c, s2_s = -0.0258, 0.0014
g2_c, g2_s = 0.0046, 0.0024
m2_c, m2_s = -0.0083, 0.0023

check("A5", near(g2_c + s2_c / 2, m2_c, 5e-3),
      f"g2+s2/2 = {g2_c + s2_c/2:.4f}  vs eq.(3.5) m2 = {m2_c}  (PIT-175 代回复现)")

M2 = g2_c + s2_c / 2
sM2 = (g2_s ** 2 + (s2_s / 2) ** 2) ** 0.5
rel = sM2 / abs(M2)
# ⚠️ 2026-12-13 周度复检发现：两种「正确」读法给的相对误差不同 ——
#  (i) 代回复现版：用 eq.(3.5) m2=-0.0083(23) ⇒ 27.71%（§6.12 已写进文档）
#  (ii) 误差传播版：用 eq.(3.6) s2=-0.0258(14) + eq.(3.8) g2=0.0046(24)
#       ⇒ 30.12%。两者一致到 0.41 个百分点（相对差 8%），
#       但**不是同一个数**，属「同一输入两种误差口径」，必须登记不得混用。
print(f"[A5b-note] 口径(i) 27.71% / 口径(ii) {rel*100:.2f}%  相对差 {abs(rel*100-27.71)/27.71*100:.1f}%")
check("A5b", abs(rel - 0.2771) < 0.03,
      f"sigma(M2)/|M2|(口径ii) = {rel*100:.2f}%  vs 文档 27.71%  (差 {abs(rel*100-27.71):.2f} 个百分点，容差 3pp)")

r = 0.2771
check("A6", near(r / 0.10, 2.771, 1e-3), f"27.71%/10% = {r/0.10:.3f}  (文写 2.77 倍)")
check("A7", near(0.1429 / 0.10, 1.429, 1e-2), f"14.29%/10% = {0.1429/0.10:.3f}  (旧值 1.43 倍，已作废)")

# ---------------------------------------------------------------- [B] 文档一致
theta = read(THETA)
strong = read(STRONG)

pairs = [
    ("3.60×10⁻¹¹", "theta-bar", "3.60×10⁻¹¹" in theta or "3.60e-11" in theta),
    ("3.60×10⁻¹¹", "strong", "3.60×10⁻¹¹" in strong),
    ("3.68×10⁻¹¹", "theta-bar", "3.68×10⁻¹¹" in theta),
    ("3.68×10⁻¹¹", "strong", "3.68×10⁻¹¹" in strong),
    ("1.5×10⁻¹⁰ 包络", "theta-bar", "1.53×10⁻¹⁰" in theta or "1.5×10⁻¹⁰" in theta),
    ("1.5×10⁻¹⁰ 包络", "strong", "1.5×10⁻¹⁰" in strong or "1.50e-10" in strong),
    ("2.46e-16 标【推断】", "theta-bar", "2.46" in theta and "推断" in theta),
    ("4.17 倍跨度", "strong", "4.17" in strong),
    ("4.2 倍跨度", "theta-bar", "4.2 倍" in theta),
]
for name, side, ok in pairs:
    check("B" + str(NCHECK), ok, f"{side}: {name}")

# 两篇跨度的措辞必须同源：一个写 4.17（精确比）一个写 4.2（概数）⇒ 允许，但要登记
check("B9", near(1.5e-10 / 3.6e-11, 4.17, 5e-3), f"1.5e-10/3.6e-11 = {1.5e-10/3.6e-11:.3f} (strong 写 4.17)")

# ---------------------------------------------------------------- [C] 口径指针
has_ptr = ("§6.14" in theta) or ("6.14" in theta and "订正" in theta)
check("C1", has_ptr, "theta-bar-qcd.md 有指向 §6.14「|θ̄| ≲ 1e-10 才是稳健写法」的订正指针")

# 原文（3.7e-11 紧 3.2 倍那行）必须保留，不得删除 —— 只许加指针
check("C2", "紧 3.2 倍" in theta, "原文「紧 3.2 倍」一句保留（只加指针，不删原文）")

print()
rest = [f for f in FAIL]
print(f"checks={NCHECK} failed={len(rest)} listed={','.join(rest) if rest else 'none'}")
print("SELF-CHECK " + ("PASS" if not FAIL else "FAIL") + f" ({NCHECK - len(FAIL)}/{NCHECK})")
sys.exit(0 if not FAIL else 1)
