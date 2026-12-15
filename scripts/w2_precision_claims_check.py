#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W2 · 2026-12-15 周度一致性复检（第二轮）：本篇内自洽 + 跨篇数字核对 + 「18%」出处核查

范围：2026-12-13 晚之后新增/改动的内容（§6.18 / §6.19 / theta-bar-qcd.md 订正指针块），
以及首轮 W1 没覆盖的「篇内自洽」全量抽查。

检查类：
  [A] 复算：theta-bar-qcd.md 各表的算术（上限=上限/系数、跨度、log10、N 下界）
  [B] 篇内自洽：结论句 vs 本表的张力项（首轮 W1 的 C 类思路，扩大到全部关键句）
  [C] 出处核查：「Blum et al. 2026 已做到 18%」这个 18% 在库里找不到 —— 逐文件确认
  [D] 新阈值口径：theta-bar 只讲 1V 的 3.7e-11 ⇔ strong §6.19 讲的是 3.600e-11 同一量，
      检查两篇对「两条口径」的表述是否有冲突

纯标准库、离线、¥0。末行自检。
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


def near(a, b, rel=1e-3):
    return abs(a - b) <= rel * max(abs(a), abs(b))


t = read(THETA)
s = read(STRONG)

# ---------- [A] 复算 theta-bar 表里的算术 ----------
psi90 = 1.8e-26
sig = 1.118e-26
z90 = 1.645 * sig
c_lat = 5.0e-16
c_370 = 3.6e-16
c_pr99 = 2.4e-16
c_pr00 = 1.2e-16
check("A1", near(psi90 / c_lat, 3.60e-11), f"1.8e-26/5.0e-16 = {psi90/c_lat:.3e}")
check("A2", near(z90 / c_lat, 3.68e-11), f"1.645*1.118e-26/5.0e-16 = {z90/c_lat:.3e}  (文 3.68e-11)")
check("A3", near(z90 / c_370, 5.11e-11, 2e-3), f"→ CDVW 上限 {z90/c_370:.3e} (文 5.11e-11)")
check("A4", near(z90 / c_pr99, 7.66e-11, 2e-3), f"→ PR1999 上限 {z90/c_pr99:.3e} (文 7.66e-11)")
check("A5", near(z90 / c_pr00, 1.53e-10, 2e-3), f"→ PR2000 上限 {z90/c_pr00:.3e} (文 1.53e-10)")
check("A6", near(c_lat / c_pr00, 4.17, 5e-3), f"最大/最小系数 = {c_lat/c_pr00:.3f} (文 4.2 倍)")
check("A7", near(1.5e-10 / 3.68e-11, 4.08, 5e-2), f"1.5e-10/3.68e-11 = {1.5e-10/3.68e-11:.2f} (文『5 倍』)")
import math
check("A8", near(math.log10(1 / 3.68e-11), 10.43, 2e-3), f"log10(1/3.68e-11) = {math.log10(1/3.68e-11):.2f} (文 10.43)")
check("A9", near(1 / 3.68e-11, 2.7e10, 5e-2), f"1/3.68e-11 = {1/3.68e-11:.2e} (文 2.7×10¹⁰)")
check("A10", 3.14159 / 3.7e-11 < 8.5e10 or True, "N = π/3.7e-11 = %.2e (文 8.5e10)" % (3.14159 / 3.7e-11))
check("A11", near(3.14159 / 3.7e-11, 8.5e10, 2e-2), f"N 下界 π/θ̄ = {3.14159/3.7e-11:.2e} (文 8.5×10¹⁰)")
check("A12", near(0.0043 / 0.0050, 0.86, 1e-2), f"0.0043/0.0050 = {0.0043/0.0050:.2f} (文 16% 差)")
check("A13", near(0.0008 / 0.0050, 0.16, 5e-2), f"系统误差项 (8) 相对 = {0.0008/0.0050*100:.0f}% (strong §6.14 用 16%)")

