"""Small, dependency-free chart builders that return HTML/SVG strings.

Colours are never written here: marks carry a CSS variable (``--t1`` … for the
ordinal tier ramp, ``--c1`` … for categorical series) that the report's
stylesheet defines once for light and once for dark. Every mark has a
``data-tip`` the page turns into a hover tooltip, and every chart can be
followed by :func:`data_table` so the numbers are readable without the chart.
"""

from __future__ import annotations

import math
from html import escape

# Tier groups used in every figure, most to least specific. Ordinal blue ramp.
TIER_GROUPS = [
    ("stock", "Cites the strain by MMRRC number", "--t1", ("catalog", "stock_cited")),
    ("mgi", "Curated to the allele by MGI", "--t2", ("mgi_curated",)),
    ("tiab", "Names the model in title or abstract", "--t3", ("name_title_abstract",)),
    ("body", "Names the model in full text only", "--t4", ("name_fulltext",)),
]


def fmt(n) -> str:
    if n is None:
        return "–"
    if isinstance(n, float) and not n.is_integer():
        return f"{n:,.1f}"
    return f"{int(n):,}"


def nice_ticks(top: float, target: int = 4) -> list[float]:
    """Round tick values from 0 up to at least ``top``."""
    if top <= 0:
        return [0, 1]
    raw = top / target
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    if step < 1:
        step = 1
    ticks = [0.0]
    while ticks[-1] < top:
        ticks.append(ticks[-1] + step)
    return ticks


def legend(items: list[tuple[str, str]]) -> str:
    """``items`` = [(label, css variable)]."""
    spans = "".join(
        f'<span class="key"><i style="background:var({var})"></i>{escape(label)}</span>' for label, var in items
    )
    return f'<div class="legend">{spans}</div>'


def data_table(headers: list[str], rows: list[list], summary: str = "Show the numbers") -> str:
    head = "".join(f"<th>{escape(str(h))}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(fmt(c) if isinstance(c, (int, float)) else str(c))}</td>" for c in row) + "</tr>"
        for row in rows
    )
    return (
        f'<details class="datatable"><summary>{escape(summary)}</summary>'
        f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div></details>'
    )


