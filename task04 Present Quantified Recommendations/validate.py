"""Task 04 validation: runs scenarios.py on normal, empty, constraint-violating and hand-calculated inputs and compares with independent calculations."""
import subprocess, sys, os, json, tempfile
import pandas as pd, openpyxl
import scenarios as S
HERE = os.path.dirname(os.path.abspath(__file__)); H = "order_id,date,region,category,quantity,unit_price,unit_cost,returned\n"
CLEAN = f"{HERE}/input/retail-sales-clean.csv"; T02 = f"{HERE}/input/task02-retail-sales-analysis.xlsx"
rows, log = [], []
def rec(i, case, exp, obs, ok, ev): rows.append((i, case, exp, obs, "PASS" if ok else "FAIL", ev)); log.append(f"{i} {'PASS' if ok else 'FAIL'}: {obs}"); print(log[-1][:170])
def near(a, b, t=0.005): return a is not None and abs(a - b) <= t
def csvfile(txt): p = tempfile.mkdtemp() + "/in.csv"; open(p, "w").write(txt); return p

# T01 normal: baseline = Task 02; each lever equals an independent closed-form calculation; ranking A > B > C
d = S.load(CLEAN); t, o = S.analyse(d, S.DEFAULTS)
s2 = openpyxl.load_workbook(T02, data_only=True)["Summary"]; k = {s2.cell(r, 1).value: s2.cell(r, 2).value for r in range(4, 13)}
raw = pd.read_csv(CLEAN); raw["rev"] = raw.quantity * raw.unit_price; raw["cost"] = raw.quantity * raw.unit_cost
nr = raw[raw.returned == 0]; cost0 = nr.cost.sum()
expA = 0.02 * cost0
rb = raw[(raw.returned == 1) & raw.category.isin(["Electronics", "Accessories"])]; expB = 0.25 * (rb.rev - rb.cost).sum()
sN = nr[nr.region == "South"]; expC = (sN.rev.sum() * 1.02 * 0.99 - sN.cost.sum() * 0.99) - (sN.rev.sum() - sN.cost.sum())
got = {r.lever: r.gp_uplift for r in t.itertuples()}
ok = (near(o["baseline"]["net_sales"], k["Net sales (non-returned rows)"]) and near(o["baseline"]["gross_profit"], k["Gross profit"]) and near(got["A"], expA) and near(got["B"], expB) and near(got["C"], expC) and list(t.lever) == ["A", "B", "C"])
rec("T01", "Normal input (483 clean rows): baseline reconciles to Task 02; three scenario uplifts equal independent closed-form calculations; ranking by GP uplift",
    f"Baseline net sales {k['Net sales (non-returned rows)']:,.2f} and GP {k['Gross profit']:,.2f}; uplift A {expA:,.2f}, B {expB:,.2f}, C {expC:,.2f}; rank A, B, C",
    f"Baseline net sales {o['baseline']['net_sales']:,.2f} and GP {o['baseline']['gross_profit']:,.2f}; uplift A {got['A']:,.2f}, B {got['B']:,.2f}, C {got['C']:,.2f}; rank {', '.join(t.lever)}",
    ok, "output/scenario-impacts.csv; output/results.json")

# T02 empty input: header-only file
od = tempfile.mkdtemp(); r = subprocess.run([sys.executable, f"{HERE}/scenarios.py", csvfile(H), od], capture_output=True, text=True)
res = json.load(open(f"{od}/results.json")) if os.path.exists(f"{od}/results.json") else {}
ok = r.returncode == 0 and res.get("baseline", {}).get("net_sales") == 0 and all(x["gp_uplift"] == 0 for x in res.get("ranking", [{"gp_uplift": 1}])) and res.get("observed", {}).get("transactions") == 0
rec("T02", "Missing or empty input (header-only CSV)", "No crash; 0 transactions; baseline 0; every uplift 0; margin values empty, not errors",
    f"exit code {r.returncode}; transactions={res.get('observed', {}).get('transactions')}; baseline net sales={res.get('baseline', {}).get('net_sales')}; uplifts={[x['gp_uplift'] for x in res.get('ranking', [])]}; stderr='{r.stderr[-80:]}'", ok, "evidence/validation-run-log.txt (T02)")

# T03 constraint violation: assumptions outside documented limits are rejected, nothing is written
bad = []; 
for name, val in (("price_up", 0.25), ("returns_cut", 1.5), ("cost_cut", -0.05)):
    p = tempfile.mkdtemp() + "/a.json"; json.dump({name: val}, open(p, "w")); od = tempfile.mkdtemp()
    r = subprocess.run([sys.executable, f"{HERE}/scenarios.py", CLEAN, od, p], capture_output=True, text=True)
    bad.append((name, val, r.returncode != 0 and "outside allowed range" in r.stderr, os.path.exists(f"{od}/scenario-impacts.csv")))
