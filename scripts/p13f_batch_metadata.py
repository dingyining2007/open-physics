#!/usr/bin/env python3
"""P13-f-0 · 批处理：把 2604.28035 Table 1 引用的 11 篇原始文献的 arXiv/PDF 元数据
批量落盘，作为 P13-f 批量取文阶段的零外网基线。

背景：P13-f（需批准）要取 11 篇原文逐篇核验「是否含固定 Q 扇区观测量表」。
取文需要 PDF 下载（外网动作），但**元数据核对不需要**：
本地 /tmp/2604.28035.clean.txt 的参考文献条目（P14-b 已锁定 11 条）直接给出
每条的 arXiv 编号 + DOI。本脚本只做两件事（零外部检索、¥0）：
  ① 把 11 条引用原文行从 clean.txt 抽出（含 [n] 号），存成清单文件
  ② 逐条把 arXiv 编号与 DOI 抽出来，形成「待取文」登记表
     （编号为 4 位+5 位旧格式或 8 位新格式的才进登记表；缺编号的标「未确认」）
输出：/tmp/p13f_refs_11.json + 打印三行式核对表。不评价作者。
"""
import json
import re
import sys

CLEAN = "/tmp/2604.28035.clean.txt"
REF_IDS = [146, 147, 152, 159, 160, 167, 209, 215, 262, 268, 290]
OUT = "/tmp/p13f_refs_11.json"


def load_refs():
    with open(CLEAN, "rb") as f:
        txt = f.read().decode("utf-8", errors="replace")
    return txt


def extract_entry(txt, ref_id):
    # 坑：表体与正文里 [n] 也作数据源标注（行首），旧版按行首匹配会把
    # 表体行误当条目（[152] 行实为 Table 1 的 b2 行）。正解：只认参考文献区。
    # 参考文献区 = 顶层 "References" 行（行首，前后无数字）之后。
    refmarks = [m.start() for m in re.finditer(r"(?m)^References\s*$", txt)]
    if not refmarks:
        return None
    refzone_start = refmarks[-1]
    m = re.search(r"\[%d\]" % ref_id, txt[refzone_start:])
    if not m:
        return None
    start = refzone_start + m.start()
    # 注意：rest 是相对 refzone_start 的切片，故 nxt.start() 也相对 refzone_start
    rest = txt[refzone_start + m.end():]
    nxt = re.search(r"\[\d{1,3}\]", rest)
    end = refzone_start + m.end() + nxt.start() if nxt else len(txt)
    return txt[start:end]


def flatten(s):
    s = re.sub(r"\s+", " ", s).strip()
    return s


def find_arxiv(s):
    # 文本扁平化后 "arXiv:" 后可能带空格（换行所致）
    m = re.search(r"arXiv:\s*(\d{2}\.\d{4,5}|\d{4}\.\d{4,5})\b", s)
    return m.group(1) if m else None


def find_doi(s):
    # 期刊 DOI 形如 10.1103/PhysRevD.93.025028 / 10.1007/JHEP01(2024)156 / 10.1038/nature20115
    # 文本扁平化后无空格；DOI 以数字或括号收尾，故把 ) 计入字元，再 rstrip 掉结尾 "."/","/")"
    m = re.search(r"(10\.\d{4,5}/[\w.()@:+\-]+)", s)
    if not m:
        return None
    return m.group(1).rstrip(".,)")


def main():
    txt = load_refs()
    rows = []
    missing = []
    for rid in REF_IDS:
        raw = extract_entry(txt, rid)
        if raw is None:
            missing.append(rid)
            rows.append({"ref": rid, "entry": None, "arxiv": None, "doi": None,
                         "arxiv_in_table": None})
            continue
        flat = flatten(raw)
        rows.append({
            "ref": rid,
            "entry": flat,
            "arxiv": find_arxiv(flat),
            "doi": find_doi(flat),
            "arxiv_in_table": ("[%d]" % rid in txt[:txt.find("Table 1")]) if "Table 1" in txt else None,
        })
    with open(OUT, "w") as f:
        json.dump({"source": "2604.28035 Table 1 via P14-b crosscheck",
                   "refs": rows, "missing": missing}, f, indent=2, ensure_ascii=False)
    print("P13-f-0 · 11 条 Table 1 引用原始文献登记表（源：本地 /tmp/2604.28035.clean.txt，零外部检索）")
    print("=" * 100)
    ok = 0
    for r in rows:
        if r["entry"] is None:
            print("[%3d] MISS 条目未找到" % r["ref"])
            continue
        ax = r["arxiv"] or "未确认"
        doi = r["doi"] or "未确认"
        has = "arXiv" if r["arxiv"] else ("DOI" if r["doi"] else "无")
        if r["arxiv"] or r["doi"]:
            ok += 1
        print("[%3d] arXiv=%-12s DOI=%-32s 取文键=%s" % (r["ref"], ax, doi, has))
    print("=" * 100)
    print("汇总: %d/11 有可取文键（arXiv 直取或 DOI 可转）; 缺条目: %s" % (ok, missing or "无"))
    print("输出: %s" % OUT)
    if missing:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
