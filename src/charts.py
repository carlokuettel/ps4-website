"""Plotly charts for the website (dark, Apple-keynote style)."""

import plotly.graph_objects as go

BLUE = "#0a84ff"       # tied railroads (Apple system blue, dark mode)
BLUE_BAND = "rgba(10, 132, 255, 0.22)"
GREY = "#8e8e93"       # other railroads (Apple system grey)
ORANGE = "#ff9f0a"     # the reader's choice
TEXT = "#f5f5f7"
MUTED = "#a1a1a6"
GRID = "rgba(255, 255, 255, 0.08)"
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Inter', 'Helvetica Neue', sans-serif"

PERIODS = [  # background shading: (start, end, label, colour)
    (1904.5, 1913.5, "Before the law", "rgba(255, 255, 255, 0.025)"),
    (1913.5, 1920.5, "Law passed · bankers still on boards", "rgba(255, 159, 10, 0.07)"),
    (1920.5, 1929.5, "Bankers gone", "rgba(10, 132, 255, 0.08)"),
]
# World War I: the federal government ran the railroads from January 1918 to 1 March 1920
# (Frydman & Hilt 2017, footnote 13). Drawn as a hatched band with a label at the bottom.
FEDERAL = (1917.5, 1920.17, "World War I:<br>government runs<br>the railroads<br>(1918 – Mar 1920)")


def _federal_traces(ylo, yhi, show=True):
    x0, x1, label = FEDERAL
    band = go.Scatter(x=[x0, x1, x1, x0, x0], y=[ylo, ylo, yhi, yhi, ylo], fill="toself", mode="lines",
                      fillcolor="rgba(255,255,255,0.0)", line=dict(width=0),
                      fillpattern=dict(shape="/", fgcolor="rgba(255,255,255,0.16)" if show else "rgba(0,0,0,0)",
                                       bgcolor="rgba(0,0,0,0)", size=7, solidity=0.12),
                      hoverinfo="skip", showlegend=False)
    text = go.Scatter(x=[(x0 + x1) / 2], y=[ylo], mode="text", text=[label if show else ""],
                      textposition="top center", textfont=dict(size=10.5, color="#c7c7cc"),
                      hoverinfo="skip", showlegend=False)
    return [band, text]


def _num(v, unit=""):
    """Signed number with a real minus sign, e.g. −2.16 pp."""
    return f"{v:+.2f}{unit}".replace("-", "−")


def _clear(p):
    """p-value in plain words."""
    return ("statistically clear" if p < 0.05 else "weak evidence" if p < 0.1 else "not statistically clear") \
        + f" (p = {p:.3f})"


def _base_layout(fig, height, ytitle=None, xtitle=None):
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=36, b=10),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=13, color=TEXT), hovermode="x unified",
        hoverlabel=dict(bgcolor="#1c1c1e", bordercolor="#3a3a3c", font=dict(color=TEXT, family=FONT)),
        yaxis_title=ytitle, xaxis_title=xtitle,
        legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0, font=dict(color=MUTED)))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, color=MUTED, linecolor=GRID)
    fig.update_xaxes(showgrid=False, color=MUTED, linecolor=GRID)
    return lock(fig)


def lock(fig):
    """Display only: no zooming, panning or box selection, legend entries not clickable (hover still works)."""
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    fig.update_layout(dragmode=False, legend_itemclick=False, legend_itemdoubleclick=False)
    return fig


# passed to st.plotly_chart: hide the toolbar, no scroll zoom, no double-click reset
CONFIG = {"displayModeBar": False, "scrollZoom": False, "doubleClick": False, "showTips": False,
          "responsive": True}


def _periods(fig):
    for x0, x1, label, colour in PERIODS:
        fig.add_vrect(x0=x0, x1=x1, fillcolor=colour, line_width=0, layer="below",
                      annotation_text=label, annotation_position="top left",
                      annotation_font=dict(size=11, color=MUTED))


