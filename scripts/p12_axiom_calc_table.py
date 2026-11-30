#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P12 · 第三方核算汇总核对脚本（纯标准库，¥0 可复跑，无需联网）

用途：把 papers/strong-cp-status.md §6.5「第三方核算汇总」判级表里的
      每一条"计算层 / 公理层"判定，用本文档自己记录过的复算数字或原文页码
      做一次**一致性自检**。它不产生新物理结论，只确保汇总表不跑在证据前面。

运行：python3 scripts/p12_axiom_calc_table.py
输出：每条判定的 source 能否在 §6.4.x / §6.1 找到；缺失即 FAIL（提示补证据再入表）。
"""
import sys
import os
import re

DOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "papers", "strong-cp-status.md")

# (编号, 反驳线, 判级, 证据锚点(必须在文档里出现的字符串), 性质)
ROWS = [
    ("A", "Khoze 2512.06827 式(26) DIGA 通量和",
     "计算层·我方复算反证（仅 θ̄≠0 分支）",
     "θ̄=0 专属伪影", "计算层"),
    ("A0", "Khoze 2512.06827 式(26) @ θ̄=0",
     "计算层·成立",
     "θ=0：= 2N+1 真发散", "计算层"),
    ("B", "Aghaie–Sato 2601.18248 §3.2 式(3.40) log β",
     "计算层·全称句被复算降级为慢收敛；实质反对不变",
     "−0.235759", "计算层"),
    ("B′", "Aghaie–Sato 2601.18248 式(3.36) 截断混叠 / χ→0",
     "物理层·成立（我方不反驳）",
     "物理结论（θ 依赖丢失、χ→0 与 η′ 质量不相容）完全成立", "物理层"),
    ("C", "Kobakhidze 2604.02698 边模",
     "公理层·反驳方指控打偏，未驳倒",
     "指控打的是他明确修正掉的那一半", "公理层"),
    ("D", "Ringwald 2601.04718 配分函数实解析性",
     "框架外·绕开顺序问题，未见正面回应",
     "从质量间隙推实解析性", "框架外"),
    ("E", "Bhattacharya 2512.10127 Q²/V 与 Q(V)=⟨Q⟩_θ",
     "格点层·未见回应，含可执行方案",
     "原文真正的正面主张是 **Q²/V 与 Q(V) 方案**", "格点层"),
    ("F", "ACGT 2404.16026 / 2403.00747 核心",
     "公理层·不可由计算驳倒",
     "公理层取舍不可由计算驳倒", "公理层"),
]


def main():
    if not os.path.exists(DOC):
        print("FAIL: 找不到 %s" % DOC)
        return 2
    text = open(DOC, encoding="utf-8").read()
    failed = 0
    print("P12 判级表一致性自检")
    print("-" * 78)
    for tag, line, grade, anchor, kind in ROWS:
        ok = anchor in text
        if not ok:
            failed += 1
        print("[%s] %-4s %-8s %s" % ("OK" if ok else "FAIL", tag, kind, line))
        if not ok:
            print("       ↳ 缺证据锚点: %r" % anchor)
    print("-" * 78)
    n_calc = sum(1 for r in ROWS if r[4] == "计算层")
    n_axiom = sum(1 for r in ROWS if r[4] == "公理层")
    print("统计：计算层 %d 条 / 公理层 %d 条 / 其余 %d 条；证据缺失 %d 条"
          % (n_calc, n_axiom, len(ROWS) - n_calc - n_axiom, failed))
    print("结论：计算层可被独立复算判死；公理层不会被任何计算推翻——" \
          "这两句是本文档所能支持的最强表述，不得再往上加。")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
