"""Interactive website on Frydman & Hilt (2017): Investment banks as corporate monitors.

Run locally:  streamlit run app.py
"""

import base64
from pathlib import Path

import pandas as pd
import streamlit as st

from src.analysis import (OUTCOMES, event_study, ext_leave_one_out, ext_no_trend, ext_three_groups,
                          full_table, group_means, load_data, playground, pretrend_p, railroad_list,
                          railroad_table, treatment_shares)

from src.charts import (CONFIG, compare_chart, event_chart, histogram, loo_chart, means_chart, no_trend_chart,
                        three_groups_chart, timeline)
from src.kpi import kpi_row_html
from src.tables import main_table_html, robustness_table_html

TEAM_NAME = "Group 4 (Carlo Küttel, Naim Hug & Sven Volpez)"
REPO_URL = "https://github.com/carlokuettel/ps4-website"
PAPER_URL = "https://doi.org/10.1257/aer.20150143"
PS3_URL = "https://github.com/carlokuettel/ps3-replication"
GITHUB_ICON = ('<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" '
               'd="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49'
               '-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82'
               '.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15'
               '-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82'
               ' 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48'
               ' 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>')
PAPER_ICON = ('<svg viewBox="0 0 16 16" width="17" height="17" aria-hidden="true"><path fill="currentColor" '
              'd="M3 1.5A1.5 1.5 0 0 1 4.5 0h5.09a1.5 1.5 0 0 1 1.06.44l2.91 2.91A1.5 1.5 0 0 1 14 4.41V14.5'
              'A1.5 1.5 0 0 1 12.5 16h-8A1.5 1.5 0 0 1 3 14.5zm2 6.25c0 .41.34.75.75.75h4.5a.75.75 0 0 0 0-1.5'
              'h-4.5A.75.75 0 0 0 5 7.75m0 3c0 .41.34.75.75.75h4.5a.75.75 0 0 0 0-1.5h-4.5a.75.75 0 0 0-.75.75"/></svg>')


def link_button(url, icon, title, sub, cls=""):
    return (f'<a class="link-btn {cls}" href="{url}" target="_blank" rel="noopener">{icon}'
            f'<span><b>{title}</b><small>{sub}</small></span><i class="arr">↗</i></a>')

st.set_page_config(page_title="Bankers in the Boardroom · Group 4", page_icon="🚂", layout="wide")

# --- styling: dark Apple-keynote look (glass cards, light effects, animations) -> assets/style.css
st.markdown(f"<style>{(Path(__file__).parent / 'assets' / 'style.css').read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True)


# --- data and results (cached, so they are computed only once) -------------------------
@st.cache_data
def get_data():
    return load_data()


@st.cache_data
def get_event_study(y):
    rr, _ = get_data()
    return event_study(rr, y)


@st.cache_data
def get_pretrend(y):
    rr, _ = get_data()
    return pretrend_p(rr, y)


@st.cache_data
def get_means(y):
    rr, _ = get_data()
    return group_means(rr, y)


@st.cache_data
def get_table(sample):
    rr, iu = get_data()
    return full_table(rr if sample == "rr" else iu, sample)


@st.cache_data
def get_extensions():
    rr, _ = get_data()
    groups, counts = ext_three_groups(rr)
    return ext_no_trend(rr), groups, counts


@st.cache_data(show_spinner="Running 284 regressions (71 railroads × 4 outcomes) …")
def get_loo():
    """Leave-one-out estimates. Read from data/leave_one_out.csv (made with `python -m src.analysis`)
    so the page loads fast; re-estimated if the file is missing."""
    path = Path(__file__).parent / "data" / "leave_one_out.csv"
    if path.exists():
        return pd.read_csv(path)
    rr, _ = get_data()
    return ext_leave_one_out(rr)


@st.cache_data
def get_playground(y, measure, cutoff, trend, drop_ids, years):
    rr, _ = get_data()
    return playground(rr, y, measure, cutoff, trend, drop_ids, years)


rr, iu = get_data()
base = {y: get_playground(y, "share", 0.9, True, (), (1905, 1929)) for y in OUTCOMES}


def fmt_effect(theta, pp):
    return f"{theta * 100:+.2f} pp" if pp else f"{theta:+.3f}"


GRADIENTS = {"up": "linear-gradient(90deg, #ff9f0a, #ff375f)",
             "down": "linear-gradient(90deg, #64d2ff, #0a84ff)",
             "purple": "linear-gradient(90deg, #da8fff, #5e5ce6)",
             "neutral": "linear-gradient(90deg, #ffffff, #a1a1a6)"}
HALOS = {"up": "rgba(255, 95, 60, 0.55)", "down": "rgba(10, 132, 255, 0.55)",
         "purple": "rgba(175, 82, 222, 0.55)", "neutral": "rgba(255, 255, 255, 0.25)"}


from src.glossary import term  # noqa: E402  (hover explanations for technical words)


def section(eyebrow, title):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div><div class="section-title">{title}</div>',
                unsafe_allow_html=True)