def _glow(x, y, colour_rgb, name=None):
    """Two wide, transparent copies of a line drawn underneath it -> soft neon halo (C7)."""
    return [go.Scatter(x=x, y=y, mode="lines", hoverinfo="skip", showlegend=False,
                       line=dict(color=f"rgba({colour_rgb}, {a})", width=w, shape="spline", smoothing=0.3))
            for w, a in [(16, 0.10), (8, 0.22)]]


def _period_traces(upto, ylo, yhi):
    """Background periods drawn as filled traces (so animation frames can grow them reliably).
    Periods the animation has not reached yet have zero width and no label."""
    out = []
    for x0, x1, label, colour in PERIODS:
        reached = upto >= x0 + 0.5
        xr = min(x1, upto + 0.5) if reached else x0
        out.append(go.Scatter(x=[x0, xr, xr, x0, x0], y=[ylo, ylo, yhi, yhi, ylo], fill="toself",
                              fillcolor=colour if reached else "rgba(0,0,0,0)", mode="lines",
                              line=dict(width=0), hoverinfo="skip", showlegend=False))
    for x0, x1, label, colour in PERIODS:
        reached = upto >= x0 + 0.5
        out.append(go.Scatter(x=[x0 + 0.15], y=[yhi], mode="text", text=[label if reached else ""],
                              textposition="bottom right", textfont=dict(size=11, color=MUTED),
                              hoverinfo="skip", showlegend=False))
    return out + _federal_traces(ylo, yhi, show=upto >= 1918)


def means_chart(gm, label, pp=True, height=470):
    """Average outcome per year: fully tied vs. all other railroads, with a play button that draws
    both lines year by year while the periods appear (C8) and a glow around the tied line (C7)."""
    k = 100 if pp else 1
    unit = "%" if pp else ""
    years = list(gm["year"])
    yt, yo = list(gm["tied"] * k), list(gm["other"] * k)
    lo, hi = min(yt + yo), max(yt + yo)
    pad = (hi - lo) * 0.14
    ylo, yhi = lo - pad, hi + pad * 1.6

    diff = [a - b for a, b in zip(yt, yo)]
    word = "pp" if pp else ""

    def traces(n):
        x, a, b = years[:n], yt[:n], yo[:n]
        gap = [f"{abs(d):.2f} {word} {'above' if d > 0 else 'below'} the others".replace("  ", " ") for d in diff[:n]]
        return _period_traces(years[n - 1], ylo, yhi) + _glow(x, a, "10, 132, 255") + [
            go.Scatter(x=x, y=b, name="Other railroads", mode="lines+markers",
                       line=dict(color=GREY, width=3, shape="spline", smoothing=0.3), marker=dict(size=6),
                       hovertemplate="Other railroads: %{y:.2f}" + unit + "<extra></extra>"),
            go.Scatter(x=x, y=a, name="Tied railroads (≥ 90% via board bankers)", mode="lines+markers",
                       line=dict(color=BLUE, width=4, shape="spline", smoothing=0.3), marker=dict(size=7),
                       customdata=gap,
                       hovertemplate="Tied railroads: %{y:.2f}" + unit + " – %{customdata}<extra></extra>")]

    fig = go.Figure(data=traces(len(years)))
    fig.frames = [go.Frame(data=traces(n), name=str(years[n - 1])) for n in range(1, len(years) + 1)]
    fig.update_layout(
        xaxis=dict(range=[1904.5, 1929.5]), yaxis=dict(range=[ylo, yhi]),
        updatemenus=[dict(
            type="buttons", direction="left", x=1, xanchor="right", y=1.16, yanchor="bottom", showactive=False,
            bgcolor="rgba(255,255,255,0.10)", bordercolor="rgba(255,255,255,0.25)", borderwidth=1,
            font=dict(color=TEXT, size=13), pad=dict(l=10, r=10, t=6, b=6),
            buttons=[dict(label="▶  Play 1905 → 1929", method="animate",
                          args=[None, dict(frame=dict(duration=140, redraw=True), fromcurrent=False,
                                           transition=dict(duration=0), mode="immediate")])])])
    return _base_layout(fig, height, ytitle=label + (" (%)" if pp else ""))