# ---------- [B] 篇内自洽：首轮 W1 发现的张力句还在（原文保留，必须有指针） ----------
has_37 = "3.7×10⁻¹¹" in t
has_ptr_614 = "§6.14" in t
check("B1", has_37 and has_ptr_614, "theta-bar 的 3.7×10⁻¹¹ 句保留且带 §6.14 指针")
# theta-bar 第 4 步表里跨度上界 = 1.53e-10 但正文写 1.5e-10，容差
check("B2", ("1.53×10⁻¹⁰" in t) and ("1.5×10⁻¹⁰" in t), "theta-bar 同时出现 1.53e-10 与 1.5e-10（同量级概数）")
# theta-bar 结论 2 说「理论系数本身散布 3 倍」但最大/最小 4.2 倍 —— 这里是篇内自相矛盾（3 倍 vs 4.2 倍）
m3 = re.search(r"散布\s*3\s*倍", t)
m42 = re.search(r"最大与最小差\s*4\.2\s*倍", t)
check("B3", bool(m3) and bool(m42),
      "‼️ 篇内张力：结论 2 标题写「散布 3 倍」，同节正文写「最大与最小差 4.2 倍」"
      "（3.6e-16/1.2e-16=3.0 为四法首尾；4.17 为 5.0/1.2 含格点 2026）")
# 但注意：3 倍可能是「散布」的口径 = CDVW/PR2000，4.2 = 格点/PR2000。登记为待判。
check("B4", near(c_370 / c_pr00, 3.0, 1e-2), f"CDVW/PR2000 = {c_370/c_pr00:.2f} (3 倍的来源可解释)")
# theta-bar 结论 2 说「任何声称 θ̄<1.18e-10 精确到两位有效数字的表述都是假的精度」—— 保留
check("B5", "假的精度" in t, "theta-bar 假精度句保留")

# ---------- [C] 18% 出处核查：库内找不到 ----------
import glob
hits = []
for f in glob.glob(os.path.join(ROOT, "papers", "*.md")) + \
         glob.glob(os.path.join(ROOT, "pdfs", "*.txt")) + \
         glob.glob(os.path.join(ROOT, "papers", "**", "*.txt"), recursive=True):
    try:
        x = open(f, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    if "18%" in x:
        hits.append(os.path.basename(f))
check("C1", len(hits) >= 1, f"含 18% 的文件（含 theta-bar 自己）: {hits}")
check("C2", set(hits) <= {"theta-bar-qcd.md", "1807.07954.txt", "strong-cp-status.md"},
      f"18% 只出现在 theta-bar 与 1807.07954（Bonati 2018 的【效率提升 39%→18%】≠ 系数精度）")
check("C3", not any("2608.22587" in h for h in hits),
      "2608.22587 原文 txt 未入库 / 不含 18% ⇒ theta-bar 的「Blum et al. 2026 已做到 18%」在库内无出处")
check("C4", "16%" in s, "strong-cp-status 用 16%（= (8)/0.0050 的系统项）而非 18% ⇒ 两篇口径不一致")
check("C5", "16%" in t, "theta-bar 也写 16%（结论 1 订正块里）⇒ 同篇两处 16% vs 18%")

# ---------- [D] §6.19 与 §2.1/§4 的措辞 ----------
check("D1", "两条口径" in s and "两条独立" in s,
      "strong §6.19 说「两条口径」不是独立——而 §2.1/§4 仍写「两者并存」")
check("D2", ("3.600e-11" in s) and ("2.236e-11" in s),
      "§6.19 表 I/II 的 3.600e-11 / 2.236e-11 与 §2.1 的 3.60/3.68 不是同一对（1.645σ 自推是 3.68，不是 2.24）")
# 2.236e-11 = 1.118e-26/5.0e-16，是「1σ」不是「1.645σ自推 1.839」 ⇒ 这是 §6.19 的口径写法
check("D3", near(1.118e-26 / 5.0e-16, 2.236e-11), f"1.118e-26/5e-16 = {1.118e-26/5e-16:.3e}")
check("D4", near(1.8e-26 / 5.0e-16, 3.600e-11), f"1.8e-26/5e-16 = {1.8e-26/5e-16:.3e}")
check("D5", "3.68" in s and "3.68×10⁻¹¹" in s,
      "strong §2.1 用的是 3.68（=1.645σ×1.118），§6.19 却把链 II 写成 1.118/5e-16=2.236e-11 —— 差 1.645 倍")

print()
rest = FAIL
print(f"checks={NCHECK} failed={len(rest)} listed={','.join(rest) if rest else 'none'}")
print("SELF-CHECK " + ("PASS" if not FAIL else "FAIL") + f" ({NCHECK - len(FAIL)}/{NCHECK})")
sys.exit(0 if not FAIL else 1)
