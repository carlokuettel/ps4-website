"""Data loading and regressions for the website (same specification as our PS3 replication).

Main specification (Frydman & Hilt 2017, Table 4):
    y_it = firm FE + year FE + theta1 * (share_i x post1920_t) + theta2 * (share_i x trend_t)
           + log(lagged assets) + outcome-specific control + error
with standard errors clustered by firm.
"""

from pathlib import Path

import warnings

import pandas as pd
import statsmodels.formula.api as smf

# some year dummies are collinear with the firm dummies in small samples – harmless for theta1
warnings.filterwarnings("ignore", message="The design matrix is rank-deficient")
warnings.filterwarnings("ignore", category=UserWarning, module="statsmodels")

DATA = Path(__file__).resolve().parent.parent / "data"

# outcome -> label, unit for display, extra control (railroads), extra control (industrials & utilities)
OUTCOMES = {
    "intrate":    {"label": "Interest rate on debt", "short": "Interest rate", "pp": True,
                   "extra": "+ interest3", "extra_iu": "+ interest3 + int3util"},
    "investment": {"label": "Investment rate", "short": "Investment", "pp": True,
                   "extra": "", "extra_iu": ""},
    "bvlev":      {"label": "Leverage (debt / assets)", "short": "Leverage", "pp": True,
                   "extra": "+ bfdebt3", "extra_iu": "+ bfdebt3"},
    "q":          {"label": "Firm value (Tobin's q)", "short": "Tobin's q", "pp": False,
                   "extra": "+ surplus3", "extra_iu": "+ surplus3"},
}
EVENT_YEARS = list(range(1906, 1930))  # 1905 = reference year


def load_data():
    """Railroad panel (accounting + board data) and industrials/utilities panel."""
    acct = pd.read_stata(DATA / "acctgdat.dta")
    board = pd.read_stata(DATA / "boarddat.dta")
    iu = pd.read_stata(DATA / "indutil.dta")
    new_cols = [c for c in board.columns if c not in acct.columns] + ["RRid", "year"]
    rr = acct.merge(board[new_cols], on=["RRid", "year"], how="left")
    rr["year"] = rr["year"].astype(int)
    iu["year"] = iu["year"].astype(int)
    return rr, iu


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


def _controls(extra):
    return ["lLassets"] + [c.strip() for c in extra.replace("+", " ").split()]


def fit(df, y, treatment, extra, firm="RRid"):
    """OLS with firm FE, year FE and SE clustered by firm. `treatment` is a list of regressors."""
    d = df.dropna(subset=[y] + treatment + _controls(extra))
    formula = f"{y} ~ {' + '.join(treatment)} + lLassets {extra} + C({firm}) + C(year)"
    return smf.ols(formula, data=d).fit(cov_type="cluster", cov_kwds={"groups": d[firm]})


def coef(m, var):
    """theta, SE, p-value, 95% CI and N for one coefficient."""
    lo, hi = m.conf_int().loc[var]
    return {"theta": m.params[var], "se": m.bse[var], "p": m.pvalues[var],
            "lo": lo, "hi": hi, "n": int(m.nobs)}


# --- Event study: one coefficient per year, high board underwriting vs. other railroads ---
def event_study(rr, y):
    df = rr.copy()
    for yr in EVENT_YEARS:
        df[f"hy_{yr}"] = df["highundw13"] * (df["year"] == yr)
    terms = [f"hy_{yr}" for yr in EVENT_YEARS]
    m = fit(df.dropna(subset=["highundw13"]), y, terms, OUTCOMES[y]["extra"])
    ci = m.conf_int().loc[terms]
    out = pd.DataFrame({"year": EVENT_YEARS, "phi": m.params[terms].values,
                        "lo": ci[0].values, "hi": ci[1].values})
    ref = pd.DataFrame({"year": [1905], "phi": [0.0], "lo": [0.0], "hi": [0.0]})
    return pd.concat([ref, out], ignore_index=True)