def takeaway(key, text):
    st.markdown(f'<div class="takeaway"><span class="k">{key}:</span><span>{text}</span></div>',
                unsafe_allow_html=True)


def card(col, title, text, halo="rgba(10,132,255,0.35)", delay=None):
    anim = f' fade-up" style="--halo: {halo}; animation-delay: {delay}s' if delay is not None else f'" style="--halo: {halo}'
    col.markdown(f'<div class="card{anim}"><h4>{title}</h4>{text}</div>', unsafe_allow_html=True)


# =========================================================================================
# Header, key numbers and summary
# =========================================================================================
st.markdown('<div class="progress-bar"></div>', unsafe_allow_html=True)   # reading progress (CSS only)
st.markdown(
    '<div class="eyebrow">Frydman &amp; Hilt (2017) · American Economic Review · Replication</div>'
    '<div class="hero">When bankers left the boardroom, railroads paid more for their debt '
    'and invested less.</div>'
    '<div class="lead">In the 1910s, bankers sat on the boards of the railroads whose bonds they sold. '
    'A 1914 law forced them out. What happened to the railroads that lost them?</div>'
    f'<div class="byline">by {TEAM_NAME}</div>'
    '<div class="link-row">'
    + link_button(PS3_URL, GITHUB_ICON, "Our replication", "GitHub · PS3 code & report", "primary")
    + link_button(REPO_URL, GITHUB_ICON, "Website code", "GitHub · this site")
    + link_button(PAPER_URL, PAPER_ICON, "The paper", "AER 2017 · DOI")
    + '</div>', unsafe_allow_html=True)
st.write("")
st.write("")
st.markdown('<h4 class="fade-up" style="animation-delay:.3s">After 1921, a railroad that had sold all its bonds through its board bankers had …</h4>', unsafe_allow_html=True)
st.iframe(kpi_row_html([
    {"value": round(base["intrate"]["theta"] * 100, 2), "decimals": 1, "prefix": "+", "suffix": " pp",
     "label": "higher interest rate", "sub": "on its debt (average: 4.8%)", "grad": GRADIENTS["up"], "halo": HALOS["up"]},
    {"value": round(base["investment"]["theta"] * 100, 2), "decimals": 1, "prefix": "", "suffix": " pp",
     "label": "lower investment rate", "sub": "per year (average: 3.2%)", "grad": GRADIENTS["down"], "halo": HALOS["down"]},
    {"value": round(base["bvlev"]["theta"] * 100, 2), "decimals": 1, "prefix": "", "suffix": " pp",
     "label": "lower debt ratio", "sub": "debt / assets (average: 35%)", "grad": GRADIENTS["purple"], "halo": HALOS["purple"]},
    {"value": 20, "decimals": 0, "prefix": "", "suffix": " of 71",
     "label": "railroads fully tied", "sub": "≥ 90% of their bonds sold by board bankers", "grad": GRADIENTS["neutral"],
     "halo": HALOS["neutral"]},
]), height="content")
st.caption(f"Compared with a railroad without such ties, holding fixed {term('firm and year differences', 'fe')}, "
           f"firm size and each railroad's own trend. {term('pp', 'pp')} = percentage points.",
           unsafe_allow_html=True)

st.write("")
c1, c2, c3 = st.columns(3)
card(c1, "❓ The question", halo="rgba(100, 210, 255, 0.35)", delay=0.7, text=
     "Did bankers on company boards <b>help</b> firms by watching over managers – or did they "
     f"<b>exploit</b> their position, as critics of the {term('“Money Trust”', 'money_trust')} around J.P. Morgan claimed?")
card(c2, "🔍 The natural experiment", halo="rgba(255, 159, 10, 0.35)", delay=0.8, text=
     f"The 1914 {term('Clayton Act', 'clayton')} forced bankers to choose: sell a railroad's bonds <b>or</b> sit on its "
     "board. From 1921 most left. Railroads that relied on them lost them, the others did not.")
card(c3, "💡 The answer", halo="rgba(191, 90, 242, 0.38)", delay=0.9, text=
     "The affected railroads paid <b>more for debt</b>, <b>invested less</b> and were valued lower. "
     "The bankers were useful monitors. Our checks: the result holds, but comes from the "
     "<b>fully</b> tied railroads.")

