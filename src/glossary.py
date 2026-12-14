"""Plain-language explanations for technical words. term() wraps a word in a span that shows
the explanation when hovered (pure CSS, see .term in assets/style.css)."""

from html import escape

GLOSSARY = {
    "theta1": "The main estimate: how much more the outcome changed after 1920 for a fully tied railroad "
              "(share 1) than for an untied one (share 0).",
    "theta2": "An extra yearly trend for tied railroads, so that θ1 does not just pick up a development "
              "that had started before the law.",
    "pp": "Percentage points: the difference between two percentages. From 4.8% to 5.3% is +0.5 pp "
          "(about 10% more).",
    "fe": "Fixed effects: one dummy per railroad and one per year. They remove everything that is constant "
          "for a railroad, and everything that hit all railroads in the same year.",
    "clustered": "Standard errors that allow the errors of one railroad to be related across years. "
                 "Otherwise the uncertainty would be understated.",
    "r2": "Share of the variation in the outcome that the regression explains (between 0 and 1).",
    "q": "Tobin's q: market value of a firm divided by the replacement value of its assets – "
         "how highly investors value the firm.",
    "clayton": "US antitrust law of 1914. Its Section 10 stopped bankers from both selling a railroad's "
               "securities and sitting on its board. It only took effect in 1921.",
    "money_trust": "Name for the small group of New York bankers around J.P. Morgan who, critics said, "
                   "controlled large parts of US industry.",
    "control": "Extra variables from the authors' data that are taken into account in the regression.",
}


def term(word, key, side="up"):
    """Word with a dotted underline; hovering shows the explanation. side: 'up' or 'right'."""
    return (f'<span class="term {side}" tabindex="0" data-tip="{escape(GLOSSARY[key], quote=True)}">'
            f'{word}</span>')
