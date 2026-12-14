"""Regression tables as styled HTML (dark glass look, rows fade in one after another)."""

from html import escape

from src.analysis import OUTCOMES, stars
from src.glossary import term

ORDER = ["q", "investment", "intrate", "bvlev"]          # column order as in the paper (Table 4)
HEADERS = {"q": "Tobin's q", "investment": "Investment rate", "intrate": "Interest rate", "bvlev": "Leverage"}
DECIMALS = {"pctundw13post20": 3, "pctundw13trend": 4, "lLassets": 3}
# readable names for the authors' outcome-specific controls (0/1 indicators in the data)
CONTROL_NAMES = {"surplus3": "Surplus", "interest3": "Interest", "bfdebt3": "Bonded debt",
                 "int3util": "Interest × utility"}

def coef_cell(b, se, p, dec=3):
    """Coefficient with stars and the standard error below; significant (p < 0.1) values are highlighted."""
    cls = "sig" if p < 0.1 else ""
    val = f"{b:.{dec}f}".replace("-", "−")
    return (f'<span class="b {cls}">{val}<sup>{stars(p)}</sup></span>'
            f'<span class="se">({se:.{dec}f})</span>')


def render(headers, rows, note="", highlight=None, key="t"):
    """headers: list of column titles; rows: list of (label, [cell html], css class);
    highlight: index of a column to mark (the outcome selected above the table)."""
    head = "".join(f'<th class="{"hl" if i == highlight else ""}">{escape(h)}</th>'
                   for i, h in enumerate(headers))
    body = []
    for r, (label, cells, cls) in enumerate(rows):
        tds = "".join(f'<td class="{"hl" if i == highlight else ""}">{c}</td>' for i, c in enumerate(cells))
        body.append(f'<tr class="{cls}" style="animation-delay:{0.06 * r:.2f}s"><th scope="row">{label}</th>{tds}</tr>')
    return (f'<div class="reg-wrap" data-key="{key}"><table class="reg">'
            f'<thead><tr><th></th>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'
            f'<div class="reg-note">{note}</div></div>')


def main_table_html(res, sample="rr", highlight=None):
    """Table 4 of the paper for one sample. `res` comes from analysis.full_table."""
    cols = [res[y] for y in ORDER]
    rows = []
    for var, label, cls in [("pctundw13post20", f"Effect after 1920 ({term('θ1', 'theta1', 'right')})", "main"),
                            ("pctundw13trend", f"Differential trend ({term('θ2', 'theta2', 'right')})", ""),
                            ("lLassets", "Firm size (log lagged assets)", "")]:
        rows.append((label, [coef_cell(*c["coefs"][var], dec=DECIMALS[var]) for c in cols], cls))

    # outcome-specific controls: first control of each outcome, plus a second one where it exists
    def ctrl(c, i):
        if len(c["controls"]) <= i:
            return '<span class="na">–</span>'
        v = c["controls"][i]
        return coef_cell(*c["coefs"][v]) + f'<span class="tag">{CONTROL_NAMES.get(v, v)}</span>'
    rows.append((term("Outcome-specific control", "control", "right"), [ctrl(c, 0) for c in cols], ""))
    if any(len(c["controls"]) > 1 for c in cols):
        rows.append(("Second control (utilities)", [ctrl(c, 1) for c in cols], ""))

    rows += [("Mean of outcome in 1920", [f"{c['mean20']:.3f}" for c in cols], "stat first"),
             ("Observations", [f"{c['n']:,}" for c in cols], "stat"),
             (term("R²", "r2", "right"), [f"{c['r2']:.3f}" for c in cols], "stat"),
             (term("Firm FE / Year FE", "fe", "right"), ["Yes / Yes"] * 4, "stat")]
    firms = "railroads" if sample == "rr" else "firms"
    note = (f"Standard errors in brackets, clustered by {firms[:-1]}. * p&lt;0.10, ** p&lt;0.05, *** p&lt;0.01. "
            "θ1 = effect of going from a share of 0 to a share of 1 after 1920. "
            "Highlighted = significant at 10%. Outcome-specific controls: 0/1 indicators from the authors' data.")
    hl = ORDER.index(highlight) if highlight in ORDER else None
    return render([HEADERS[y] for y in ORDER], rows, note, hl, key=f"main-{sample}")


def robustness_table_html(no_trend, groups, loo):
    """Table 3 of our PS3 report: baseline, E1, E4 and E6 for all four outcomes."""
    def nt(y, spec):
        r = no_trend[(no_trend["outcome"] == y) & (no_trend["spec"] == spec)].iloc[0]
        return coef_cell(r["theta"], r["se"], r["p"])

    def gr(y, g):
        r = groups[(groups["outcome"] == y) & (groups["group"] == g)].iloc[0]
        return coef_cell(r["theta"], r["se"], r["p"])

    def lo(y, f):
        d = loo[loo["outcome"] == y]
        if f == "range":
            return f'{d["theta"].min():.3f} to {d["theta"].max():.3f}'.replace("-", "−")
        return f'{(d["p"] < 0.05).mean():.0%}'

    rows = [('<span class="grp">A · Paper</span>Share × post-1920', [nt(y, "With trend (paper)") for y in ORDER], "main"),
            ('<span class="grp">E1 · Without trend</span>Share × post-1920', [nt(y, "Without trend") for y in ORDER], "first"),
            ('<span class="grp">E4 · Leave one railroad out</span>Range of θ1 (71 regressions)', [lo(y, "range") for y in ORDER], "first"),
            ("Share significant at 5%", [lo(y, "sig") for y in ORDER], ""),
            ('<span class="grp">E6 · Three groups</span>Partial (0 &lt; share &lt; 0.9) × post-1920', [gr(y, "partial") for y in ORDER], "first"),
            ("Full (share ≥ 0.9) × post-1920", [gr(y, "full") for y in ORDER], ""),
            ("Test: partial = 0.46 × full (p-value)",
             [f'{groups[groups["outcome"] == y]["p_linear"].iloc[0]:.2f}' for y in ORDER], "")]
    note = ("Railroads only. Controls, fixed effects and clustering as in the paper. E6: reference group = share of 0 "
            "(31 railroads); 20 partial and 20 full railroads. A large p-value in the last row means linearity is "
            "not rejected – but with about 20 railroads per group the test has little power.")
    return render([HEADERS[y] for y in ORDER], rows, note, key="robust")