# historical photo behind the 1914 / 1921 / After section (Option B). Put the picture at
# assets/train.jpg (public domain, e.g. Library of Congress) and set its source in PHOTO_CREDIT.
PHOTO = Path(__file__).parent / "assets" / "train.jpg"
PHOTO_CREDIT = "Steam train, 1910s. Source: Library of Congress, public domain"   # <- adjust to your picture
if PHOTO.exists():
    _b64 = base64.b64encode(PHOTO.read_bytes()).decode()
    _photo_open = (f'<div class="photo-band" style="--photo: url(data:image/jpeg;base64,{_b64})">'
                   f'<div class="photo-credit">{PHOTO_CREDIT}</div>')
    _photo_close = '</div>'
else:
    _photo_open = _photo_close = ''

st.markdown(
    _photo_open +
    '<div class="chapters">'
    '<div class="chapter"><div class="yr g1">1914</div><div class="ch-t">The law.</div>'
    '<div class="ch-s">Bankers must choose: sell a railroad\'s bonds or sit on its board.</div></div>'
    '<div class="chapter"><div class="yr g2">1921</div><div class="ch-t">The bankers leave.</div>'
    '<div class="ch-s">The rule takes effect. Most bankers give up their board seats.</div></div>'
    '<div class="chapter"><div class="yr g3">After</div><div class="ch-t">The railroads pay.</div>'
    '<div class="ch-s">Dearer debt, less investment, lower value – for those that lost their bankers.</div></div>'
    '</div>' + _photo_close, unsafe_allow_html=True)

# tabs: the selected tab is kept in the address bar (?tab=…), so a link can open a specific tab
tab1, tab2, tab_ext, tab3, tab4, tab5 = st.tabs(
    ["📈 Results", "🔍 How we know", "🧩 Our extensions", "🧪 Test it yourself", "⚠️ Caveats", "🎓 Quiz"],
    key="tab", bind="query-params")

# =========================================================================================
# Tab 1: Results
# =========================================================================================
HISTORY_NOTE = ("Hatched: during World War I the federal government ran the railroads (January 1918 to "
                "March 1920). The authors show in their online appendix that this does not explain their results.")

TAKEAWAYS = {
    "intrate": "Tied railroads borrowed more cheaply – after the bankers left, the advantage disappeared",
    "investment": "Investment jumps from year to year – the regression shows tied railroads fell behind after 1921",
    "bvlev": "Tied railroads carried more debt – after 1921 the gap narrowed",
    "q": "Investors valued both groups alike in the early 1920s – then tied railroads fell behind",
}

with tab1:
    ctl1, ctl2 = st.columns([3, 2])
    y_sel = ctl1.radio("Outcome", list(OUTCOMES), horizontal=True,
                       format_func=lambda k: OUTCOMES[k]["short"], key="outcome", bind="query-params")
    view = ctl2.radio("View", ["Averages", "Gap (regression)"], horizontal=True, key="view", bind="query-params",
                      help="Averages: raw yearly means of both groups. Gap: yearly difference between the "
                           "groups relative to 1905, after removing firm and year differences.")
    section("Results", TAKEAWAYS[y_sel])
    if view == "Averages":
        st.plotly_chart(means_chart(get_means(y_sel), OUTCOMES[y_sel]["label"], pp=OUTCOMES[y_sel]["pp"]),
                        width="stretch", config=CONFIG)
        st.caption("Blue: the 20 railroads that sold at least 90% of their bonds through bankers on their "
                   "board in 1913. Grey: all other railroads. Raw yearly averages. " + HISTORY_NOTE
                   + (" The jump in 1917 shows up in both groups, so it does not drive the comparison; "
                      "the paper does not discuss it." if y_sel == "intrate" else ""))
    else:
        show_ci = st.toggle("Show uncertainty (95% confidence band)", value=True)
        st.plotly_chart(event_chart(get_event_study(y_sel), OUTCOMES[y_sel]["short"],
                                    pp=OUTCOMES[y_sel]["pp"], show_ci=show_ci,
                                    pretrend_p=get_pretrend(y_sel)), width="stretch", config=CONFIG)
        st.caption("Each point: how much larger the gap between tied and other railroads was than in 1905, "
                   "holding fixed firm and year differences and firm size. If the band includes zero, the "
                   "gap in that single year is not statistically clear – with only ~70 railroads, single "
                   "years are noisy. **Pre-trend test:** a joint F-test that all gaps from 1906 to 1913 are zero. "
                   "A large p-value means no sign that the groups were already drifting apart before the law – "
                   "this supports (but cannot prove) parallel trends. " + HISTORY_NOTE)

    st.write("")
    with st.expander("📊 The regression table – one number for the whole period after 1920", expanded=True):
        sample = st.segmented_control(
            "Sample", ["rr", "iu"], default="rr", key="sample", bind="query-params",
            format_func=lambda s: "🚂 Railroads (affected by the law)" if s == "rr"
            else "🏭 Industrials & utilities (not affected)")
        sample = sample or "rr"   # clicking the selected pill again would deselect it
        if sample == "rr":
            takeaway("In short", "all four effects are significant and point the same way – losing the board "
                                 "bankers made borrowing dearer, investment lower and the railroads less valuable.")
            st.markdown("Railroads are compared by their **share of debt sold by board bankers in 1913** (0 to 1).")
        else:
            takeaway("In short", "none of the four effects is significant – the result is not a general change "
                                 "in banking after 1920.")
            st.markdown("**Falsification test.** Industrials and utilities were not covered by the law. If a general "
                        "change in banking drove the result, they would show an effect too.")
        st.markdown(main_table_html(get_table(sample), sample, highlight=y_sel), unsafe_allow_html=True)
        st.caption("Replicates Table 4 of Frydman & Hilt (2017). The column of the outcome selected above is marked.")

