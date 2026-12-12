"""Plotly charts for the website."""

import plotly.graph_objects as go

BLUE = "#1f4e79"      # tied railroads
LIGHTBLUE = "rgba(31, 78, 121, 0.15)"
GREY = "#9aa5b1"      # other railroads
DARKGREY = "#6b7785"
ORANGE = "#e07b24"    # the reader's choice

PERIODS = [  # background shading: (start, end, label, colour)
    (1904.5, 1913.5, "Before the law", "rgba(154, 165, 177, 0.10)"),
    (1913.5, 1920.5, "Law passed, bankers still on boards", "rgba(224, 123, 36, 0.08)"),
    (1920.5, 1929.5, "Bankers gone", "rgba(31, 78, 121, 0.08)"),
]


def _base_layout(fig, height, ytitle=None, xtitle=None):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="white",
                      paper_bgcolor="white", font=dict(size=13), hovermode="x unified",
                      yaxis_title=ytitle, xaxis_title=xtitle,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_yaxes(gridcolor="#eef1f4", zeroline=False)
    fig.update_xaxes(showgrid=False)
    return fig


def _periods(fig):
    for x0, x1, label, colour in PERIODS:
        fig.add_vrect(x0=x0, x1=x1, fillcolor=colour, line_width=0, layer="below",
                      annotation_text=label, annotation_position="top left",
                      annotation_font=dict(size=11, color=DARKGREY))


def means_chart(gm, label, pp=True, height=430):
    """Average outcome per year: fully tied railroads vs. all other railroads."""
    k = 100 if pp else 1
    unit = "%" if pp else ""
    fig = go.Figure()
    _periods(fig)
    fig.add_trace(go.Scatter(x=gm["year"], y=gm["other"] * k, name="Other railroads",
                             mode="lines+markers", line=dict(color=GREY, width=3), marker=dict(size=6),
                             hovertemplate="%{y:.2f}" + unit))
    fig.add_trace(go.Scatter(x=gm["year"], y=gm["tied"] * k, name="Tied railroads (≥ 90% via board bankers)",
                             mode="lines+markers", line=dict(color=BLUE, width=3.5), marker=dict(size=7),
                             hovertemplate="%{y:.2f}" + unit))
    return _base_layout(fig, height, ytitle=label + (" (%)" if pp else ""))


def event_chart(es, label, pp=True, show_ci=True, height=400):
    """Yearly difference between tied and other railroads, relative to 1905 (event study)."""
    k = 100 if pp else 1
    unit = " pp" if pp else ""
    fig = go.Figure()
    _periods(fig)
    if show_ci:
        fig.add_trace(go.Scatter(
            x=list(es["year"]) + list(es["year"])[::-1],
            y=list(es["hi"] * k) + list(es["lo"] * k)[::-1],
            fill="toself", fillcolor=LIGHTBLUE, line=dict(width=0), hoverinfo="skip",
            name="95% confidence band"))
    fig.add_trace(go.Scatter(x=es["year"], y=es["phi"] * k, mode="lines+markers",
                             line=dict(color=BLUE, width=3), marker=dict(size=6),
                             name="Gap: tied minus other railroads", hovertemplate="%{y:.2f}" + unit))
    fig.add_hline(y=0, line=dict(color="black", width=1))
    return _base_layout(fig, height, ytitle=f"Gap vs. 1905" + (" (pp)" if pp else ""))


def histogram(shares, height=330):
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
    fig = go.Figure(go.Bar(x=labels, y=counts, marker=dict(color=colours), text=counts, textposition="outside",
                           hovertemplate="Share %{x}: %{y} railroads<extra></extra>"))
    fig.add_annotation(x="0", y=counts[0], text="no ties", showarrow=False, yshift=38, font=dict(color=DARKGREY))
    fig.add_annotation(x="≥ 0.9", y=counts[-1], text="fully tied", showarrow=False, yshift=38, font=dict(color=BLUE))
    fig.update_layout(bargap=0.15, hovermode="closest")
    fig.update_yaxes(range=[0, max(counts) * 1.35])
    return _base_layout(fig, height, ytitle="Number of railroads",
                        xtitle="Share of a railroad's debt sold by bankers on its own board (up to 1913)")


def timeline(height=170):
    events = [(1913, "Ties measured", "How much does each railroad<br>rely on its board bankers?"),
              (1914, "Clayton Act passed", "Section 10 targets bankers<br>on railroad boards"),
              (1920, "Government control ends", "Railroads return to<br>private owners after WWI"),
              (1921, "Bankers leave", "Section 10 takes effect")]
    fig = go.Figure()
    fig.add_shape(type="line", x0=1904.5, x1=1929.5, y0=0, y1=0, line=dict(color=GREY, width=3))
    for i, (yr, title, text) in enumerate(events):
        colour = BLUE if yr in (1913, 1921) else ORANGE
        fig.add_trace(go.Scatter(x=[yr], y=[0], mode="markers", marker=dict(size=16, color=colour),
                                 hoverinfo="skip", showlegend=False))
        up = i % 2 == 0
        fig.add_annotation(x=yr, y=0, text=f"<b>{yr} · {title}</b><br>{text}", showarrow=True, arrowhead=0,
                           ax=(-60 if yr == 1920 else 60 if yr == 1921 else 0), ay=(-55 if up else 55),
                           font=dict(size=12), align="center", bgcolor="white")
    for yr in (1905, 1929):
        fig.add_annotation(x=yr, y=0, text=str(yr), showarrow=False, yshift=-16, font=dict(color=DARKGREY))
    fig.update_xaxes(visible=False, range=[1904, 1930])
    fig.update_yaxes(visible=False, range=[-1, 1])
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white")
    return fig


def compare_chart(base, mine, pp=True, height=230):
    """Coefficient plot: the paper's specification vs. the reader's specification."""
    k = 100 if pp else 1
    unit = " pp" if pp else ""
    fig = go.Figure()
    for name, r, colour in [("Paper", base, DARKGREY), ("Your choice", mine, ORANGE)]:
        fig.add_trace(go.Scatter(
            x=[r["theta"] * k], y=[name], mode="markers", marker=dict(size=16, color=colour),
            error_x=dict(type="data", symmetric=False, array=[(r["hi"] - r["theta"]) * k],
                         arrayminus=[(r["theta"] - r["lo"]) * k], color=colour, thickness=3, width=8),
            hovertemplate=f"{name}: %{{x:.2f}}{unit}<extra></extra>", showlegend=False))
    fig.add_vline(x=0, line=dict(color="black", width=1))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(hovermode="closest")
    return _base_layout(fig, height, xtitle="Effect after 1920 with 95% confidence interval" + (" (pp)" if pp else ""))