ok = all(b[2] and not b[3] for b in bad)
rec("T03", "Constraint violation: assumptions outside documented limits (price rise 25%, returns avoided 150%, negative cost cut)",
    "Each run stops with 'outside allowed range' error and writes no output file", "; ".join(f"{n}={v}: rejected={rj}, output written={w}" for n, v, rj, w in bad), ok, "evidence/validation-run-log.txt (T03)")

# T04 hand-calculated 4-row dataset
t4 = H + "O1,2026-01-05,East,Home,10,100,60,0\nO2,2026-01-06,East,Home,4,50,30,1\nO3,2026-01-07,South,Office,5,200,120,0\nO4,2026-01-08,South,Home,2,100,50,1\n"
d4 = S.load(csvfile(t4)); p4 = dict(cost_cut=0.10, returns_cut=0.5, returns_cats=["Home"], price_up=0.10, elasticity=-0.5, price_region="South")
t4r, o4 = S.analyse(d4, p4); g = {r.lever: r.gp_uplift for r in t4r.itertuples()}
ok = near(o4["baseline"]["net_sales"], 2000) and near(o4["baseline"]["gross_profit"], 800) and near(g["A"], 120) and near(g["B"], 90) and near(g["C"], 75) and near(o4["combined_uplift"], 299.75) and near(o4["combined"]["net_sales"], 2249.5) and list(t4r.lever) == ["A", "B", "C"]
rec("T04", "Hand-calculated 4-row synthetic dataset (cost cut 10%, 50% of Home returns avoided, South price +10% with units -5%)",
    "Baseline net 2,000, GP 800; uplift A 120, B 90, C 75 (rank A, B, C); combined net 2,249.50, uplift 299.75",
    f"Baseline net {o4['baseline']['net_sales']}, GP {o4['baseline']['gross_profit']}; uplift A {g['A']:.2f}, B {g['B']:.2f}, C {g['C']:.2f}; rank {', '.join(t4r.lever)}; combined net {o4['combined']['net_sales']:.2f}, uplift {o4['combined_uplift']:.2f}",
    ok, "evidence/validation-run-log.txt (T04)")

# T05 ranking responds to assumptions and is deterministic
q = dict(S.DEFAULTS, cost_cut=0.002); tq, _ = S.analyse(d, q); t2_, _ = S.analyse(d, S.DEFAULTS)
srt = list(tq.gp_uplift) == sorted(tq.gp_uplift, reverse=True)
ok = list(tq.lever) == ["B", "C", "A"] and srt and t.equals(t2_)
rec("T05", "Ranking logic: shrink the cost-cut assumption to 0.2%, rerun, and repeat the base run",
    "With cost cut 0.2% lever A uplift ~909 falls to rank 3 (order B, C, A), table sorted descending; base case identical on rerun",
    f"order {', '.join(tq.lever)}; uplifts {[round(x, 2) for x in tq.gp_uplift]}; sorted descending={srt}; base rerun identical={t.equals(t2_)}", ok, "evidence/validation-run-log.txt (T05)")

# T06 observed figures cited in memo/deck match independent sources
ob, cat, reg, mon = S.observed(d)
s2m = openpyxl.load_workbook(T02, data_only=True)["Summary"]
t2mon = {s2m.cell(r_, 1).value: s2m.cell(r_, 7).value for r_ in range(27, 32)}
t2cat = {s2m.cell(r_, 1).value: (s2m.cell(r_, 7).value, s2m.cell(r_, 8).value) for r_ in range(36, 40)}
ok = (near(ob["net_sales"], 699180) and near(ob["gross_profit"], 244662.88) and near(ob["returned_line_value"], 55790) and ob["returned"] == 39
      and all(near(mon.margin[m], v, 1e-9) for m, v in t2mon.items()) and all(near(cat.margin[c], m_, 1e-9) and near(cat.return_rate[c], rr, 1e-9) for c, (m_, rr) in t2cat.items()))
rec("T06", "Observed values quoted in the memo and deck (net sales, gross profit, returned value, monthly and category margins, return rates) vs Task 02 workbook",
    "Net sales 699,180.00; GP 244,662.88; 39 returns worth 55,790; all 5 monthly margins and 4 category margins/return rates equal Task 02",
    f"Net sales {ob['net_sales']:,.2f}; GP {ob['gross_profit']:,.2f}; {ob['returned']} returns worth {ob['returned_line_value']:,.0f}; monthly margins match={all(near(mon.margin[m], v, 1e-9) for m, v in t2mon.items())}; category figures match={all(near(cat.margin[c], m_, 1e-9) for c, (m_, rr) in t2cat.items())}",
    ok, "output/observed-*.csv; input/task02-retail-sales-analysis.xlsx")

df = pd.DataFrame(rows, columns=["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
df.to_csv(f"{HERE}/evidence/validation-results.csv", index=False); df.to_csv(f"{HERE}/evidence/validation-template-completed.csv", index=False)
open(f"{HERE}/evidence/validation-run-log.txt", "w").write("\n".join(log) + "\n")
