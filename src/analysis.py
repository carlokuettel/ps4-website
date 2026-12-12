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


# --- Table: main result (railroads) and falsification test (industrials & utilities) ---
def main_table(rr, iu):
    rows = []
    for sample, df, firm, key in [("Railroads (affected by the law)", rr, "RRid", "extra"),
                                  ("Industrials & utilities (not affected)", iu, "ID", "extra_iu")]:
        for y, o in OUTCOMES.items():
            m = fit(df, y, ["pctundw13post20", "pctundw13trend"], o[key], firm)
            c = coef(m, "pctundw13post20")
            rows.append({"Sample": sample, "Outcome": o["short"],
                         "Effect after 1920 (θ1)": f"{c['theta']:.3f}{stars(c['p'])}",
                         "Std. error": f"({c['se']:.3f})", "p-value": round(c["p"], 3),
                         "Observations": c["n"]})
    return pd.DataFrame(rows)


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