def event_chart(es, label, pp=True, show_ci=True, height=420, pretrend_p=None):
    """Yearly difference between tied and other railroads, relative to 1905 (event study).
    pretrend_p: p-value of the joint test that all gaps before the law are zero (shown as a label)."""
    k = 100 if pp else 1
    unit = " pp" if pp else ""
    fig = go.Figure()
    _periods(fig)
    lo_ = (es["lo"].min() if show_ci else es["phi"].min()) * k
    hi_ = (es["hi"].max() if show_ci else es["phi"].max()) * k
    for t in _federal_traces(lo_ - 0.08 * (hi_ - lo_), hi_ + 0.05 * (hi_ - lo_)):
        fig.add_trace(t)
    if show_ci:
        fig.add_trace(go.Scatter(
            x=list(es["year"]) + list(es["year"])[::-1],
            y=list(es["hi"] * k) + list(es["lo"] * k)[::-1],
            fill="toself", fillcolor=BLUE_BAND, line=dict(width=0), hoverinfo="skip",
            name="95% confidence band"))
    for tr in _glow(es["year"], es["phi"] * k, "10, 132, 255"):
        tr.line.shape = "linear"
        fig.add_trace(tr)
    word = " pp" if pp else ""
    text = []
    for yr, v, lo, hi in zip(es["year"], es["phi"] * k, es["lo"] * k, es["hi"] * k):
        if yr == 1905:
            text.append("Starting point (gap set to 0)")
            continue
        clear = "clearly different from 1905" if (lo > 0 or hi < 0) else "not clearly different from 1905"
        text.append(f"The gap was {abs(v):.2f}{word} {'larger' if v > 0 else 'smaller'} than in 1905"
                    f"<br><span style='color:#a1a1a6'>95% range {lo:.2f} to {hi:.2f} – {clear}</span>")
    fig.add_trace(go.Scatter(x=es["year"], y=es["phi"] * k, mode="lines+markers",
                             line=dict(color=BLUE, width=3.5), marker=dict(size=6), text=text,
                             name="Gap: tied minus other railroads", hovertemplate="%{text}<extra></extra>"))
    fig.add_hline(y=0, line=dict(color="rgba(255,255,255,0.5)", width=1))
    if pretrend_p is not None:
        ok = pretrend_p >= 0.1
        fig.add_annotation(
            x=1909.5, y=0.03, xref="x", yref="paper", showarrow=False, align="center",
            text=(f"<b>Pre-trend test 1906–1913: p = {pretrend_p:.2f}</b><br>"
                  + ("no significant gap before the law ✓" if ok else "gaps before the law – be careful")),
            font=dict(size=12, color="#30d158" if ok else ORANGE),
            bgcolor="rgba(28,28,30,0.85)", bordercolor="rgba(48,209,88,0.5)" if ok else ORANGE,
            borderwidth=1, borderpad=8)
    return _base_layout(fig, height, ytitle="Gap vs. 1905" + (" (pp)" if pp else ""))


def histogram(shares, height=340):
    """Number of railroads by their 1913 share (shares of 0.9 are stored as 0.8999999, hence the tolerance)."""
    s = shares.round(6)
    labels = ["0"] + [f"{a / 10:.1f}–{(a + 1) / 10:.1f}" for a in range(9)] + ["≥ 0.9"]
    counts = [int((s == 0).sum())]
    for a in range(9):
        lo, hi = a / 10, (a + 1) / 10
        upper = (s < hi) if a == 8 else (s <= hi)
        counts.append(int(((s > lo) & upper).sum()))
    counts.append(int((s >= 0.9).sum()))
    colours = [GREY] * (len(labels) - 1) + [BLUE]
    words = (["sold none of their bonds through their board bankers"]
             + [f"sold {a * 10}–{(a + 1) * 10}% of their bonds through their board bankers" for a in range(9)]
             + ["sold at least 90% of their bonds through their board bankers"])
    hover = [f"{c} railroad{'s' if c != 1 else ''} {w}" for c, w in zip(counts, words)]
    fig = go.Figure(go.Bar(x=labels, y=counts, marker=dict(color=colours, cornerradius=6), text=counts,
                           textposition="outside", textfont=dict(color=TEXT),
                           customdata=hover, hovertemplate="%{customdata}<extra></extra>"))
    fig.add_annotation(x="0", y=counts[0], text="no ties", showarrow=False, yshift=40, font=dict(color=MUTED))
    fig.add_annotation(x="≥ 0.9", y=counts[-1], text="fully tied", showarrow=False, yshift=40, font=dict(color=BLUE))
    fig.update_layout(bargap=0.18, hovermode="closest")
    fig.update_yaxes(range=[0, max(counts) * 1.4])
    return _base_layout(fig, height, ytitle="Number of railroads",
                        xtitle="Share of a railroad's debt sold by bankers on its own board (up to 1913)")