# =========================================================================================
# Tab 2: Research design
# =========================================================================================
with tab2:
    section("Research design", "The timing makes it a natural experiment")
    st.plotly_chart(timeline(), width="stretch", config=CONFIG)

    left, right = st.columns([3, 2], gap="large")
    with left:
        section("The treatment", "Most railroads relied on their board bankers fully – or not at all")
        st.plotly_chart(histogram(treatment_shares(rr)), width="stretch", config=CONFIG)
    with right:
        st.write("")
        card(st, "The comparison",
             "Railroads with a high share lost an important banker in 1921, railroads with a share of zero "
             "lost nothing. Comparing how the two groups changed after 1921 is a "
             "<b>difference-in-differences</b> design.")
        st.write("")
        card(st, "Why measure in 1913?",
             "Once the law was known, railroads could adjust their ties. The 1913 share was fixed before "
             "anyone knew about the law.")
        st.write("")
        card(st, "What this means",
             "The result is essentially a comparison of about <b>20 fully tied railroads</b> with the rest – "
             "only 20 railroads lie in between.")

    st.write("")
    section("Explore the data", "All 71 railroads – sort, filter, search")
    st.markdown("Click a column header to sort. The last column shows our leave-one-out check: the effect "
                "if this railroad is dropped from the sample. The closer to the paper's value, the less the "
                "result depends on it.")
    f1, f2, f3 = st.columns([2, 2, 2])
    groups_sel = f1.multiselect("Group", ["Fully tied", "Partly tied", "Not tied"],
                                default=["Fully tied", "Partly tied", "Not tied"], key="rt_groups")
    y_rt = f2.selectbox("Outcome for the last column", list(OUTCOMES), index=1, key="rt_outcome",
                        format_func=lambda k: OUTCOMES[k]["short"])
    query = f3.text_input("Search a railroad", placeholder="e.g. Pennsylvania", key="rt_search")
    rt = railroad_table(rr, get_loo())
    rt = rt[rt["group"].isin(groups_sel)]
    if query:
        rt = rt[rt["name"].str.contains(query, case=False, na=False)]
    k_rt = 100 if OUTCOMES[y_rt]["pp"] else 1
    show = pd.DataFrame({
        "Railroad": rt["name"], "Group": rt["group"], "Share 1913": rt["share"],
        "Total assets 1913 ($ m)": rt["assets13"] / 1e6,
        "Effect without it": rt[f"loo_{y_rt}"] * k_rt})
    unit_rt = " pp" if OUTCOMES[y_rt]["pp"] else ""
    st.dataframe(
        show, hide_index=True, width="stretch", height=380,
        column_config={
            "Share 1913": st.column_config.ProgressColumn(
                "Share 1913", help="Share of debt up to 1913 sold by bankers on the board", min_value=0,
                max_value=1, format="%.2f"),
            "Total assets 1913 ($ m)": st.column_config.NumberColumn(format="%.1f"),
            "Effect without it": st.column_config.NumberColumn(
                f"θ1 without it ({OUTCOMES[y_rt]['short']}{unit_rt})",
                help=f"Paper (all railroads): {base[y_rt]['theta'] * k_rt:.2f}{unit_rt}", format="%.2f")})
    st.caption(f"{len(show)} of 71 railroads shown. Paper's estimate with all railroads: "
               f"{base[y_rt]['theta'] * k_rt:+.2f}{unit_rt}.")

    with st.expander("🧮 The regression behind the numbers"):
        st.latex(r"y_{it} = \alpha_i + \gamma_t + \theta_1\,(\text{share}_i \times \text{after 1920}_t) "
                 r"+ \theta_2\,(\text{share}_i \times \text{trend}_t) + \beta' X_{it} + \varepsilon_{it}")
        st.markdown(
            "- $\\alpha_i$ (**firm fixed effects**): everything about a railroad that does not change over "
            "time, e.g. that tied railroads were bigger.\n"
            "- $\\gamma_t$ (**year fixed effects**): shocks that hit all railroads in the same year.\n"
            "- $\\theta_1$: the **effect of losing the board bankers** – the change after 1920 for a share of 1 vs. 0.\n"
            "- $\\theta_2$: lets tied railroads follow their **own linear trend**, so $\\theta_1$ measures a break from it.\n"
            "- $X_{it}$: firm size and one control per outcome. Standard errors are clustered by railroad.\n\n"
            "**Key assumption (parallel trends):** without the law, tied and other railroads would have kept "
            "moving in parallel, apart from the trend.")

