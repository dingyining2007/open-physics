#!/usr/bin/env python3
"""W5 · W4 派生周度复检：P1/P2 双判死线例行复跑 + §6.22 五数值 + 全量 7 脚本复跑（¥0、离线、零外发）

用法：python3 scripts/w5_weekly_rerun_check.py
  ① 内联复算 P1/P2 双判死线与 §6.22 登记值
  ② 逐条复跑 7 个存量脚本（子进程，捕获末行自检结果）
退出码：0=全部 PASS；1=任一 FAIL
"""
import subprocess, sys

def check(label, got, exp, tol=0):
    ok = (abs(got-exp) <= max(tol, exp*1e-9)) if tol else (got == exp)
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}: {got}" + ("" if ok else f" (expected {exp})"))
    return ok

results = []

# ---- ① P1/P2 双判死线 + §6.22 五数值（与 §6.24 机检同式） ----
print("== P1/P2 双判死线 ==")
results.append(check("P1 判死线 5.0e-16*1.16", 5.0e-16*1.16, 5.8e-16, tol=1e-18))
results.append(check("P2 触发线 1.2e-26", 1.2e-26, 1.2e-26))
results.append(check("P2 比值 5.8e-16/1.2e-26", 5.8e-16/1.2e-26, 4.833e10, tol=4.833e10*1e-3))

print("== §6.22 五数值 ==")
results.append(check("sigma_exp", 1.8e-26/1.645, 1.0942e-26, tol=1e-30))
results.append(check("L2 1σ", 1.0942e-26/5.0e-16, 2.188e-11, tol=2.188e-11*1e-3))
results.append(check("L3 1σ", 1.0942e-26/1.2e-16, 9.119e-11, tol=9.119e-11*1e-3))
results.append(check("L2(+16%)", 1.8e-26/(5.0e-16*1.16), 3.103e-11, tol=3.103e-11*1e-3))
results.append(check("包络 L3 90%CL", 1.8e-26/1.2e-16, 1.500e-10, tol=1.5e-10*1e-3))

# ---- ② 全量 7 脚本复跑 ----
SCRIPTS = [
    "scripts/week1_consistency_check.py",
    "scripts/w2_precision_claims_check.py",
    "scripts/w2b_18pct_closure.py",
    "scripts/d1_theta_limit_consistency.py",
    "scripts/d2_theta_limit_precision_decomposition.py",
    "scripts/d3_sigma_caliber_check.py",
    "scripts/d3_theta_limit_queue_check.py",
]
print("== 7 脚本全量复跑 ==")
for s in SCRIPTS:
    try:
        r = subprocess.run([sys.executable, s], capture_output=True, text=True, timeout=300)
        tail = [l for l in r.stdout.strip().splitlines() if l.strip()][-3:]
        ok = (r.returncode == 0)
        results.append(ok)
        print(f"  [{'PASS' if ok else 'FAIL'}] {s} rc={r.returncode} :: {' | '.join(tail)}")
    except Exception as e:
        results.append(False)
        print(f"  [FAIL] {s} :: {e}")

npass = sum(1 for x in results if x)
total = len(results)
print(f"W5 self-check: {npass}/{total} PASS")
sys.exit(0 if npass == total else 1)
