"""Row of key-number cards with a count-up animation (runs in a small embedded HTML box)."""

import json

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&display=swap');
* {box-sizing: border-box; margin: 0;}
html, body {background: transparent; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display",
            "Inter", "Helvetica Neue", sans-serif; -webkit-font-smoothing: antialiased;}
.row {display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; padding: 40px 48px 52px;}
.kpi {position: relative; overflow: hidden; border-radius: 24px; padding: 20px 20px 18px; min-height: 150px;
      background: linear-gradient(135deg, rgba(255,255,255,0.10), rgba(255,255,255,0.03));
      border: 1px solid rgba(255,255,255,0.14);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.22), 0 8px 24px rgba(0,0,0,0.32), 0 0 44px -12px var(--halo);
      transition: transform .45s cubic-bezier(.2,.8,.2,1), box-shadow .45s ease, border-color .45s ease;
      opacity: 0; transform: translateY(18px); animation: fadeUp .9s cubic-bezier(.2,.8,.2,1) both;}
.kpi::after {content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none;
             background: linear-gradient(125deg, rgba(255,255,255,0.18) 0%, rgba(255,255,255,0.04) 22%, transparent 45%);}
.kpi:hover {transform: translateY(-4px); border-color: rgba(255,255,255,0.26);
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.28), 0 12px 30px rgba(0,0,0,0.42), 0 0 54px -8px var(--halo);}
.value {font-size: clamp(1.6rem, 4.2vw, 2.8rem); font-weight: 700; letter-spacing: -0.03em; line-height: 1;
        background: var(--grad); -webkit-background-clip: text; background-clip: text; color: transparent;
        font-variant-numeric: tabular-nums;}
.label {font-size: 1.02rem; font-weight: 600; color: #f5f5f7; margin-top: 10px;}
.sub {font-size: .85rem; color: #86868b; margin-top: 4px; line-height: 1.35;}
@keyframes fadeUp {from {opacity: 0; transform: translateY(18px);} to {opacity: 1; transform: none;}}
@media (max-width: 720px) {.row {grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; padding: 34px 36px 44px;} .kpi {padding: 14px 12px; min-height: 140px;}
                           .label {font-size: .9rem;} .sub {font-size: .75rem;}}
@media (prefers-reduced-motion: reduce) {.kpi {animation: none; opacity: 1; transform: none; transition: none;}}
"""

JS = """
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('.value').forEach((el, i) => {
  const target = parseFloat(el.dataset.target), dec = parseInt(el.dataset.decimals);
  const pre = el.dataset.prefix, suf = el.dataset.suffix;
  const fmt = v => (v > 0 && pre === '+' ? '+' : '') + v.toFixed(dec).replace('-', '−') + suf;
  if (reduce) { el.textContent = fmt(target); return; }
  const dur = 1400, start = performance.now() + 250 + i * 120;
  el.textContent = fmt(0);
  function tick(now) {
    const t = Math.min(Math.max((now - start) / dur, 0), 1);
    const e = 1 - Math.pow(1 - t, 3);           // ease-out cubic
    el.textContent = fmt(target * e);
    if (t < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
});
"""


def kpi_row_html(items):
    """items: list of dicts with value, decimals, prefix ('+' or ''), suffix, label, sub, grad, halo."""
    cards = []
    for i, it in enumerate(items):
        cards.append(
            f'<div class="kpi" style="--grad: {it["grad"]}; --halo: {it["halo"]}; animation-delay: {0.25 + i * 0.1:.2f}s">'
            f'<div class="value" data-target="{it["value"]}" data-decimals="{it["decimals"]}" '
            f'data-prefix="{it["prefix"]}" data-suffix="{it["suffix"]}">'
            f'{json.dumps(it["value"])}{it["suffix"]}</div>'
            f'<div class="label">{it["label"]}</div><div class="sub">{it["sub"]}</div></div>')
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head>"
            f"<body><div class='row'>{''.join(cards)}</div><script>{JS}</script></body></html>")