# =========================================================================================
# Tab: our extensions from the replication (PS3: E6, E1, E4)
# =========================================================================================
EXT_TEXT = {
    "groups": ("Is it a smooth effect – or just the fully tied railroads?",
               "The paper assumes the effect grows **linearly** with the share. But almost all railroads have a share "
               "of 0 or of at least 0.9. We replace the share with two groups and compare each with the 31 untied "
               "railroads. If the effect were linear, the partly tied railroads (average share 0.46) should show about "
               "half of the full effect – the ◇ marks that prediction."),
    "trend": ("How much does the result depend on the trend term?",
              "The paper lets tied railroads follow their **own linear trend** (θ2). We drop it and run a simple "
              "before–after comparison."),
    "loo": ("Do a few railroads drive the result?",
            "Only about 20 railroads carry the result. We re-estimate the regression **71 times**, each time "
            "without one railroad. If one railroad mattered a lot, its dot would stand out."),
}

with tab_ext:
    section("Our extensions", "Three checks the authors did not run")
    st.markdown("From our replication. Pick a check and an outcome – the charts and the takeaway update.")
    c1, c2 = st.columns([3, 2])
    ext = c1.segmented_control("Check", list(EXT_TEXT), default="groups", key="check", bind="query-params",
                               format_func=lambda e: {"groups": "E6 · Three groups", "trend": "E1 · Without trend",
                                                      "loo": "E4 · Leave one out"}[e]) or "groups"
    y_ext = c2.radio("Outcome", list(OUTCOMES), index=1, horizontal=True, key="ext_outcome",
                     format_func=lambda k: OUTCOMES[k]["short"])
    pp_e = OUTCOMES[y_ext]["pp"]
    nt, groups, counts = get_extensions()
    title, text = EXT_TEXT[ext]

    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown(f"#### {title}")
        st.markdown(text)
        if ext == "groups":
            st.plotly_chart(three_groups_chart(groups, counts, y_ext, pp=pp_e), width="stretch",
                            config=CONFIG)
        elif ext == "trend":
            st.plotly_chart(no_trend_chart(nt, y_ext, pp=pp_e), width="stretch", config=CONFIG)
        else:
            loo = get_loo()
            st.plotly_chart(loo_chart(loo, base[y_ext]["theta"], y_ext, pp=pp_e), width="stretch",
                            config=CONFIG)
            st.caption("Hover over a dot to see which railroad was left out.")

    with right:
        st.write("")
        if ext == "groups":
            d = groups[groups["outcome"] == y_ext].set_index("group")
            st.metric("Fully tied", fmt_effect(d.loc["full", "theta"], pp_e), help=f"p = {d.loc['full', 'p']:.3f}")
            st.metric("Partly tied", fmt_effect(d.loc["partial", "theta"], pp_e), help=f"p = {d.loc['partial', 'p']:.3f}")
            card(st, "Takeaway", halo="rgba(10,132,255,0.4)", text=
                 "The effects sit in the <b>fully tied</b> group. For partly tied railroads they are smaller and "
                 "mostly not significant – for investment there is no effect at all. The linearity test "
                 f"(p = {d['p_linear'].iloc[0]:.2f}) does not reject, but with ~20 railroads per group it has little power.")
        elif ext == "trend":
            d = nt[nt["outcome"] == y_ext].set_index("spec")
            st.metric("With trend (paper)", fmt_effect(d.loc["With trend (paper)", "theta"], pp_e),
                      help=f"p = {d.loc['With trend (paper)', 'p']:.3f}")
            st.metric("Without trend", fmt_effect(d.loc["Without trend", "theta"], pp_e),
                      help=f"p = {d.loc['Without trend', 'p']:.3f}")
            card(st, "Takeaway", halo="rgba(191,90,242,0.4)", text=
                 "Without the trend, the effect on <b>Tobin's q disappears</b>. Investment and leverage get smaller "
                 "and are only significant at 10%. The <b>interest rate</b> stays strongly significant – the most "
                 "robust result.")
        else:
            d = loo[loo["outcome"] == y_ext]
            st.metric("Range of the 71 estimates",
                      f"{fmt_effect(d['theta'].min(), pp_e)} to {fmt_effect(d['theta'].max(), pp_e)}")
            st.metric("Significant at 5%", f"{(d['p'] < 0.05).mean():.0%}")
            card(st, "Takeaway", halo="rgba(255,159,10,0.4)", text=
                 "The estimates stay in a <b>narrow range and never change sign</b>, and all are significant at "
                 "10%. No single railroad drives the result. At 5%, some estimates for q and the interest rate "
                 "lose significance – these two results are the less precise ones.")

    st.write("")
    with st.expander("📋 All checks in one table (Table 3 of our report)", expanded=True):
        takeaway("In short", "the effect comes from the fully tied railroads, no single railroad drives it, the "
                             "interest rate is the most robust result and the effect on q depends on the trend.")
        st.markdown(robustness_table_html(nt, groups, get_loo()), unsafe_allow_html=True)