def stacked_columns(
    xs: list,
    series: list[tuple[str, str, str]],
    values: dict,
    *,
    width: int = 760,
    height: int = 250,
    y_title: str = "",
    x_every: int | None = None,
    note_last: str = "",
) -> str:
    """Stacked columns over an ordered x axis (years).

    ``series`` = [(key, label, css variable)], drawn bottom to top.
    ``values[x][key]`` = number. ``note_last`` annotates the final column
    (used to mark an incomplete year).
    """
    left, right, top, bottom = 44, 12, 14, 30
    plot_w, plot_h = width - left - right, height - top - bottom
    totals = [sum(values.get(x, {}).get(k, 0) for k, _, _ in series) for x in xs]
    ticks = nice_ticks(max(totals) if totals else 1)
    y_max = ticks[-1]
    slot = plot_w / max(len(xs), 1)
    bar = max(3.0, min(24.0, slot - 2))
    parts = [
        f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(y_title)}" '
        f'preserveAspectRatio="xMidYMid meet">'
    ]
    for t in ticks:
        y = top + plot_h - plot_h * t / y_max
        cls = "axis" if t == 0 else "grid"
        parts.append(f'<line class="{cls}" x1="{left}" x2="{width - right}" y1="{y:.1f}" y2="{y:.1f}"/>')
        parts.append(f'<text class="tick" x="{left - 6}" y="{y + 3.5:.1f}" text-anchor="end">{fmt(t)}</text>')
    if x_every is None:
        x_every = max(1, math.ceil(len(xs) / (12 if width > 600 else 7)))
    for i, x in enumerate(xs):
        cx = left + slot * (i + 0.5)
        y = top + plot_h
        present = [(k, label, var, values.get(x, {}).get(k, 0)) for k, label, var in series]
        present = [p for p in present if p[3] > 0]
        for j, (key, label, var, v) in enumerate(present):
            h = plot_h * v / y_max
            is_top = j == len(present) - 1
            gap = 0 if j == 0 else 2  # surface gap between stacked segments
            seg_h = max(h - gap, 0.6)
            y0 = y - h
            tip = f"{x} · {label}: {fmt(v)} of {fmt(totals[i])}"
            if is_top and seg_h > 4 and bar >= 8:
                r = 4
                d = (
                    f"M{cx - bar / 2:.1f},{y0 + seg_h:.1f} v{-(seg_h - r):.1f} q0,{-r} {r},{-r} "
                    f"h{bar - 2 * r:.1f} q{r},0 {r},{r} v{seg_h - r:.1f} z"
                )
                parts.append(f'<path d="{d}" style="fill:var({var})" data-tip="{escape(tip)}"/>')
            else:
                parts.append(
                    f'<rect x="{cx - bar / 2:.1f}" y="{y0:.1f}" width="{bar:.1f}" height="{seg_h:.1f}" '
                    f'style="fill:var({var})" data-tip="{escape(tip)}"/>'
                )
            y -= h
        # Label every n-th column, counted back from the latest so the last year is always named.
        if (len(xs) - 1 - i) % x_every == 0:
            parts.append(f'<text class="tick" x="{cx:.1f}" y="{height - 10}" text-anchor="middle">{escape(str(x))}</text>')
    if note_last and xs:
        cx = left + slot * (len(xs) - 0.5)
        y = top + plot_h - plot_h * totals[-1] / y_max - 6
        parts.append(f'<text class="tick" x="{cx:.1f}" y="{max(y, 10):.1f}" text-anchor="end">{escape(note_last)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def line_chart(
    xs: list,
    series: list[tuple[str, str, list]],
    *,
    width: int = 760,
    height: int = 240,
    percent: bool = False,
    y_title: str = "",
    tip_extra: dict | None = None,
) -> str:
    """Lines over an ordered x axis. ``series`` = [(label, css variable, values)].

    ``None`` values break the line. The last point of each series is marked
    and labelled with its value.
    """
    left, right, top, bottom = 44, 54, 14, 30
    plot_w, plot_h = width - left - right, height - top - bottom
    flat = [v for _, _, vals in series for v in vals if v is not None]
    ticks = nice_ticks(max(flat) if flat else 1)
    y_max = ticks[-1]

    def show(v):
        return f"{v:.0f}%" if percent else fmt(v)

    def px(i, v):
        x = left + (plot_w * i / (len(xs) - 1) if len(xs) > 1 else plot_w / 2)
        return x, top + plot_h - plot_h * v / y_max

    parts = [
        f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(y_title)}" '
        f'preserveAspectRatio="xMidYMid meet">'
    ]
    for t in ticks:
        y = top + plot_h - plot_h * t / y_max
        parts.append(f'<line class="{"axis" if t == 0 else "grid"}" x1="{left}" x2="{width - right}" y1="{y:.1f}" y2="{y:.1f}"/>')
        parts.append(f'<text class="tick" x="{left - 6}" y="{y + 3.5:.1f}" text-anchor="end">{show(t)}</text>')
    every = max(1, math.ceil(len(xs) / (12 if width > 600 else 7)))
    for i, x in enumerate(xs):
        if (len(xs) - 1 - i) % every == 0:
            parts.append(f'<text class="tick" x="{px(i, 0)[0]:.1f}" y="{height - 10}" text-anchor="middle">{escape(str(x))}</text>')
    for label, var, vals in series:
        run: list[str] = []
        last = None
        for i, v in enumerate(vals):
            if v is None:
                if len(run) > 1:
                    parts.append(f'<polyline class="line" style="stroke:var({var})" points="{" ".join(run)}"/>')
                run = []
                continue
            x, y = px(i, v)
            run.append(f"{x:.1f},{y:.1f}")
            last = (i, v, x, y)
        if len(run) > 1:
            parts.append(f'<polyline class="line" style="stroke:var({var})" points="{" ".join(run)}"/>')
        for i, v in enumerate(vals):
            if v is None:
                continue
            x, y = px(i, v)
            extra = (tip_extra or {}).get((label, xs[i]), "")
            tip = f"{xs[i]} · {label}: {show(v)}" + (f" ({extra})" if extra else "")
            parts.append(f'<circle class="hit" cx="{x:.1f}" cy="{y:.1f}" r="9" data-tip="{escape(tip)}"/>')
        if last:
            _, v, x, y = last
            parts.append(f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="4" style="fill:var({var})"/>')
            parts.append(f'<text class="endlabel" x="{x + 8:.1f}" y="{y + 4:.1f}">{show(v)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def hbars(rows: list[dict], *, var: str = "--c1", unit: str = "", max_value: float | None = None) -> str:
    """Horizontal bars as HTML. ``rows`` = [{"label", "value", "tip"?, "note"?}]."""
    top = max_value or max((r["value"] for r in rows), default=1) or 1
    out = ['<div class="hbars">']
    for r in rows:
        pct = 100 * r["value"] / top
        tip = r.get("tip") or f"{r['label']}: {fmt(r['value'])}{unit}"
        note = f'<span class="note">{escape(r["note"])}</span>' if r.get("note") else ""
        out.append(
            f'<div class="hbar" data-tip="{escape(tip)}"><span class="lbl">{escape(r["label"])}{note}</span>'
            f'<span class="track"><i style="width:{pct:.2f}%;background:var({var})"></i></span>'
            f'<span class="val">{fmt(r["value"])}{escape(unit)}</span></div>'
        )
    out.append("</div>")
    return "".join(out)


def stacked_hbar(segments: list[tuple[str, str, float]], *, total: float | None = None) -> str:
    """One horizontal stacked bar. ``segments`` = [(label, css variable, value)]."""
    total = total or sum(v for _, _, v in segments) or 1
    cells = "".join(
        f'<i style="flex:{v / total:.5f};background:var({var})" data-tip="{escape(label)}: {fmt(v)} ({100 * v / total:.0f}%)"></i>'
        for label, var, v in segments
        if v > 0
    )
    return f'<span class="stack">{cells}</span>'
