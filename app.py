"""Interactive website on Frydman & Hilt (2017): Investment banks as corporate monitors.

Run locally:  streamlit run app.py
"""

import streamlit as st

from src.analysis import (OUTCOMES, event_study, group_means, load_data, main_table, playground,
                          railroad_list, treatment_shares)
from src.charts import compare_chart, event_chart, histogram, means_chart, timeline

TEAM_NAME = "Team [name]"  # placeholder – replace with your team name
REPO_URL = "https://github.com/[your-account]/[website-repo]"  # placeholder – replace with the repo link
PAPER_URL = "https://doi.org/10.1257/aer.20150143"

st.set_page_config(page_title="Bankers in the boardroom", page_icon="🚂", layout="wide")

# --- styling (dark, Apple-keynote look: glass cards, large type, bright accents) ------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea, select {
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter",
                 "Helvetica Neue", sans-serif !important;
    -webkit-font-smoothing: antialiased;
}
/* background: black with soft colour glows behind the glass */
.stApp {
    background:
        radial-gradient(900px 600px at 12% -5%, rgba(10, 132, 255, 0.28), transparent 60%),
        radial-gradient(800px 500px at 92% 8%, rgba(191, 90, 242, 0.22), transparent 60%),
        radial-gradient(900px 700px at 50% 110%, rgba(255, 159, 10, 0.12), transparent 60%),
        #000000;
    background-attachment: fixed;
}
header[data-testid="stHeader"] {background: transparent;}
[data-testid="stToolbar"], footer {display: none;}
.block-container {padding-top: 3.5rem; max-width: 1180px;}