def timeline(height=190):
    events = [(1913, "Ties measured", "How much does each railroad<br>rely on its board bankers?"),
              (1914, "Clayton Act passed", "Section 10 targets bankers<br>on railroad boards"),
              (1920, "Government control ends", "Railroads return to<br>private owners after WWI"),
              (1921, "Bankers leave", "Section 10 takes effect")]
    fig = go.Figure()
    fig.add_shape(type="line", x0=1904.5, x1=1929.5, y0=0, y1=0, line=dict(color="#3a3a3c", width=3),
                  layer="below")
    for i, (yr, title, text) in enumerate(events):
        colour = BLUE if yr in (1913, 1921) else ORANGE
        fig.add_trace(go.Scatter(x=[yr], y=[0], mode="markers",
                                 marker=dict(size=16, color=colour, line=dict(color=colour, width=0)),
                                 hoverinfo="skip", showlegend=False))
        up = i % 2 == 0
        fig.add_annotation(x=yr, y=0, text=f"<b>{yr} · {title}</b><br><span style='color:{MUTED}'>{text}</span>",
                           showarrow=True, arrowhead=0, arrowcolor="#48484a", standoff=10,
                           ax=(-70 if yr == 1920 else 70 if yr == 1921 else 0), ay=(-60 if up else 60),
                           font=dict(size=12, color=TEXT, family=FONT), align="center")
    for yr in (1905, 1929):
        fig.add_annotation(x=yr, y=0, text=str(yr), showarrow=False, yshift=-18, font=dict(color=MUTED))
    fig.update_xaxes(visible=False, range=[1904, 1930])
    fig.update_yaxes(visible=False, range=[-1, 1])
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return lock(fig)


def compare_chart(base, mine, pp=True, height=240):
    """Coefficient plot: the paper's specification vs. the reader's specification."""
    k = 100 if pp else 1
    unit = " pp" if pp else ""
    fig = go.Figure()
    for name, r, colour in [("Paper", base, GREY), ("Your choice", mine, ORANGE)]:
        fig.add_trace(go.Scatter(
            x=[r["theta"] * k], y=[name], mode="markers", marker=dict(size=18, color=colour),
            error_x=dict(type="data", symmetric=False, array=[(r["hi"] - r["theta"]) * k],
                         arrayminus=[(r["theta"] - r["lo"]) * k], color=colour, thickness=3, width=8),
            hovertemplate=(f"<b>{name}</b>: effect of {_num(r['theta'] * k, unit)}<br>95% range "
                           f"{_num(r['lo'] * k)} to {_num(r['hi'] * k)} – {_clear(r['p'])}<extra></extra>"),
            showlegend=False))
    fig.add_vline(x=0, line=dict(color="rgba(255,255,255,0.5)", width=1))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_layout(hovermode="closest")
    return _base_layout(fig, height,
                        xtitle="Effect after 1920 with 95% confidence interval" + (" (pp)" if pp else ""))


# --- Our extensions (PS3) ---------------------------------------------------------------
PURPLE = "#bf5af2"