# =========================================================================================
# Tab 3: Robustness playground
# =========================================================================================
with tab3:
    section("Robustness", "Change the authors' choices. Does the effect survive?")
    st.markdown("Grey is the paper's specification, **orange is yours**. Every change re-runs the regression.")

    rl = railroad_list(rr)
    largest5 = rl.nlargest(5, "assets13")["RRid"].tolist()

    ctrl, res = st.columns([2, 3], gap="large")
    # the paper's choices; the reset button puts every control back to these (the outcome stays)
    PAPER_SPEC = {"pg_measure": "share", "pg_cutoff": 0.90, "pg_trend": True, "pg_drop_big": False,
                  "pg_drop_named": [], "pg_years": (1905, 1929)}
    for k, v in PAPER_SPEC.items():
        st.session_state.setdefault(k, v)

    def reset_playground():
        for k, v in PAPER_SPEC.items():
            st.session_state[k] = v

    with ctrl:
        with st.container(border=True):
            y_pg = st.radio("Outcome", list(OUTCOMES), horizontal=True,
                            format_func=lambda k: OUTCOMES[k]["short"], key="pg_outcome")
            measure = st.radio("How to measure ties to bankers", ["share", "binary"], horizontal=True, key="pg_measure",
                               format_func=lambda m: "Share 0–1 (paper)" if m == "share" else "Tied: yes / no")
            cutoff = st.slider("Tied if share is at least …", 0.10, 1.00, step=0.05, key="pg_cutoff",
                               disabled=(measure == "share"),
                               help="Only used for 'Tied: yes / no'. The paper's 'high' group uses 0.9.")
            trend = st.toggle("Allow tied railroads their own trend (θ2)", key="pg_trend",
                              help="The paper includes it. Switch it off for a simple before–after comparison.")
            drop_big = st.checkbox("Drop the 5 largest railroads", key="pg_drop_big")
            drop_named = st.multiselect("Drop specific railroads", rl["RRid"].tolist(), key="pg_drop_named",
                                        format_func=lambda i: rl.set_index("RRid").loc[i, "name"])
            years = st.slider("Years in the sample", 1905, 1929, key="pg_years")
            is_paper = all(st.session_state[k] == v for k, v in PAPER_SPEC.items())
            st.button("↺  Back to the paper's specification", on_click=reset_playground, width="stretch",
                      disabled=is_paper, help="Undo all changes (the outcome stays).")

    drop_ids = tuple(sorted(set(drop_named) | (set(largest5) if drop_big else set())))
    pp = OUTCOMES[y_pg]["pp"]

    with res:
        if years[0] > 1913 or years[1] < 1922:
            st.warning("Keep at least some years before 1914 and after 1921, otherwise there is nothing to compare.")
        else:
            b = base[y_pg]
            mine = get_playground(y_pg, measure, cutoff, trend, drop_ids, years)
            m1, m2, m3 = st.columns(3)
            m1.metric("Paper", fmt_effect(b["theta"], pp))
            m2.metric("Your choice", fmt_effect(mine["theta"], pp),
                      delta=fmt_effect(mine["theta"] - b["theta"], pp), delta_color="off")
            verdict = "✅ Yes" if mine["p"] < 0.05 else ("〰️ Weakly" if mine["p"] < 0.1 else "❌ No")
            m3.metric("Statistically clear?", verdict, help=f"p-value: {mine['p']:.3f}")
            st.plotly_chart(compare_chart(b, mine, pp=pp), width="stretch", config=CONFIG)
            if measure == "binary":
                st.caption(f"Tied group: {mine['n_treated']} of {mine['n_firms']} railroads · "
                           f"{mine['n']:,} observations. Effect = tied vs. not tied.")
            else:
                st.caption(f"{mine['n_firms']} railroads · {mine['n']:,} observations. Effect = share 1 vs. share 0.")

        with st.container(border=True):
            st.markdown("**💡 Things to try**")
            st.markdown(
                "- **Tobin's q, switch off the trend:** the effect on firm value disappears – it depends on the trend.\n"
                "- **Interest rate, switch off the trend:** this result stays – the most robust one.\n"
                "- **Investment, 'Tied: yes / no', cut-off 0.3:** partly tied railroads now count as tied, and the "
                "effect shrinks – it comes from the fully tied railroads.\n"
                "- **Drop the 5 largest railroads:** the estimates hardly change – no few giants drive the result.")