/* typography */
.eyebrow {font-size: 0.95rem; font-weight: 600; letter-spacing: 0.02em; text-transform: none;
          background: linear-gradient(90deg, #0a84ff, #bf5af2); -webkit-background-clip: text;
          background-clip: text; color: transparent; margin-bottom: 0.3rem;}
.hero {font-size: clamp(2.4rem, 5.2vw, 4.2rem); font-weight: 700; line-height: 1.05;
       letter-spacing: -0.035em; margin: 0 0 1rem 0;
       background: linear-gradient(180deg, #ffffff 30%, #a1a1a6 100%); -webkit-background-clip: text;
       background-clip: text; color: transparent;}
.lead {font-size: 1.3rem; line-height: 1.5; color: #a1a1a6; max-width: 820px; font-weight: 400;}
.byline {font-size: 0.9rem; color: #6e6e73; margin-top: 0.6rem;}
.section-title {font-size: clamp(1.6rem, 3vw, 2.3rem); font-weight: 700; letter-spacing: -0.025em;
                line-height: 1.15; color: #f5f5f7; margin: 0.2rem 0 0.8rem 0;}
h1, h2, h3, h4 {color: #f5f5f7 !important; letter-spacing: -0.02em;}
p, li {color: #d2d2d7;}
.stCaption, [data-testid="stCaptionContainer"] {color: #86868b !important;}

/* liquid-glass cards */
.glass, .kpi, .card {
    background: linear-gradient(135deg, rgba(255,255,255,0.10), rgba(255,255,255,0.03));
    backdrop-filter: blur(24px) saturate(180%); -webkit-backdrop-filter: blur(24px) saturate(180%);
    border: 1px solid rgba(255,255,255,0.14);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.18), 0 10px 40px rgba(0,0,0,0.45);
    border-radius: 24px;
}
.kpi {padding: 1.3rem 1.4rem; min-height: 150px;}
.kpi .value {font-size: 2.8rem; font-weight: 700; letter-spacing: -0.03em; line-height: 1;
             background: var(--grad); -webkit-background-clip: text; background-clip: text; color: transparent;}
.kpi .label {font-size: 1.02rem; font-weight: 600; color: #f5f5f7; margin-top: 0.55rem;}
.kpi .sub {font-size: 0.85rem; color: #86868b; margin-top: 0.2rem;}
.card {padding: 1.3rem 1.4rem;}
[data-testid="stHorizontalBlock"] .card {min-height: 190px;}
.card h4 {margin: 0 0 0.5rem 0; font-size: 1.1rem; font-weight: 600; color: #f5f5f7 !important;}
.card, .card p {color: #c7c7cc; font-size: 0.98rem; line-height: 1.55;}
.card b {color: #f5f5f7;}

/* Streamlit containers, expanders, alerts in glass */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) ,
div[data-testid="stExpander"] details {
    background: linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.02));
    backdrop-filter: blur(20px) saturate(160%); -webkit-backdrop-filter: blur(20px) saturate(160%);
    border: 1px solid rgba(255,255,255,0.12) !important; border-radius: 20px !important;
}
div[data-testid="stExpander"] summary {font-weight: 600;}
[data-testid="stMetric"] {background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.10);
                          border-radius: 18px; padding: 0.8rem 1rem;}
[data-testid="stMetricValue"] {font-weight: 700; letter-spacing: -0.02em; font-size: 1.7rem !important;}
[data-testid="stMetricValue"] > div {overflow: visible !important; text-overflow: clip !important;}

/* tabs as a glass segmented control (works for old and new Streamlit tab markup) */
.stTabs [role="tablist"] {gap: 0.3rem; padding: 0.35rem; border-radius: 999px; width: fit-content;
    max-width: 100%; background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.12);
    backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); flex-wrap: wrap; border-bottom: none;}
.stTabs [role="tab"] {border-radius: 999px; padding: 0.5rem 1.15rem !important; height: auto;
    background: transparent; border: none !important; margin: 0 !important;}
.stTabs [role="tab"] p {font-size: 1rem !important; font-weight: 500; color: #a1a1a6; margin: 0;}
.stTabs [role="tab"][aria-selected="true"] {background: #f5f5f7 !important;}
.stTabs [role="tab"][aria-selected="true"] p {color: #000 !important; font-weight: 600;}
.stTabs [role="tab"]:hover p {color: #f5f5f7;}
.stTabs [role="tab"][aria-selected="true"]:hover p {color: #000 !important;}
.stTabs .react-aria-SelectionIndicator, .stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {display: none !important;}
.stTabs [role="tabpanel"] {padding-top: 1.6rem;}

/* buttons, radios, sliders */
.stRadio [role="radiogroup"] label p {color: #d2d2d7;}
hr {border-color: rgba(255,255,255,0.1) !important;}
a {color: #2997ff !important;}
</style>
""", unsafe_allow_html=True)


# --- data and results (cached, so they are computed only once) -------------------------
@st.cache_data
def get_data():
    return load_data()


@st.cache_data
def get_event_study(y):
    rr, _ = get_data()
    return event_study(rr, y)


@st.cache_data
def get_means(y):
    rr, _ = get_data()
    return group_means(rr, y)


@st.cache_data
def get_table():
    rr, iu = get_data()
    return main_table(rr, iu)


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


def kpi(col, value, label, sub, kind="neutral"):
    col.markdown(f'<div class="kpi" style="--grad: {GRADIENTS[kind]}"><div class="value">{value}</div>'
                 f'<div class="label">{label}</div><div class="sub">{sub}</div></div>',
                 unsafe_allow_html=True)


def section(eyebrow, title):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div><div class="section-title">{title}</div>',
                unsafe_allow_html=True)


def card(col, title, text):
    col.markdown(f'<div class="card"><h4>{title}</h4>{text}</div>', unsafe_allow_html=True)


# =========================================================================================
# Header, key numbers and summary
# =========================================================================================
st.markdown(
    '<div class="eyebrow">Frydman &amp; Hilt (2017) · American Economic Review · Replication</div>'
    '<div class="hero">When bankers left the boardroom, railroads paid more for their debt '
    'and invested less.</div>'
    '<div class="lead">In the 1910s, bankers sat on the boards of the railroads whose bonds they sold. '
    'A 1914 law forced them out. What happened to the railroads that lost them?</div>'
    f'<div class="byline">by {TEAM_NAME}</div>', unsafe_allow_html=True)
st.write("")
st.write("")
st.markdown("#### After 1921, a railroad that had sold all its bonds through its board bankers had …")
k1, k2, k3, k4 = st.columns(4)
kpi(k1, f"+{base['intrate']['theta'] * 100:.1f} pp", "higher interest rate",
    "on its debt (average: 4.8%)", "up")
kpi(k2, f"{base['investment']['theta'] * 100:.1f} pp", "lower investment rate",
    "per year (average: 3.2%)", "down")
kpi(k3, f"{base['bvlev']['theta'] * 100:.1f} pp", "lower debt ratio",
    "debt / assets (average: 35%)", "purple")
kpi(k4, "20 of 71", "railroads fully tied",
    "≥ 90% of their bonds sold by board bankers", "neutral")
st.caption("Compared with a railroad without such ties, holding fixed firm and year differences, "
           "firm size and each railroad's own trend.")

st.write("")
c1, c2, c3 = st.columns(3)
card(c1, "❓ The question",
     "Did bankers on company boards <b>help</b> firms by watching over managers – or did they "
     "<b>exploit</b> their position, as critics of the “Money Trust” around J.P. Morgan claimed?")
card(c2, "🔍 The natural experiment",
     "The 1914 Clayton Act forced bankers to choose: sell a railroad's bonds <b>or</b> sit on its "
     "board. From 1921 most left. Railroads that relied on them lost them, the others did not.")
card(c3, "💡 The answer",
     "The affected railroads paid <b>more for debt</b>, <b>invested less</b> and were valued lower. "
     "The bankers were useful monitors. Our checks: the result holds, but comes from the "
     "<b>fully</b> tied railroads.")

st.write("")
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Results", "🔍 How we know", "🧪 Test it yourself", "⚠️ Caveats", "🎓 Quiz"])

# =========================================================================================
# Tab 1: Results
# =========================================================================================
TAKEAWAYS = {
    "intrate": "Tied railroads borrowed more cheaply – after the bankers left, the advantage disappeared",
    "investment": "Investment jumps from year to year – the regression shows tied railroads fell behind after 1921",
    "bvlev": "Tied railroads carried more debt – after 1921 the gap narrowed",
    "q": "Investors valued both groups alike in the early 1920s – then tied railroads fell behind",
}

with tab1:
    ctl1, ctl2 = st.columns([3, 2])
    y_sel = ctl1.radio("Outcome", list(OUTCOMES), horizontal=True,
                       format_func=lambda k: OUTCOMES[k]["short"], key="res_outcome")
    view = ctl2.radio("View", ["Averages", "Gap (regression)"], horizontal=True, key="res_view",
                      help="Averages: raw yearly means of both groups. Gap: yearly difference between the "
                           "groups relative to 1905, after removing firm and year differences.")
    section("Results", TAKEAWAYS[y_sel])
    if view == "Averages":
        st.plotly_chart(means_chart(get_means(y_sel), OUTCOMES[y_sel]["label"], pp=OUTCOMES[y_sel]["pp"]),
                        width="stretch")
        st.caption("Blue: the 20 railroads that sold at least 90% of their bonds through bankers on their "
                   "board in 1913. Grey: all other railroads. Raw yearly averages.")
    else:
        show_ci = st.toggle("Show uncertainty (95% confidence band)", value=True)
        st.plotly_chart(event_chart(get_event_study(y_sel), OUTCOMES[y_sel]["short"],
                                    pp=OUTCOMES[y_sel]["pp"], show_ci=show_ci), width="stretch")
        st.caption("Each point: how much larger the gap between tied and other railroads was than in 1905, "
                   "holding fixed firm and year differences and firm size. If the band includes zero, the "
                   "gap in that single year is not statistically clear – with only ~70 railroads, single "
                   "years are noisy.")

    with st.expander("📊 The regression table – one number for the whole period after 1920"):
        st.markdown(
            "Railroads are compared by their **share of debt sold by board bankers in 1913** (0 to 1). "
            "The number is the effect for a share of 1 vs. 0 after 1920. "
            "**Industrials and utilities** were not covered by the law: if a general change in banking "
            "drove the result, they would show an effect too – they do not. "
            "Stars: \\*\\*\\* p<0.01, \\*\\* p<0.05, \\* p<0.1.")
        st.dataframe(get_table(), hide_index=True, width="stretch")
        st.caption("Replicates Table 4 of Frydman & Hilt (2017). Standard errors clustered by firm.")

# =========================================================================================
# Tab 2: Research design
# =========================================================================================
with tab2:
    section("Research design", "The timing makes it a natural experiment")
    st.plotly_chart(timeline(), width="stretch", config={"displayModeBar": False})

    left, right = st.columns([3, 2], gap="large")
    with left:
        section("The treatment", "Most railroads relied on their board bankers fully – or not at all")
        st.plotly_chart(histogram(treatment_shares(rr)), width="stretch")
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
# Tab 3: Robustness playground
# =========================================================================================
with tab3:
    section("Robustness", "Change the authors' choices. Does the effect survive?")
    st.markdown("Grey is the paper's specification, **orange is yours**. Every change re-runs the regression.")

    rl = railroad_list(rr)
    largest5 = rl.nlargest(5, "assets13")["RRid"].tolist()

    ctrl, res = st.columns([2, 3], gap="large")
    with ctrl:
        with st.container(border=True):
            y_pg = st.radio("Outcome", list(OUTCOMES), horizontal=True,
                            format_func=lambda k: OUTCOMES[k]["short"], key="pg_outcome")
            measure = st.radio("How to measure ties to bankers", ["share", "binary"], horizontal=True,
                               format_func=lambda m: "Share 0–1 (paper)" if m == "share" else "Tied: yes / no")
            cutoff = st.slider("Tied if share is at least …", 0.10, 1.00, 0.90, 0.05,
                               disabled=(measure == "share"),
                               help="Only used for 'Tied: yes / no'. The paper's 'high' group uses 0.9.")
            trend = st.toggle("Allow tied railroads their own trend (θ2)", value=True,
                              help="The paper includes it. Switch it off for a simple before–after comparison.")
            drop_big = st.checkbox("Drop the 5 largest railroads")
            drop_named = st.multiselect("Drop specific railroads", rl["RRid"].tolist(),
                                        format_func=lambda i: rl.set_index("RRid").loc[i, "name"])
            years = st.slider("Years in the sample", 1905, 1929, (1905, 1929))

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
            st.plotly_chart(compare_chart(b, mine, pp=pp), width="stretch", config={"displayModeBar": False})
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
    f"Data from the authors' replication package (openICPSR 113038). Code: [GitHub]({REPO_URL}).")