def pretrend_p(rr, y):
    """Joint F-test that the event-study gaps for 1906-1913 (before the law) are all zero. p-value."""
    df = rr.copy()
    for yr in EVENT_YEARS:
        df[f"hy_{yr}"] = df["highundw13"] * (df["year"] == yr)
    m = fit(df.dropna(subset=["highundw13"]), y, [f"hy_{yr}" for yr in EVENT_YEARS], OUTCOMES[y]["extra"])
    return float(m.f_test(", ".join(f"hy_{yr} = 0" for yr in range(1906, 1914))).pvalue)


# --- Robustness playground ---------------------------------------------------------
def playground(rr, y, measure="share", cutoff=0.9, trend=True, drop_ids=(), years=(1905, 1929)):
    """Re-estimate the main specification with the reader's choices. Returns the coefficient on
    treatment x post-1920 and the size of the treated / comparison group."""
    df = rr[(rr["year"] >= years[0]) & (rr["year"] <= years[1]) & (~rr["RRid"].isin(drop_ids))].copy()
    df = df.dropna(subset=["pctundw13"])
    if measure == "share":
        df["treat"] = df["pctundw13"]
    else:
        # "tied" if the 1913 share is at least the cut-off (small tolerance: shares of 0.9 are stored as 0.8999999)
        df["treat"] = (df["pctundw13"] >= cutoff - 1e-6).astype(float)
    df["treat_post"] = df["treat"] * df["post20"]
    df["treat_trend"] = df["treat"] * df["time"]
    treatment = ["treat_post", "treat_trend"] if trend else ["treat_post"]
    m = fit(df, y, treatment, OUTCOMES[y]["extra"])
    res = coef(m, "treat_post")
    firms = df.groupby("RRid")["treat"].first()
    res["n_firms"] = int(firms.size)
    res["n_treated"] = int((firms > 0).sum()) if measure == "share" else int((firms == 1).sum())
    return res


def railroad_list(rr):
    """Railroads in the main sample (with a 1913 share), with name and size in 1913."""
    d = rr.dropna(subset=["pctundw13"])
    names = d.groupby("RRid")["cname"].first()
    size = d[d["year"] == 1913].set_index("RRid")["assets"]
    out = pd.DataFrame({"name": names, "assets13": size}).reset_index()
    return out.sort_values("name")


def railroad_table(rr, loo):
    """One row per railroad: name, 1913 share, group, size, and theta1 when this railroad is left out."""
    d = rr.dropna(subset=["pctundw13"])
    first = d.groupby("RRid").agg(name=("cname", "first"), share=("pctundw13", "first"))
    first["assets13"] = d[d["year"] == 1913].set_index("RRid")["assets"]
    first["group"] = ["Fully tied" if v >= 0.9 - 1e-6 else "Partly tied" if v > 0 else "Not tied"
                      for v in first["share"]]   # tolerance: shares of 0.9 are stored as 0.8999999
    wide = loo.pivot(index="RRid", columns="outcome", values="theta")
    out = first.join(wide.add_prefix("loo_")).reset_index()
    return out.sort_values("share", ascending=False)


def treatment_shares(rr):
    """One 1913 share per railroad (for the histogram)."""
    return rr.dropna(subset=["pctundw13"]).groupby("RRid")["pctundw13"].first()


def mean_1920(rr, y):
    return float(rr.loc[rr["year"] == 1920, y].mean())


def group_means(rr, y):
    """Average outcome per year for fully tied railroads (high board underwriting) and all others."""
    d = rr.dropna(subset=["highundw13", "pctundw13", y])
    g = d.groupby(["year", "highundw13"])[y].mean().unstack()
    return pd.DataFrame({"year": g.index, "tied": g[1.0].values, "other": g[0.0].values})


# --- Full regression table (like Table 4 of the paper) ---------------------------------
CONTROL_LABELS = {"lLassets": "Firm size (log lagged assets)"}