# =========================================================================================
# Tab 4: Caveats
# =========================================================================================
with tab4:
    section("Caveats", "Something else happened in 1920 – and it may have hit the tied railroads harder")
    left, right = st.columns([2, 3], gap="large")
    with left:
        st.graphviz_chart("""
            digraph {
                bgcolor="transparent"; rankdir=TB; nodesep=0.4;
                node [shape=box, style="rounded,filled", fillcolor="#1c1c1e", color="#48484a",
                      fontcolor="#f5f5f7", fontname="Helvetica"];
                edge [color="#8e8e93", fontcolor="#a1a1a6", fontname="Helvetica"];
                size [label="Large and\\nhighly indebted"];
                ties [label="Tied to board\\nbankers in 1913"];
                law [label="Bankers leave\\n(1921)", fillcolor="#0a3d73", color="#0a84ff"];
                shock [label="End of government\\ncontrol (1920)", fillcolor="#4d3000", color="#ff9f0a"];
                out [label="Interest rate,\\ninvestment, value", fillcolor="#0a3d73", color="#0a84ff"];
                size -> ties [label=" more likely"];
                ties -> law -> out;
                size -> shock [style=dashed, color="#ff9f0a", label=" hit harder?"];
                shock -> out [color="#ff9f0a"];
            }
        """)
    with right:
        card(st, "The problem",
             "In 1920 the railroads returned from government control after World War I, and a new railroad "
             "law was passed. Tied railroads were <b>larger and more indebted</b>. If these events hit large, "
             "indebted railroads harder, we would see the same pattern after 1920 – even without the bankers "
             "leaving (<b>omitted variable bias</b>).")
        st.write("")
        card(st, "Why the checks don't fix it",
             "Firm fixed effects only remove differences that stay constant; year fixed effects only remove "
             "shocks that hit all railroads equally. The industrials don't help either – the 1920 events "
             "concerned only railroads.")
        st.write("")
        card(st, "🧪 Our ideal experiment",
             "Use bankers who leave a board at a random time, e.g. because they die suddenly. Deaths happen in "
             "different years for different railroads, so they cannot coincide with 1920. One concern: the bank "
             "might simply send another partner.")

# =========================================================================================
# Tab 5: Quiz and exam questions
# =========================================================================================
MC = [
    {"q": "θ1 for the investment rate is −0.022. What does this mean?",
     "options": ["After 1920, all railroads invested 2.2 percentage points less.",
                 "After 1920, a fully tied railroad invested 2.2 percentage points less than an untied one, "
                 "relative to its trend.",
                 "Tied railroads always invested 2.2% less than untied railroads.",
                 "Investment of tied railroads fell by 2.2% of its previous level."],
     "answer": 1,
     "why": "θ1 compares a railroad with share 1 to one with share 0, after 1920 vs. before, holding fixed "
            "firm and year differences and the trend. Common changes for all railroads are absorbed by the "
            "year fixed effects, and the effect is in percentage points, not percent."},
    {"q": "Why do the authors measure the ties to bankers in 1913 and not in 1920?",
     "options": ["Data for 1920 is not available.",
                 "In 1913 the law was not yet known, so railroads could not adjust their ties in anticipation.",
                 "1913 was the last year before World War I, so the data is more reliable.",
                 "Using an earlier year gives more observations."],
     "answer": 1,
     "why": "After 1914, railroads knew the rule was coming and could change their ties on purpose. A share "
            "measured before the law cannot be influenced by it."},
    {"q": "Which of these problems can firm fixed effects NOT solve?",
     "options": ["Tied railroads are larger than other railroads in every year.",
                 "Some railroads have a better management in all years.",
                 "A shock in 1920 that hits large railroads harder than small ones.",
                 "Railroads in some regions always pay higher interest rates."],
     "answer": 2,
     "why": "Firm fixed effects remove everything that is constant over time for a railroad. A shock that "
            "appears in 1920 and differs between railroads changes over time – it stays in the error term "
            "and can bias θ1."},
]