def _ci_bars(fig, labels, rows, colours, k, unit):
    """Horizontal coefficient plot with 95% intervals, one row per label."""
    for lab, r, col in zip(labels, rows, colours):
        fig.add_trace(go.Scatter(
            x=[r["theta"] * k], y=[lab], mode="markers", marker=dict(size=18, color=col),
            error_x=dict(type="data", symmetric=False, array=[(r["hi"] - r["theta"]) * k],
                         arrayminus=[(r["theta"] - r["lo"]) * k], color=col, thickness=3, width=8),
            hovertemplate=(f"<b>{lab}</b>: effect of {_num(r['theta'] * k, unit)}<br>95% range "
                           f"{_num(r['lo'] * k)} to {_num(r['hi'] * k)} – {_clear(r['p'])}<extra></extra>"),
            showlegend=False))
    fig.add_vline(x=0, line=dict(color="rgba(255,255,255,0.5)", width=1))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_layout(hovermode="closest")


def three_groups_chart(groups, counts, y, pp=True, height=280):
    """E6: effect for partially and fully tied railroads (vs. untied), plus the linear prediction."""
    k, unit = (100, " pp") if pp else (1, "")
    d = groups[groups["outcome"] == y].set_index("group")
    fig = go.Figure()
    labels = [f"Partly tied ({counts['partial']})", f"Fully tied ({counts['full']})"]
    _ci_bars(fig, labels, [d.loc["partial"], d.loc["full"]], [ORANGE, BLUE], k, unit)
    pred = counts["k"] * d.loc["full", "theta"] * k
    fig.add_trace(go.Scatter(x=[pred], y=[labels[0]], mode="markers", name="Linear model predicts",
                             marker=dict(symbol="diamond-open", size=16, color=TEXT, line=dict(width=2)),
                             hovertemplate=(f"If the effect grew evenly with the share, partly tied railroads "
                                            f"would show about {_num(pred, unit)}<extra></extra>")))
    _base_layout(fig, height, xtitle="Effect after 1920 vs. untied railroads, 95% CI" + (" (pp)" if pp else ""))
    fig.update_layout(showlegend=True)
    return fig


def no_trend_chart(nt, y, pp=True, height=240):
    """E1: theta1 with and without the differential trend."""
    k, unit = (100, " pp") if pp else (1, "")
    d = nt[nt["outcome"] == y].set_index("spec")
    fig = go.Figure()
    _ci_bars(fig, ["With trend (paper)", "Without trend"],
             [d.loc["With trend (paper)"], d.loc["Without trend"]], [GREY, PURPLE], k, unit)
    return _base_layout(fig, height, xtitle="Effect after 1920 (share 1 vs. 0), 95% CI" + (" (pp)" if pp else ""))


def loo_chart(loo, base_theta, y, pp=True, height=330):
    """E4: the 71 leave-one-out estimates, sorted; blue = significant at 5%."""
    k, unit = (100, " pp") if pp else (1, "")
    d = loo[loo["outcome"] == y].sort_values("theta").reset_index(drop=True)
    sig = d["p"] < 0.05
    fig = go.Figure()
    for mask, name, col in [(sig, "Significant at 5%", BLUE), (~sig, "Not significant at 5%", GREY)]:
        fig.add_trace(go.Scatter(
            x=d.index[mask] + 1, y=d.loc[mask, "theta"] * k, mode="markers", name=name,
            marker=dict(size=9, color=col, line=dict(width=0)),
            customdata=d.loc[mask, ["name", "p"]].values,
            hovertemplate="<b>Without %{customdata[0]}</b><br>effect of %{y:.2f}" + unit + " – " + name.lower()
                          + "<extra></extra>"))
    fig.add_hline(y=base_theta * k, line=dict(color=ORANGE, width=2, dash="dot"),
                  annotation_text="All 71 railroads", annotation_position="top left",
                  annotation_font=dict(color=ORANGE, size=12))
    fig.add_hline(y=0, line=dict(color="rgba(255,255,255,0.4)", width=1))
    fig.update_layout(hovermode="closest")
    fig.update_xaxes(showticklabels=False)
    return _base_layout(fig, height, ytitle="θ1" + (" (pp)" if pp else ""),
                        xtitle="71 regressions, each without one railroad (sorted)")
