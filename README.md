# Bankers in the boardroom – an interactive look at Frydman & Hilt (2017)

Interactive website for Problem Set 4 of *Empirical Methods* (University of Zurich, HS 2026).
It presents the paper's research question and main results for a general audience and lets readers test
how robust the results are.

### 🌐 Live website: https://ps4-website-qsbqgz23tbmk6pdkjvuhcj.streamlit.app/

- **Paper:** Frydman, C. & Hilt, E. (2017). Investment Banks as Corporate Monitors in the Early Twentieth Century
  United States. *American Economic Review*, 107(7), 1938–1970. https://doi.org/10.1257/aer.20150143
- **Data:** authors' replication package, openICPSR project 113038:
  https://www.openicpsr.org/openicpsr/project/113038/version/V1/view

## What the website shows

- **Header** – key numbers and a summary box (question, natural experiment, answer) in plain language
- **📈 Results** – average outcomes of tied vs. other railroads over time, or the yearly gap from the
  regression (event study) with confidence bands; plus the full regression table (all coefficients incl.
  the outcome-specific controls) for railroads and, as a falsification test, for industrials and utilities
- **🔍 How we know** – timeline of the natural experiment and the distribution of the treatment variable
- **🧩 Our extensions** – the three checks from our replication: three treatment groups instead of a linear
  share (E6), no differential trend (E1) and leaving out one railroad at a time (E4)
- **🧪 Test it yourself** – re-estimates the main regression live: treatment as share or yes/no with an
  adjustable cut-off, with or without the differential trend, dropping railroads, choosing the years
- **⚠️ Caveats** – omitted variable bias from other events in 1920, and an ideal research design
- **🎓 Quiz** – three multiple-choice questions with instant feedback and three exam-style questions with solutions

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Folder structure

```
├── app.py               # the website (layout and text)
├── src/
│   ├── analysis.py      # data loading and regressions (firm and year FE, SE clustered by firm)
│   ├── charts.py        # Plotly charts (incl. the animated main chart)
│   ├── tables.py        # regression tables as styled HTML
│   ├── glossary.py      # plain-language explanations shown when hovering technical words
│   └── kpi.py           # key-number cards with count-up animation
├── assets/
│   └── style.css        # design: dark theme, glass cards, light effects, animations
├── data/                # data from the authors' replication package (unchanged) + our results
│   ├── acctgdat.dta     # railroad accounting data, 1905–1929
│   ├── boarddat.dta     # boards and underwriting relationships
│   ├── indutil.dta      # industrials and utilities (falsification test)
│   └── leave_one_out.csv  # our 284 leave-one-out estimates (E4), made with: python -m src.analysis
├── .streamlit/
│   └── config.toml      # colours and settings
└── requirements.txt
```

The regressions are the same as in our replication of the paper's Table 4 and of Table 3 in our report
(identical coefficients and standard errors).