with tab5:
    section("Quiz", "Quick check: three multiple-choice questions")
    for i, item in enumerate(MC):
        with st.container(border=True):
            choice = st.radio(f"**{i + 1}. {item['q']}**", range(len(item["options"])), index=None,
                              format_func=lambda j, it=item: it["options"][j], key=f"mc{i}")
            if choice is not None:
                if choice == item["answer"]:
                    st.success(f"Correct! {item['why']}")
                else:
                    st.error(f"Not quite. {item['why']}")

    st.write("")
    section("Exam practice", "Exam-style questions – from easy to hard")
    st.caption("Try to answer first, then open the solution.")

    st.markdown(
        "**Question 1 (interpretation).** The regression table shows θ1 = −0.022 (standard error 0.008) for "
        "the investment rate of railroads. Interpret this coefficient. Is it statistically significant? How "
        "large is the effect for a railroad with the average share of 0.41?")
    with st.expander("Show solution"):
        st.markdown(
            "Holding fixed firm and year fixed effects, firm size and the railroad's own trend, a railroad whose "
            "debt up to 1913 was **fully** sold by its board bankers had an investment rate **2.2 percentage "
            "points lower** after 1920 than a railroad without such ties. t ≈ −0.022 / 0.008 ≈ −2.8, so it is "
            "significant at the 1% level. At the average share: 0.41 × (−2.2) ≈ **−0.9 percentage points**, "
            "about 28% of the average investment rate in 1920 (3.2%) – economically large.")

    st.markdown(
        "**Question 2 (research design).** Why do the authors include firm fixed effects? What is the key "
        "assumption that allows a causal interpretation of θ1, and how does the gap chart in the Results tab "
        "help to assess it?")
    with st.expander("Show solution"):
        st.markdown(
            "Tied railroads differ from the others in ways that do not change over time (they are larger). Firm "
            "fixed effects remove all such constant differences, so θ1 only uses changes **within** each railroad "
            "over time. The key assumption is **parallel trends**: without the law, the gap between tied and "
            "other railroads would have stayed the same (or followed its linear trend). We cannot observe this "
            "after 1920, but we can check the years **before** the law: the yearly gaps before 1914 are close to "
            "zero, and a joint F-test does not reject that they are all zero. This supports – but cannot prove – "
            "the assumption.")

    st.markdown(
        "**Question 3 (critique).** A friend says: *“The industrials and utilities show no effect, so the "
        "railroad result must be caused by the Clayton Act.”* Do you agree? Name one variable that could bias "
        "θ1, state the direction of the bias for investment, and suggest a better research design.")
    with st.expander("Show solution"):
        st.markdown(
            "Not fully. The falsification test rules out a **general** change in banking, but not shocks that only "
            "hit **railroads**. Example: the end of government control in 1920. Tied railroads were larger and "
            "more indebted (positive correlation with the treatment). If the end of control **lowered** investment "
            "more for large, indebted railroads (negative effect on the outcome), the omitted variable bias is "
            "**negative**: θ1 is too negative, i.e. the effect is overstated. A better design uses banker "
            "departures at random times, such as sudden deaths of banker-directors, in a difference-in-differences "
            "with different treatment years (or the death as an instrument for having a banker on the board). Its "
            "weak point is relevance: the bank might send another partner.")

st.divider()
st.caption(
    f"Built by {TEAM_NAME} for the course Empirical Methods (University of Zurich, HS 2026). "
    f"Paper: Frydman, C. & Hilt, E. (2017), [Investment Banks as Corporate Monitors in the Early "
    f"Twentieth Century United States]({PAPER_URL}), *American Economic Review* 107(7). "
    f"Data from the authors' replication package (openICPSR 113038). Code: [website]({REPO_URL}) · [replication]({PS3_URL}).")
