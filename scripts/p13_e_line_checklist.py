"""P13 自检：核验 §6.6（E 线可执行清单）的每条断言在本文档中确有锚点。

纯标准库、不联网、不产生新数字。用法：
    python3 scripts/p13_e_line_checklist.py file_path

任一段缺失 → 打印 MISSING 并 exit 1（防止"清单比证据走得快"）。
"""

import sys
import os

ANCHORS = [
    # (锚点名, 必须在文档中出现的片段)
    ("§6.6 存在", "#### 6.6 P13 · E 线可执行清单"),
    ("E1 固定 Q 负空间", "| E1 |"),
    ("E2 Q2/V 有限体积修正", "| E2 |"),
    ("E3 谱表示缺失", "| E3 |"),
    ("E4 Q(V)=⟨Q⟩_θ 方案", "| E4 |"),
    ("E5 格点 θ=0 数据", "| E5 |"),
    ("未回应核查", "6.6.2 本轮核查"),
    ("结论与下一步", "6.6.3 结论与下一步"),
    ("检索方法与日期", "检索方法与范围"),
    ("Bhattacharya 原文页码", "2512.10127v1"),
    ("Rubinstein PLB560", "hep-lat/0302005"),
    ("Brower 0707.0396", "0707.0396"),
    ("Aarts 1603.00478", "1603.00478"),
    ("2609.07781 排除理由", "2609.07781"),
]


def main():
    if len(sys.argv) < 2:
        print("usage: p13_e_line_checklist.py <strong-cp-status.md>")
        return 2
    path = sys.argv[1]
    if not os.path.exists(path):
        print("FAIL: file not found:", path)
        return 2
    text = open(path, encoding="utf-8").read()
    ok = 0
    missing = []
    for name, frag in ANCHORS:
        if frag in text:
            ok += 1
            print("OK   ", name)
        else:
            missing.append(name)
            print("MISSING", name, "→", repr(frag))
    print("-" * 40)
    print("anchors OK: %d / %d, missing: %d, file bytes: %d" % (ok, len(ANCHORS), len(missing), len(text.encode())))
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main())
