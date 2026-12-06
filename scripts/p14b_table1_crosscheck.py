#!/usr/bin/env python3
"""
P14-b · 2604.28035 Table 1 的「引用条目 ↔ 表内条目」一致性核对（纯标准库、不联网、¥0）

背景：2026-12-05 P13-d 判 2604.28035 为教程/综述，全文仅 1 张汇总表 Table 1。
      当时 §6.9 只核了「Table 1 不含 (V,Q) 扇区数据」，**没有核 Table 1 自身
      的引用条目清单**，而 P13-f 的任务描述直接写死 9 篇
      （[149][159][160][167][209][215][262][268][290]）。
      本轮（P14-b）用实际提取文本核对：这 9 篇是否都真的出现在 Table 1 里。

做法：读一份纯文本提取（默认 /tmp/2604.28035.clean.txt，来自 pypdf/pdftotext），
      定位 "Table 1:" 锚点，向上取表体若干行，收集所有 [n] 形式引用，
      再与 P13-f 列出的 9 篇做集合比对。

注意（诚实边界）：文本提取的顺序对多列排版不保证原样，
      本脚本只判定「是否出现」与「出现次数」，不判定「出现在哪个单元格」。
"""
import re
import sys
import os

EXPECTED_P13F = [149, 159, 160, 167, 209, 215, 262, 268, 290]

DEFAULT_TXT = "/tmp/2604.28035.clean.txt"
TABLE_ANCHOR = "Table 1"
LOOKBACK_LINES = 110  # 表体在锚点之前的行数上限（按实际提取文件调；90 会截掉表头两行 b2 系数条目）


def load_lines(path):
    with open(path, "rb") as f:
        raw = f.read()
    # 去掉不可打印字符（pdftotext 会留 \x00 之类）
    txt = raw.decode("utf-8", errors="replace")
    txt = "".join(ch if (ch.isprintable() or ch == "\n") else " " for ch in txt)
    return txt.splitlines()


def find_table_refs(lines):
    for i, ln in enumerate(lines):
        if TABLE_ANCHOR in ln and "Summary" in ln:
            start = max(0, i - LOOKBACK_LINES)
            body = lines[start:i]
            refs = re.findall(r"\[(\d{1,3})(?:,\s*(\d{1,3}))?\]", "\n".join(body))
            flat = []
            for a, b in refs:
                flat.append(int(a))
                if b:
                    flat.append(int(b))
            return i + 1, flat
    return None, []


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_TXT
    if not os.path.exists(path):
        print("FAIL: 文本文件不存在 %s" % path)
        return 2
    lines = load_lines(path)
    lineno, refs = find_table_refs(lines)
    if lineno is None:
        print("FAIL: 未找到 Table 1 锚点（'Table 1' + 'Summary' 同行）")
        return 2

    uniq = sorted(set(refs))
    print("Table 1 锚点行号: %d" % lineno)
    print("表体向上扫描 %d 行，命中引用条目（去重）: %s" % (LOOKBACK_LINES, uniq))
    print("")
    print("P13-f 列举的 9 篇逐一核对：")
    ok = 0
    for r in EXPECTED_P13F:
        cnt = refs.count(r)
        mark = "OK " if cnt else "MISS"
        if cnt:
            ok += 1
        print("  [%3d] %s  出现 %d 次" % (r, mark, cnt))

    print("")
    print("汇总: %d/%d 命中" % (ok, len(EXPECTED_P13F)))
    extra = [r for r in uniq if r not in EXPECTED_P13F]
    if extra:
        print("表内另有但 P13-f 未列（可能属同一表的多处引用或扫描边界噪声）: %s" % extra)

    # 自检：锚点必须唯一
    anchors = [i for i, ln in enumerate(lines) if ln.startswith("Table 1:")]
    print("自检 [锚点唯一]: %d 处 -> %s" % (len(anchors), "PASS" if len(anchors) == 1 else "FAIL"))
    if ok != len(EXPECTED_P13F):
        missing = [r for r in EXPECTED_P13F if r not in refs]
        print("结论: P13-f 的 9 篇清单与 Table 1 实际引用**不一致**，缺 %s" % missing)
    else:
        print("结论: P13-f 的 9 篇清单与 Table 1 实际引用**一致**")
    return 0


if __name__ == "__main__":
    sys.exit(main())
