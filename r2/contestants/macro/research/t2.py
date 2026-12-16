import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X = X.ffill()
prem = (X["cb_btc"] / C["btc"] - 1)
prem_e = (X["cb_eth"] / C["eth"] - 1)
regs = {}
for n in (20, 50, 100, 200): regs[f"spx>ma{n}"] = X["spx"] > ma(X["spx"], n)
for n in (20, 50, 100): regs[f"ndx>ma{n}"] = X["ndx"] > ma(X["ndx"], n)
for n in (10, 20, 50): regs[f"vix<ma{n}"] = X["vix"] < ma(X["vix"], n)
for t in (20, 25, 30): regs[f"vix<{t}"] = X["vix"] < t
for n in (14, 30, 60, 90): regs[f"stab_g{n}>0"] = X["stable_usd"].pct_change(n) > 0
for n in (14, 30, 60): regs[f"stab_g{n}>med"] = X["stable_usd"].pct_change(n) > X["stable_usd"].pct_change(n).rolling(365, min_periods=180).median()
for n in (30, 60, 120): regs[f"usd<ma{n}"] = X["usd_broad"] < ma(X["usd_broad"], n)
for n in (3, 7, 14, 30): regs[f"prem{n}>0"] = ma(prem, n) > 0
for n in (7, 30): regs[f"prem{n}>ma90"] = ma(prem, n) > ma(prem, 90)
for n in (7, 30): regs[f"premE{n}>0"] = ma(prem_e, n) > 0
for t in (20, 30): regs[f"fng>{t}"] = X["fng"] > t
for t in (70, 80): regs[f"fng<{t}"] = X["fng"] < t
for n in (7, 30): regs[f"fng{n}>ma90"] = ma(X["fng"], n) > ma(X["fng"], 90)
for t in (2.0, 2.5, 3.0): regs[f"mvrv<{t}"] = X["btc_mvrv"] < t
regs["mvrv>ma200"] = X["btc_mvrv"] > ma(X["btc_mvrv"], 200)
for n in (20, 50, 100): regs[f"10y<ma{n}"] = X["ust10y"] < ma(X["ust10y"], n)
rr = X["ust10y"] - X["be10y"]
for n in (20, 50, 100): regs[f"real<ma{n}"] = rr < ma(rr, n)
for n in (30, 90): regs[f"act>ma{n}"] = ma(X["btc_active"], 7) > ma(X["btc_active"], n)
for n in (50,): regs[f"wti>ma{n}"] = X["wti"] > ma(X["wti"], n)
regs["curve_steep"] = (X["ust10y"] - X["ust2y"]).diff(20) > 0
pd.to_pickle(regs, "regs.pkl")
ew = C.notna().astype(float).div(6)
tr50 = (C > ma(C, 50)).astype(float).where(C.notna()).div(6)
rows = []
for k, g in regs.items():
    g = g.astype(float).fillna(0)
    a = report(ew.mul(g, axis=0), "EW|" + k, False)
    b = report(tr50.mul(g, axis=0), "TR50|" + k, False)
    rows.append(dict(reg=k, on=round(g[g.index >= START].mean(), 2), ew_cal=a["cal"], ew_rec=a["rec"], ew_cagr=a["cagr"], ew_lag=a["lag1d"],
                     tr_cal=b["cal"], tr_rec=b["rec"], tr_cagr=b["cagr"], tr_yrs=b["yrs"]))
df = pd.DataFrame(rows).sort_values("tr_cal", ascending=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(df.to_string(index=False))
