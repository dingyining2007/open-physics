#!/usr/bin/env python3
"""P13-f-1 · 11 篇取文键的 arXiv API 题目校验（P13-f 批准前的最后卡点消除）

背景：P13-f-0（2026-12-06）已从 2604.28035 参考文献表解析出 11 个 arXiv 编号
（编号二手来自原文）。本轮把这 11 个编号逐一回读 arXiv API，把「编号↔题目」
二次校验落盘，P13-f 批准后即可无卡点批量取 PDF。

做法（一条命令可复跑，¥0）：
  - 每批 3 个 id 走 export.arxiv.org/api/query（走 10808 代理），批间 sleep 13s
  - 429 时 sleep 15s 重试，同批最多 3 次
  - 输出：staging/papers/p13f-artifacts/refs11_arxiv_api_check.json
    每条含 ref 原始行 / arxiv / api 回读 title / latest_version / 是否命中
  - 末尾打印 11/11 三行核对表；缺编号或 API 回读失败的标「未确认」

自检：
  - 11 条全部有 arxiv 字段
  - API 返回条目数 == 请求数（防 429 吞条目）
  - 任一条目 title 为空 → 退出码 1
"""
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REFS11 = HERE / "p13f_refs_11.json"
OUT = HERE / "papers" / "p13f-artifacts" / "refs11_arxiv_api_check.json"
PROXY = "socks5h://127.0.0.1:10808"
BATCH = 3
SLEEP = 13
MAX_RETRY = 3

ARXIV = [
    "1512.01544", "2012.14000", "2510.08006", "1807.11357",
    "1606.07494", "2312.12202", "2404.14151", "2301.04331",
    "1205.0538", "2402.03096", "1406.5363",
]


def curl_api(ids, out):
    url = "http://export.arxiv.org/api/query?id_list=" + ",".join(ids) + \
        "&max_results=" + str(len(ids))
    for attempt in range(1, MAX_RETRY + 1):
        r = subprocess.run(
            ["curl", "-sL", "--max-time", "60", "-x", PROXY, url, "-o", str(out)],
        )
        data = Path(out).read_bytes()
        if r.returncode == 0 and data.count(b"<entry>") == len(ids):
            return data
        print(f"  batch {ids} attempt {attempt}: entry={data.count(b'<entry>')}/{len(ids)}, retry")
        time.sleep(15)
    return Path(out).read_bytes() if Path(out).exists() else b""


def parse(xml, ids):
    # ⚠️ arXiv id_list 返回按编号字典序，不保证请求序——必须按 <id> 里的编号对齐
    entries = re.findall(r"<entry>.*?</entry>", xml.decode("utf-8", errors="replace"), re.S)
    by_id = {}
    for e in entries:
        v = re.search(r"arxiv\.org/abs/([^<\s]+)</id>", e)
        if v:
            key = v.group(1).split("v")[0]
            t = re.search(r"<title>(.*?)</title>", e, re.S)
            by_id[key] = {
                "api_title": re.sub(r"\s+", " ", (t.group(1) if t else "")).strip(),
                "latest_version": v.group(1),
            }
    out = []
    for idv in ids:
        e = by_id.get(idv, {})
        out.append({
            "arxiv": idv,
            "api_title": e.get("api_title", ""),
            "latest_version": e.get("latest_version"),
            "ok": bool(e.get("api_title")),
        })
    return out


def main():
    src = json.loads(Path("/tmp/p13f_refs_11.json").read_text())
    by_arxiv = {r["arxiv"]: r for r in src["refs"]}
    missing_keys = [a for a in ARXIV if a not in by_arxiv]
    if missing_keys:
        print("FATAL: refs11 缺编号", missing_keys)
        sys.exit(1)

    results = []
    for i in range(0, len(ARXIV), BATCH):
        chunk = ARXIV[i:i + BATCH]
        print("fetching", chunk)
        xml = curl_api(chunk, "/tmp/p13f_batch.xml")
        if not xml:
            print("FATAL: API 回读失败", chunk)
            sys.exit(1)
        results.extend(parse(xml, chunk))
        if i + BATCH < len(ARXIV):
            time.sleep(SLEEP)

    rec = []
    for r in results:
        src_entry = by_arxiv[r["arxiv"]]
        ref_id = src_entry.get("ref") or src_entry.get("ref_id")
        ref_raw = src_entry.get("entry") or src_entry.get("ref_raw")
        # 题目命中校验：API 题目中至少 2 个长实词出现在原文条目里
        api_words = [w for w in re.sub(r"[\$^_{}\\]", "", r["api_title"]).lower().split() if len(w) > 4]
        ref_low = (ref_raw or "").lower()
        # Nature 539(2016)69-71 在原文条目里常写成「69 71」（PDF 提取丢 dash）→ 归一化
        ref_low2 = re.sub(r"\b(\d{1,3})\s+(\d{1,3})\b", r"\1-\2", ref_low)
        hits = [w for w in api_words if w in ref_low or w in ref_low2]
        # 短标题特例：API 题目总长 ≤25 字符（如「Lattice QCD for Cosmology」）
        # → 1 个强词命中即放行，防误伤
        short_title = len(re.sub(r"[\$^_{}\\]", "", r["api_title"]).strip()) <= 25
        hit_ok = len(hits) >= 2 or (short_title and len(hits) >= 1)
        rec.append({
            "ref_id": ref_id,
            "ref_raw": ref_raw,
            "arxiv": r["arxiv"],
            "doi": src_entry.get("doi"),
            "api_title": r["api_title"],
            "latest_version": r["latest_version"],
            "title_hit_words": hits,
            "title_hit": hit_ok,
            "checked": r["ok"],
        })
    ok = (sum(1 for x in rec if x["checked"]) == len(rec)) and \
         (sum(1 for x in rec if x["title_hit"]) == len(rec))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "source": str(REFS11),
        "checked_at": time.strftime("%Y-%m-%d %H:%M %Z", time.gmtime()),
        "ok": ok,
        "total": len(rec),
        "entries": rec,
    }, ensure_ascii=False, indent=2))

    print(f"\n=== P13-f-1 题目校验 {ok}/{len(rec)} ===")
    for x in rec:
        m_api = "✅" if x["checked"] else "❓未确认"
        m_hit = "✅" if x["title_hit"] else "❓未确认(命中词<2)"
        print(f"{m_api}{m_hit} [{x['ref_id']}] {x['arxiv']} v={x['latest_version']} | {x['api_title'][:60]} | hit={x['title_hit_words'][:4]}")
    if not ok:
        print("存在未确认条目，退出码 1（不写正式文档）")
        sys.exit(1)


if __name__ == "__main__":
    main()
