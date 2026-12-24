#!/usr/bin/env python3
"""Task 04 - rank three margin improvements and estimate their impact (synthetic practice data).
Usage: python scenarios.py [input/retail-sales-clean.csv] [output_dir] [assumptions.json]
Observed values are computed from the data; scenario values are illustrative estimates driven by explicit assumptions (never guarantees).
Needs Python 3.9+, pandas."""
import sys, os, json
import pandas as pd

DEFAULTS = dict(
    cost_cut=0.02,                      # A: unit-cost reduction on all non-returned cost
    returns_cut=0.25, returns_cats=["Electronics", "Accessories"],   # B: share of returned lines in these categories avoided
    price_up=0.02, elasticity=-0.5, price_region="South",            # C: price rise in one region; units change = elasticity x price rise
)
LIMITS = dict(cost_cut=(0, 0.10), returns_cut=(0, 1.0), price_up=(0, 0.10), elasticity=(-3.0, 0.0))   # documented constraints

def check(p):
    for k, (lo, hi) in LIMITS.items():
        if not (lo <= p[k] <= hi): raise ValueError(f"assumption '{k}'={p[k]} outside allowed range [{lo}, {hi}]")
    return p

def load(path):
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    for c in ("quantity", "unit_price", "unit_cost", "returned"): d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["quantity", "unit_price", "unit_cost", "returned"])
    d = d[(d.quantity > 0) & (d.unit_price > 0) & (d.unit_cost >= 0) & d.returned.isin([0, 1])].drop_duplicates("order_id")
    d["month"] = d["date"].str[:7]; return d.reset_index(drop=True)

def run(d, cost_cut=0.0, returns_cut=0.0, returns_cats=(), price_up=0.0, elasticity=0.0, price_region=""):
    """Row-level engine. w = expected share of the row that counts as a (non-returned) sale."""
    w = (d.returned == 0).astype(float)
    w = w.where(~((d.returned == 1) & d.category.isin(list(returns_cats))), returns_cut)          # B
    price = d.unit_price * (1 + price_up * (d.region == price_region))                            # C price
    qty = d.quantity * (1 + elasticity * price_up * (d.region == price_region))                   # C units
    cost = d.unit_cost * (1 - cost_cut)                                                           # A
    net = float((w * qty * price).sum()); c = float((w * qty * cost).sum())
    return dict(net_sales=net, cost=c, gross_profit=net - c, margin=(net - c) / net if net else None)

def analyse(d, p):
    base = run(d); out = {"baseline": base}
    A = dict(cost_cut=p["cost_cut"]); B = dict(returns_cut=p["returns_cut"], returns_cats=p["returns_cats"])
    C = dict(price_up=p["price_up"], elasticity=p["elasticity"], price_region=p["price_region"])
    levers = [("A", f"Cut unit costs {p['cost_cut']:.0%} (supplier terms)", A),
              ("B", f"Avoid {p['returns_cut']:.0%} of returns in {' and '.join(p['returns_cats'])}", B),
              ("C", f"Raise {p['price_region']} prices {p['price_up']:.0%} (unit change {p['elasticity']*p['price_up']:.1%})", C)]
    rows = []
    for k, name, kw in levers:
        s = run(d, **kw)
        rows.append(dict(lever=k, action=name, scenario_net_sales=s["net_sales"], scenario_gross_profit=s["gross_profit"], scenario_margin=s["margin"],
                         gp_uplift=s["gross_profit"] - base["gross_profit"], net_sales_change=s["net_sales"] - base["net_sales"],
                         margin_change_pp=((s["margin"] - base["margin"]) * 100 if base["margin"] is not None and s["margin"] is not None else None)))
    t = pd.DataFrame(rows).sort_values("gp_uplift", ascending=False).reset_index(drop=True); t.insert(0, "rank", range(1, len(t) + 1))
    comb = run(d, **{**A, **B, **C}); out["combined"] = comb
    out["combined_uplift"] = comb["gross_profit"] - base["gross_profit"]
    return t, out

def observed(d):
    allv = (d.quantity * d.unit_price); nr = d.returned == 0
    net = float(allv[nr].sum()); gp = net - float((d.quantity * d.unit_cost)[nr].sum())
    o = dict(transactions=len(d), returned=int(d.returned.sum()), net_sales=net, gross_profit=gp, margin=(gp / net if net else None),
             return_rate=(float(d.returned.mean()) if len(d) else None), returned_line_value=float(allv[~nr].sum()),
             returned_value_share=(float(allv[~nr].sum() / allv.sum()) if len(d) else None))
    def grp(col):
        if len(d) == 0: return pd.DataFrame(columns=["transactions", "returned", "return_rate", "net_sales", "gross_profit", "returned_value", "margin"])
        g = d.assign(rev=allv, cost=d.quantity * d.unit_cost).groupby(col).apply(lambda s: pd.Series(dict(
            transactions=len(s), returned=int(s.returned.sum()), return_rate=s.returned.mean(), net_sales=s.loc[s.returned == 0, "rev"].sum(),
            gross_profit=s.loc[s.returned == 0, "rev"].sum() - s.loc[s.returned == 0, "cost"].sum(),
            returned_value=s.loc[s.returned == 1, "rev"].sum())), include_groups=False)
        g["margin"] = g.gross_profit / g.net_sales.where(g.net_sales != 0); return g
    return o, grp("category"), grp("region"), grp("month")

def sensitivity(d, p):
    cases = {"A": ("cost_cut", [0.01, p["cost_cut"], 0.03]), "B": ("returns_cut", [0.10, p["returns_cut"], 0.50]), "C": ("price_up", [0.01, p["price_up"], 0.03])}
    base = run(d); rows = []
    for k, (key, vals) in cases.items():
        for lab, v in zip(("low", "base", "high"), vals):
            q = dict(p); q[key] = v; t, _ = analyse(d, check(q)); r = t[t.lever == k].iloc[0]
            rows.append(dict(lever=k, case=lab, assumption=f"{key}={v:g}", gp_uplift=r.gp_uplift, rank_in_case=int(t.index[t.lever == k][0] + 1)))
    return pd.DataFrame(rows)

def main(src, outdir, assume=None):
    p = {**DEFAULTS, **(json.load(open(assume)) if assume else {})}; check(p); os.makedirs(outdir, exist_ok=True)
    d = load(src); t, o = analyse(d, p); ob, cat, reg, mon = observed(d)
    t.to_csv(f"{outdir}/scenario-impacts.csv", index=False)
    pd.DataFrame([dict(metric=k, value=v, type="observed") for k, v in ob.items()]).to_csv(f"{outdir}/observed-metrics.csv", index=False)
    cat.to_csv(f"{outdir}/observed-by-category.csv"); reg.to_csv(f"{outdir}/observed-by-region.csv"); mon.to_csv(f"{outdir}/observed-by-month.csv")
    if len(d): sensitivity(d, p).to_csv(f"{outdir}/sensitivity.csv", index=False)
    json.dump(dict(assumptions=p, observed=ob, baseline=o["baseline"], combined=o["combined"], combined_uplift=o["combined_uplift"], ranking=t.to_dict("records")), open(f"{outdir}/results.json", "w"), indent=1, default=float)
    print(t[["rank", "lever", "action", "gp_uplift", "margin_change_pp"]].round(2).to_string(index=False)); print("combined uplift", round(o["combined_uplift"], 2))
    return t

if __name__ == "__main__":
    a = sys.argv[1:]; main(a[0] if a else "input/retail-sales-clean.csv", a[1] if len(a) > 1 else "output", a[2] if len(a) > 2 else None)
