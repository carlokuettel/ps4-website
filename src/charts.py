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
    return fig


def _periods(fig):
    for x0, x1, label, colour in PERIODS:
        fig.add_vrect(x0=x0, x1=x1, fillcolor=colour, line_width=0, layer="below",
                      annotation_text=label, annotation_position="top left",
                      annotation_font=dict(size=11, color=MUTED))


def means_chart(gm, label, pp=True, height=440):
    """Average outcome per year: fully tied railroads vs. all other railroads."""
    k = 100 if pp else 1
    unit = "%" if pp else ""
    fig = go.Figure()
    _periods(fig)
    fig.add_trace(go.Scatter(x=gm["year"], y=gm["other"] * k, name="Other railroads",
                             mode="lines+markers", line=dict(color=GREY, width=3, shape="spline", smoothing=0.6),
                             marker=dict(size=6), hovertemplate="%{y:.2f}" + unit))
    fig.add_trace(go.Scatter(x=gm["year"], y=gm["tied"] * k, name="Tied railroads (≥ 90% via board bankers)",
                             mode="lines+markers", line=dict(color=BLUE, width=4, shape="spline", smoothing=0.6),
                             marker=dict(size=7), hovertemplate="%{y:.2f}" + unit))
    return _base_layout(fig, height, ytitle=label + (" (%)" if pp else ""))


def event_chart(es, label, pp=True, show_ci=True, height=420):
    """Yearly difference between tied and other railroads, relative to 1905 (event study)."""
    k = 100 if pp else 1
    unit = " pp" if pp else ""
    fig = go.Figure()
    _periods(fig)
    if show_ci:
        fig.add_trace(go.Scatter(
            x=list(es["year"]) + list(es["year"])[::-1],
            y=list(es["hi"] * k) + list(es["lo"] * k)[::-1],
            fill="toself", fillcolor=BLUE_BAND, line=dict(width=0), hoverinfo="skip",
            name="95% confidence band"))
    fig.add_trace(go.Scatter(x=es["year"], y=es["phi"] * k, mode="lines+markers",
                             line=dict(color=BLUE, width=3.5), marker=dict(size=6),
                             name="Gap: tied minus other railroads", hovertemplate="%{y:.2f}" + unit))
    fig.add_hline(y=0, line=dict(color="rgba(255,255,255,0.5)", width=1))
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
    fig = go.Figure(go.Bar(x=labels, y=counts, marker=dict(color=colours, cornerradius=6), text=counts,
                           textposition="outside", textfont=dict(color=TEXT),
                           hovertemplate="Share %{x}: %{y} railroads<extra></extra>"))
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
    fig.add_shape(type="line", x0=1904.5, x1=1929.5, y0=0, y1=0, line=dict(color="#3a3a3c", width=3))
    for i, (yr, title, text) in enumerate(events):
        colour = BLUE if yr in (1913, 1921) else ORANGE
        fig.add_trace(go.Scatter(x=[yr], y=[0], mode="markers",
                                 marker=dict(size=18, color=colour, line=dict(color="black", width=3)),
                                 hoverinfo="skip", showlegend=False))
        up = i % 2 == 0
        fig.add_annotation(x=yr, y=0, text=f"<b>{yr} · {title}</b><br><span style='color:{MUTED}'>{text}</span>",
                           showarrow=True, arrowhead=0, arrowcolor="#3a3a3c",
                           ax=(-70 if yr == 1920 else 70 if yr == 1921 else 0), ay=(-60 if up else 60),
                           font=dict(size=12, color=TEXT, family=FONT), align="center")
    for yr in (1905, 1929):
        fig.add_annotation(x=yr, y=0, text=str(yr), showarrow=False, yshift=-18, font=dict(color=MUTED))
    fig.update_xaxes(visible=False, range=[1904, 1930])
    fig.update_yaxes(visible=False, range=[-1, 1])
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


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
            hovertemplate=f"{name}: %{{x:.2f}}{unit}<extra></extra>", showlegend=False))
    fig.add_vline(x=0, line=dict(color="rgba(255,255,255,0.5)", width=1))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_layout(hovermode="closest")
    return _base_layout(fig, height,
                        xtitle="Effect after 1920 with 95% confidence interval" + (" (pp)" if pp else ""))
