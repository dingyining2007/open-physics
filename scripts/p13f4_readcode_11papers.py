#!/usr/bin/env python3
"""P13-f-4 · read-code pass over the 11 P13-f source PDFs (plain-text, offline).

For each paper (pdftotext -layout output already in
papers/p13f-artifacts/txt/<ver>.txt) we extract the *evidence sentences*
that bear on the three §6.6.5 criteria:

  c1  large-Q forbidden region: x = Q^2/(chi_t V) -> 1 (needs Q-sector data)
  c2  multi-volume: (V, Q) grid, >=3 Q sectors incl. Q=0, >=2 volumes
  c3  CP-odd channel at fixed Q != 0

Anti-false-positive rules (learned the hard way):
  * "fixed sector integral" (Borsanyi, integration method) is NOT a fixed-Q
    ensemble -> require regex `fixed[- ]topolog` / `fixed (topological)? charge`.
  * References list hits (Brower/Aoki titles) are excluded by cutting at the
    "References"/"Bibliography" heading and reporting ref-list hits separately.
  * "fixed q integration" (lower-case method name) excluded explicitly.

Output: JSON report + a compact markdown table. Exit 0 if 11/11 processed.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFS = os.path.join(ROOT, "papers", "p13f-artifacts", "refs11_arxiv_api_check.json")
TXT = os.path.join(ROOT, "p13f-artifacts", "txt")
OUT = os.path.join(ROOT, "papers", "p13f-artifacts", "p13f4_readcode_report.json")

# Positive patterns for "fixed topological charge ensemble"
FIXED_Q = re.compile(r"fixed[-\s]{0,2}(topolog\w*|charge)|fixed\s+q\s*=|q\s*=\s*0\s+(ensemble|sector)", re.I)
# Negative context that must not count
NEG = re.compile(r"fixed\s+(sector\s+integral|q\s+integration)|standard\s+\(fixed|integral\s+method", re.I)
REF_HEAD = re.compile(r"\n\s*(references|bibliography)\s*\n", re.I)


def cut_refs(text: str):
    m = list(REF_HEAD.finditer(text))
    if not m:
        return text, ""
    i = m[-1].start()  # last heading wins (body refs come after main text)
    return text[:i], text[i:]


def snippets(text: str, pat: re.Pattern, n=6, width=180):
    out = []
    for m in pat.finditer(text):
        s = text[max(0, m.start() - width): m.end() + width]
        out.append(re.sub(r"\s+", " ", s).strip())
        if len(out) >= n:
            break
    return out


def main():
    data = json.load(open(REFS, encoding="utf-8"))
    entries = data["entries"]
    assert len(entries) == 11
    rows = []
    for e in entries:
        txtp = os.path.join(TXT, e["latest_version"] + ".txt")
        if not os.path.exists(txtp):
            rows.append({"ref": e["ref_id"], "arxiv": e["arxiv"], "state": "txt-missing"})
            continue
        full = open(txtp, encoding="utf-8", errors="replace").read()
        body, refs = cut_refs(full)
        low = body.lower()
        fixed_hits = [s for s in snippets(body, FIXED_Q) if not NEG.search(s)]
        # theta-term / imaginary-theta (analytic continuation) presence
        theta = len(re.findall(r"imaginary\s+(values of\s+)?θ|imaginary\s+theta|θ\s*=\s*i", low))
        edm = len(re.findall(r"cp[-\s]?odd|electric\s+dipole|\bedm\b", low))
        q0 = len(re.findall(r"q\s*=\s*0|⟨q⟩|q\s*sector", low))
        vol = len(re.findall(r"\b(\d{2,3})\s*[³3]\s*[×x]\s*(\d{2,4})\b", body))
        ref_hits = len(FIXED_Q.findall(refs))
        rows.append({
            "ref": e["ref_id"], "arxiv": e["arxiv"], "ver": e["latest_version"],
            "state": "ok",
            "fixed_topology_hits_body": len(fixed_hits),
            "fixed_topology_refs_only": ref_hits,
            "imaginary_theta": theta,
            "cp_odd_edm": edm,
            "q0_lang": q0,
            "grid_like_tokens": vol,
            "evidence": fixed_hits[:4],
        })
    ok = sum(1 for r in rows if r["state"] == "ok")
    json.dump({"papers": ok, "total": len(rows), "rows": rows}, open(OUT, "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    print(f"[p13f4] processed {ok}/{len(rows)}; report={os.path.relpath(OUT, ROOT)}")
    for r in rows:
        if r["state"] != "ok":
            print(f"  {r['ref']:>4} {r['arxiv']:12s} {r['state']}")
            continue
        print(f"  {r['ref']:>4} {r['arxiv']:12s} {r['ver']:16s} fixedQ_body={r['fixed_topology_hits_body']:<2} "
              f"refs_only={r['fixed_topology_refs_only']:<2} imagθ={r['imaginary_theta']:<2} "
              f"cpodd={r['cp_odd_edm']:<2} q0={r['q0_lang']:<2}")
    return 0 if ok == 11 else 2


if __name__ == "__main__":
    sys.exit(main())