def full_table(df, sample="rr"):
    """All coefficients of the main specification for the four outcomes of one sample.
    Returns {outcome: {"coefs": {var: (b, se, p)}, "controls": [...], "n", "r2", "mean20"}}."""
    firm, key = ("RRid", "extra") if sample == "rr" else ("ID", "extra_iu")
    out = {}
    for y, o in OUTCOMES.items():
        m = fit(df, y, ["pctundw13post20", "pctundw13trend"], o[key], firm)
        extra = _controls(o[key])[1:]
        coefs = {v: (m.params[v], m.bse[v], m.pvalues[v])
                 for v in ["pctundw13post20", "pctundw13trend", "lLassets"] + extra}
        # 1920 mean as reported in the paper: all railroads; for industrials & utilities the regression sample
        d = df if sample == "rr" else df.dropna(subset=[y, "pctundw13post20", "pctundw13trend"] + _controls(o[key]))
        out[y] = {"coefs": coefs, "controls": extra, "n": int(m.nobs), "r2": m.rsquared,
                  "mean20": float(d.loc[d["year"] == 1920, y].mean())}
    return out


# --- Our extensions from PS3 (E1, E4, E6) ----------------------------------------------
def ext_no_trend(rr):
    """E1: theta1 with and without the differential trend, for all four outcomes."""
    rows = []
    for y, o in OUTCOMES.items():
        for trend in (True, False):
            t = ["pctundw13post20", "pctundw13trend"] if trend else ["pctundw13post20"]
            c = coef(fit(rr, y, t, o["extra"]), "pctundw13post20")
            rows.append({"outcome": y, "spec": "With trend (paper)" if trend else "Without trend", **c})
    return pd.DataFrame(rows)


def ext_three_groups(rr):
    """E6: replace the share by two dummies (partial: 0 < share < 0.9, full: share >= 0.9; reference: 0),
    each interacted with post-1920 and the trend. Also tests linearity: partial = mean share x full."""
    df = rr.dropna(subset=["pctundw13"]).copy()
    s = df["pctundw13"]
    df["full"] = (s >= 0.9 - 1e-6).astype(float)
    df["partial"] = ((s > 0) & (s < 0.9 - 1e-6)).astype(float)
    for g in ("full", "partial"):
        df[f"{g}_post"] = df[g] * df["post20"]
        df[f"{g}_trend"] = df[g] * df["time"]
    firms = df.groupby("RRid")["pctundw13"].first()
    k = float(firms[(firms > 0) & (firms < 0.9 - 1e-6)].mean())     # mean share in the partial group
    rows = []
    for y, o in OUTCOMES.items():
        m = fit(df, y, ["partial_post", "full_post", "partial_trend", "full_trend"], o["extra"])
        p_lin = float(m.t_test(f"partial_post - {k} * full_post = 0").pvalue)
        for g in ("partial", "full"):
            rows.append({"outcome": y, "group": g, **coef(m, f"{g}_post"), "p_linear": p_lin})
    counts = {"none": int((firms == 0).sum()), "partial": int(((firms > 0) & (firms < 0.9 - 1e-6)).sum()),
              "full": int((firms >= 0.9 - 1e-6).sum()), "k": k}
    return pd.DataFrame(rows), counts


def ext_leave_one_out(rr):
    """E4: re-estimate the main specification 71 times, each time without one railroad."""
    names = rr.dropna(subset=["pctundw13"]).groupby("RRid")["cname"].first()
    rows = []
    for rid, name in names.items():
        d = rr[rr["RRid"] != rid]
        for y, o in OUTCOMES.items():
            c = coef(fit(d, y, ["pctundw13post20", "pctundw13trend"], o["extra"]), "pctundw13post20")
            rows.append({"outcome": y, "RRid": rid, "name": name, "theta": c["theta"], "p": c["p"]})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    # pre-computes the 284 leave-one-out regressions for the website:  python -m src.analysis
    rr, _ = load_data()
    ext_leave_one_out(rr).to_csv(DATA / "leave_one_out.csv", index=False)
    print("saved", DATA / "leave_one_out.csv")
