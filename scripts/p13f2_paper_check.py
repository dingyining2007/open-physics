#!/usr/bin/env python3
#!/usr/bin/env python3
"""P13-f（批准后）逐篇核验工作单：11 篇 arXiv 编号 × §6.6.5 三条判据。

用法：P13-f 批准后，
  1) 按 refs11_arxiv_api_check.json 的 latest_version 批量取 /pdf/<id>（11 个 URL）
  2) 每篇 %%EOF + pypdf 页数双检（file 页数不可靠，P13-d 踩坑）
  3) 逐篇跑本工作单的三判据检查项，结果写 §6.11.2
  4) 全部「不含固定 Q 扇区观测量表」⇒ 关闭 E 线数值侧；任一篇含 ⇒ 按 P13-d 流程反解
零外部依赖；本脚本只做自检与清单渲染，不联网。
"""
import json
import re
import sys

BASE = "/root/.openclaw/workspace/research/open_physics_q15/staging"
ART = f"{BASE}/papers/p13f-artifacts/refs11_arxiv_api_check.json"

# §6.6.5 三条判据（逐篇必查，缺一条即判该篇不可用）
CRITERIA = [
    "判据① 大 Q 禁区：x=Q^2/(chi_t V)->1 时主项精确为 0，该扇区零信息——该篇数据若全落在 x>=1 扇区则无信息",
    "判据② 多体积：同 V 需 >=3 个 Q 扇区（含 Q=0），且需 >=2 个体积——该篇是否有 (V, Q) 扇区网格",
    "判据③ CP-odd 通道优先：Q=0 扇区线性为零（主项 ∝ iQ/(chi_t V)）——该篇是否给 CP-odd 量在固定 Q≠0 扇区的非零读数",
]


def load_refs():
    with open(ART, "r", encoding="utf-8") as f:
        data = json.load(f)
    entries = data.get("entries", data) if isinstance(data, dict) else data
    if isinstance(entries, dict):
        entries = list(entries.values())
    assert len(entries) == 11, f"expect 11 entries, got {len(entries)}"
    out = []
    for e in entries:
        # 字段兼容：arxiv（P13-f-0 落盘）或 latest_version（P13-f-1 回读）
        m = re.match(r"^([0-9]{4}\.[0-9]{4,5})(v\d+)?", str(e.get("arxiv") or e.get("latest_version") or e.get("id") or ""))
        assert m, f"unparseable arXiv id: {e!r}"
        out.append({
            "ref_no": e.get("ref_id", e.get("ref", "?")),
            "arxiv": m.group(1),
            "latest_version": str(e.get("latest_version") or m.group(1)),
            "title": e.get("api_title") or re.sub(r".*arXiv:\s*\S+\s*", "", e.get("ref_raw", "")),
        })
    return out


def render_worksheet(entries):
    lines = [
        "## P13-f 逐篇核验工作单（2026-12-08，P13-f-2 预跑产出，批准后执行）",
        "",
        "取文：`curl -x socks5h://127.0.0.1:10808 -o <arxiv>.pdf https://arxiv.org/pdf/<latest_version>`（9 条 v2；2301.04331 / 1807.11357 为 v1）。",
        "每篇三步：① `%%EOF` + pypdf 页数双检；② 按以下三判据逐条打勾（含/不含/不适用 + 原文定位）；③ 结果写 §6.11.2。",
        "",
    ]
    for e in entries:
        lines.append(f"### [{e['ref_no']}] {e['arxiv']}（取 {e['latest_version']}）— {e['title']}")
        lines.extend([f"- {c}" for c in CRITERIA])
        lines.append(f"- [ ] %%EOF 通过 / pypdf 页数 = ______")
        lines.append(f"- [ ] 判据① 结果：______　判据② 结果：______　判据③ 结果：______")
        lines.append("")
    lines.append("**收尾规则（与 P13-d 条款一致）**：11/11 均不含固定 Q 扇区观测量表 ⇒ 判「公开数据不存在（已读 11 篇）」并关闭 E 线数值侧；任一篇含 ⇒ 按 §6.6.5 反解流程产出 chi_t 区间，不得硬凑。")
    return "\n".join(lines) + "\n"


def self_check():
    entries = load_refs()
    ids = [e["arxiv"] for e in entries]
    assert len(set(ids)) == 11, "duplicate arXiv ids"
    print(f"OK: 11 entries parsed, ids={sorted(i for i in ids)}")
    ws = render_worksheet(entries)
    assert "判据③" in ws and len([l for l in ws.splitlines() if l.startswith("### [")]) == 11
    print(f"OK: worksheet rendered, {len(ws)} chars, 11 sections")
    return ws


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else f"{BASE}/papers/p13f-artifacts/p13f2_paper_check_checklist.md"
    ws = self_check()
    with open(out, "w", encoding="utf-8") as f:
        f.write(ws)
    print(f"WROTE {out} ({len(ws.encode('utf-8'))} bytes)")
