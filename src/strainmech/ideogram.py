"""Read the ideogram of an MMRRC GQC report into chromosome segments.

The ideogram (one bar per chromosome, coloured by genetic background, each
haplotype a half-width bar where the two differ) is drawn as vector graphics,
so the coloured rectangles can be read back out of the PDF exactly. The 50 Mb
gridlines calibrate the axis; the legend swatches, taken in order, are the rows
of the report's own genome composition table, which is how a colour gets its
background name. Two checks guard the result: every chromosome has to end at
its GRCm38 length, and the share of the genome painted with each colour pair
has to reproduce the percentage the composition table prints.

Reports for crosses and stocks carry no ideogram; ``parse`` returns ``None``.
The legend text itself is drawn as glyph outlines and is not read.
"""
from __future__ import annotations

import io
from collections import Counter

CHROMS = [str(i) for i in range(1, 20)] + ["X"]
# GRCm38 (mm10) chromosome lengths in Mb, the build the reports are drawn on.
LENGTH_MB = {
    "1": 195.47, "2": 182.11, "3": 160.04, "4": 156.51, "5": 151.83, "6": 149.74, "7": 145.44,
    "8": 129.40, "9": 124.60, "10": 130.69, "11": 122.08, "12": 120.13, "13": 120.42, "14": 124.90,
    "15": 104.04, "16": 98.21, "17": 94.99, "18": 90.70, "19": 61.43, "X": 171.03,
}
WHITE = (1.0, 1.0, 1.0)


def _mul(m, n):
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return (a * A + b * C, a * B + b * D, c * A + d * C, c * B + d * D, e * A + f * C + E, e * B + f * D + F)


def _apply(m, x, y):
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)


def _hatch_colours(pattern) -> tuple:
    """The two colours a hatch pattern is striped with (it is drawn as a small image)."""
    counts: Counter = Counter()
    for image in (pattern.get("/Resources", {}).get("/XObject", {}) or {}).values():
        image = image.get_object()
        if image.get("/Subtype") != "/Image" or image.get("/ColorSpace") != "/DeviceRGB":
            continue
        data = image.get_data()
        if len(data) != int(image["/Width"]) * int(image["/Height"]) * 3:
            continue
        counts.update(tuple(data[k : k + 3]) for k in range(0, len(data), 3))
    top = [tuple(round(v / 255, 3) for v in rgb) for rgb, _ in counts.most_common(2)]
    return ("hatch",) + tuple(sorted(top))


def shapes(stream, resources, reader, ctm=(1, 0, 0, 1, 0, 0), out=None, order=None):
    """Every filled or stroked path of a content stream, forms included, in drawing order."""
    from pypdf.generic import ContentStream

    out = [] if out is None else out
    order = order if order is not None else [0]
    xobjects = resources.get("/XObject", {}) or {}
    patterns = resources.get("/Pattern", {}) or {}
    fill, stroke, stack, path, sub, clip = (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), [], [], None, False
    for operands, op in ContentStream(stream, reader).operations:
        op = op.decode() if isinstance(op, bytes) else op
        if op == "q":
            stack.append((ctm, fill, stroke))
        elif op == "Q":
            ctm, fill, stroke = stack.pop()
        elif op == "cm":
            ctm = _mul(tuple(float(x) for x in operands), ctm)
        elif op == "rg":
            fill = tuple(round(float(x), 3) for x in operands)
        elif op == "g":
            fill = (round(float(operands[0]), 3),) * 3
        elif op == "RG":
            stroke = tuple(round(float(x), 3) for x in operands)
        elif op == "G":
            stroke = (round(float(operands[0]), 3),) * 3
        elif op == "scn" and operands and str(operands[-1]) in patterns:
            fill = _hatch_colours(patterns[str(operands[-1])].get_object())
        elif op == "re":
            x, y, w, h = (float(v) for v in operands)
            path.append(("rect", [_apply(ctm, x, y), _apply(ctm, x + w, y), _apply(ctm, x + w, y + h), _apply(ctm, x, y + h)]))
        elif op == "m":
            sub = [_apply(ctm, float(operands[0]), float(operands[1]))]
            path.append(("path", sub))
        elif op == "l" and sub is not None:
            sub.append(_apply(ctm, float(operands[0]), float(operands[1])))
        elif op == "c" and sub is not None:
            sub.append(_apply(ctm, float(operands[4]), float(operands[5])))
        elif op in ("v", "y") and sub is not None:
            sub.append(_apply(ctm, float(operands[2]), float(operands[3])))
        elif op in ("W", "W*"):
            clip = True
        elif op in ("f", "f*", "S", "s", "n", "B", "B*", "b", "b*"):
            if op != "n":
                for kind, points in path:
                    xs, ys = [p[0] for p in points], [p[1] for p in points]
                    # A closed four-corner path is a rectangle however it was written.
                    corners = {(round(px, 2), round(py, 2)) for px, py in points}
                    if kind == "path" and len(corners) == 4 and len({c[0] for c in corners}) == 2 and len({c[1] for c in corners}) == 2:
                        kind = "rect"
                    order[0] += 1
                    out.append(
                        {
                            "z": order[0],
                            "op": "stroke" if op in ("S", "s") else "fill",
                            "kind": kind,
                            "colour": stroke if op in ("S", "s") else fill,
                            "x0": min(xs), "y0": min(ys), "x1": max(xs), "y1": max(ys),
                            "points": len(points),
                        }
                    )
            path, sub, clip = [], None, False
        elif op == "Do":
            form = xobjects[operands[0]].get_object()
            if form.get("/Subtype") == "/Form":
                matrix = tuple(float(x) for x in form.get("/Matrix", [1, 0, 0, 1, 0, 0]))
                shapes(form, form.get("/Resources", {}), reader, _mul(matrix, ctm), out, order)
    return out


def page_shapes(pdf: bytes):
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(pdf))
    page = reader.pages[0]
    return shapes(page.get_contents(), page["/Resources"], reader)


def _hex(colour) -> str:
    if colour and colour[0] == "hatch":
        return "hatch:" + "+".join(_hex(c) for c in colour[1:])
    return "#" + "".join(f"{round(v * 255):02x}" for v in colour)


def _inside(s, box, pad=0.8):
    return s["x0"] >= box["x0"] - pad and s["x1"] <= box["x1"] + pad and s["y0"] >= box["y0"] - pad and s["y1"] <= box["y1"] + pad


def _paint(rects, lo, hi):
    """Paint of an interval: the rectangle drawn last over its midpoint."""
    mid = (lo + hi) / 2
    cover = [r for r in rects if r["y0"] <= mid <= r["y1"]]
    return max(cover, key=lambda r: r["z"])["colour"] if cover else None


def _column_segments(left, right):
    """Merge the two haplotype sides of one chromosome into (y0, y1, left, right) runs."""
    cuts = sorted({round(v, 2) for r in left + right for v in (r["y0"], r["y1"])})
    runs = []
    for lo, hi in zip(cuts, cuts[1:]):
        if hi - lo < 0.05:
            continue
        pair = (_paint(left, lo, hi), _paint(right, lo, hi))
        if pair == (None, None):
            continue
        if runs and runs[-1][2:] == pair and abs(runs[-1][1] - lo) < 0.05:
            runs[-1] = (runs[-1][0], hi) + pair
        else:
            runs.append((lo, hi) + pair)
    return runs


def parse(pdf: bytes, composition: list[dict] | None = None) -> dict | None:
    """Segments of the ideogram in Mb, or ``None`` when the report has none (crosses, stocks)."""
    sh = page_shapes(pdf)
    plots = [
        s for s in sh
        if s["op"] == "fill" and s["colour"] == WHITE and s["x1"] - s["x0"] > 300 and 150 < s["y1"] - s["y0"] < 400
    ]
    plot = None
    for cand in reversed(plots):
        grid = sorted(
            {round(s["y0"], 2) for s in sh if s["op"] == "stroke" and _inside(s, cand) and s["x1"] - s["x0"] > 0.9 * (cand["x1"] - cand["x0"]) and s["y1"] - s["y0"] < 0.5}
        )
        if len(grid) >= 3:
            plot = cand
            break
    if plot is None:
        return None
    steps = sorted(b - a for a, b in zip(grid, grid[1:]))
    per_mb = steps[len(steps) // 2] / 50.0  # major gridlines are 50 Mb apart
    zero = grid[0]

    def mb(y):
        return round((y - zero) / per_mb, 2)

    frames = [
        s for s in sh
        if s["op"] == "fill" and s["kind"] == "path" and s["colour"] == WHITE and s["z"] > plot["z"]
        and s["x1"] - s["x0"] > 100 and 12 < s["y1"] - s["y0"] < 120 and s["x0"] > plot["x0"] and s["y1"] < plot["y1"] + 60
    ]
    frame = frames[0] if frames else None
    frame_z = frame["z"] if frame else 10**9

    bars = [
        s for s in sh
        if s["op"] == "fill" and s["kind"] == "rect" and plot["z"] < s["z"] < frame_z and _inside(s, plot)
        and 3 < s["x1"] - s["x0"] < 25 and s["y1"] - s["y0"] > 0.05 and s["colour"] != WHITE
    ]
    if not bars:
        return None
    x_min, x_max = min(b["x0"] for b in bars), max(b["x1"] for b in bars)
    step = (x_max - x_min) / 19.6  # 20 bars, each 0.6 of the column step wide
    width = 0.6 * step
    columns: dict[int, dict[str, list]] = {}
    for b in bars:
        k = int((b["x0"] - x_min) / step + 0.2)
        offset = b["x0"] - (x_min + k * step)
        w = b["x1"] - b["x0"]
        sides = ("L", "R") if w > 0.8 * width else (("L",) if offset < 0.25 * width else ("R",))
        for side in sides:
            columns.setdefault(k, {"L": [], "R": []})[side].append(b)

    segments, deviation = [], 0.0
    for k in sorted(columns):
        if k >= len(CHROMS):
            continue
        chrom = CHROMS[k]
        runs = _column_segments(columns[k]["L"], columns[k]["R"])
        if runs:
            deviation = max(deviation, abs(mb(runs[-1][1]) - LENGTH_MB[chrom]))
        for lo, hi, a, b in runs:
            segments.append({"chr": chrom, "start_mb": mb(lo), "end_mb": mb(hi), "a": _hex(a) if a else "", "b": _hex(b) if b else ""})

    # Legend: each entry is a full swatch followed by its right half, in reading order.
    legend = []
    if frame:
        inside = sorted((s for s in sh if s["op"] == "fill" and s["z"] > frame["z"] and _inside(s, frame)), key=lambda s: s["z"])
        swatches = [s for s in inside if s["kind"] == "rect" and s["x1"] - s["x0"] > 5 and s["y1"] - s["y0"] > 2]
        i = 0
        while i < len(swatches):
            full = swatches[i]
            half = swatches[i + 1] if i + 1 < len(swatches) and abs(swatches[i + 1]["y0"] - full["y0"]) < 0.5 and swatches[i + 1]["x0"] > full["x0"] + 1 else None
            legend.append((_hex(full["colour"]), _hex((half or full)["colour"])))
            i += 2 if half else 1

    markers = []
    for s in sh:
        if s["op"] == "fill" and s["kind"] == "path" and plot["z"] < s["z"] < frame_z and _inside(s, plot) and s["colour"] not in (WHITE, (0.0, 0.0, 0.0)) and 4 < s["x1"] - s["x0"] < 30 and s["points"] <= 8:
            k = int(((s["x0"] + s["x1"]) / 2 - x_min) / step)
            if 0 <= k < len(CHROMS):
                markers.append({"chr": CHROMS[k], "mb": mb((s["y0"] + s["y1"]) / 2), "colour": _hex(s["colour"])})

    y_bar = [
        s for s in sh
        if s["op"] == "fill" and s["kind"] == "rect" and s["z"] > plot["z"] and s["x0"] > plot["x1"] and s["y0"] > plot["y0"] and s["y1"] < plot["y1"]
        and 4 < s["x1"] - s["x0"] < 25 and s["y1"] - s["y0"] > 20 and s["colour"] != WHITE
    ]
    out = {
        "build": "GRCm38",
        "max_length_deviation_mb": round(deviation, 2),
        "segments": segments,
        "markers": [{"chr": m["chr"], "mb": m["mb"]} for m in markers],
        "y": sorted({_hex(s["colour"]) for s in y_bar}),
    }
    names, checks, how = name_paints(out, legend, composition or [])
    out["naming"] = how
    out["composition_check"] = checks
    if how != "unresolved":
        for segment in out["segments"]:
            segment["a"], segment["b"] = names.get(segment["a"], segment["a"]), names.get(segment["b"], segment["b"])
        out["y"] = [names.get(c, c) for c in out["y"]]
    return out


IGNORED_SWATCHES = {"#ffffff", "#d3d3d3"}  # "IBD" and "not genotyped" legend entries
TOLERANCE_PCT = 0.5


def _sides(background: str) -> tuple[str, str]:
    left, _, right = background.partition(" X ")
    return left.strip(), right.strip()


def name_paints(ideogram: dict, legend: list[tuple[str, str]], composition: list[dict]):
    """Give every paint its background name from the report's composition table.

    Returns (paint -> name, one check row per composition row, how it was done).
    """
    shares = fractions(ideogram)
    rows = [c for c in composition if c["zygosity"] in ("Homozygous", "Heterozygous")]
    entries = [e for e in legend if e[0] not in IGNORED_SWATCHES and e in shares]

    def fits(row, pair):
        return (row["zygosity"] == "Homozygous") == (pair[0] == pair[1]) and abs(shares[pair] - row["genome_pct"]) <= TOLERANCE_PCT

    assignment, how = None, "unresolved"
    if len(entries) == len(rows) and all(fits(r, e) for r, e in zip(rows, entries)):
        assignment, how = list(zip(rows, entries)), "legend order, confirmed by genome share"
    else:
        # No usable legend: pair each row with the unused paint pair of the same
        # zygosity whose genome share is closest.
        free, assignment = list(shares), []
        for row in rows:
            options = [p for p in free if fits(row, p)]
            if not options:
                assignment = None
                break
            best = min(options, key=lambda p: abs(shares[p] - row["genome_pct"]))
            free.remove(best)
            assignment.append((row, best))
        if assignment is not None and not free:
            how = "genome share"
        else:
            assignment = None
    if assignment is None:
        return {}, [], "unresolved"

    names: dict[str, str] = {}
    for row, pair in assignment:  # homozygous rows name a colour outright
        if row["zygosity"] == "Homozygous":
            names[pair[0]] = row["background"]
    for row, pair in assignment:
        if row["zygosity"] == "Heterozygous":
            for paint, name in zip(pair, _sides(row["background"])):
                if paint.startswith("hatch:"):
                    continue
                names.setdefault(paint, name)
    for row, pair in assignment:  # a hatch is two backgrounds that could not be told apart
        for paint, name in zip(pair, _sides(row["background"])):
            if paint.startswith("hatch:"):
                parts = [names.get(c) for c in paint[6:].split("+")]
                names.setdefault(paint, " or ".join(sorted(parts)) + " (not resolved)" if all(parts) else name)
    checks = [
        {"background": row["background"], "zygosity": row["zygosity"], "table_pct": row["genome_pct"], "ideogram_pct": shares[pair]}
        for row, pair in assignment
    ]
    return names, checks, how


def fractions(ideogram: dict) -> dict:
    """Share of the genome (chr 1-19 and X, by length) painted with each pair of paints."""
    total = sum(s["end_mb"] - s["start_mb"] for s in ideogram["segments"])
    out: Counter = Counter()
    for s in ideogram["segments"]:
        out[(s["a"], s["b"])] += (s["end_mb"] - s["start_mb"]) / total * 100
    return {k: round(v, 2) for k, v in out.most_common()}


def majority(ideogram: dict) -> tuple[str, str]:
    """The genotype most of the genome has."""
    return next(iter(fractions(ideogram)))


def other_segments(ideogram: dict) -> list[dict]:
    """Segments that are not the majority genotype, neighbours of one genotype merged."""
    main = majority(ideogram)
    out: list[dict] = []
    for s in ideogram["segments"]:
        if (s["a"], s["b"]) == main:
            continue
        last = out[-1] if out else None
        if last and last["chr"] == s["chr"] and (last["a"], last["b"]) == (s["a"], s["b"]) and abs(last["end_mb"] - s["start_mb"]) < 0.01:
            last["end_mb"] = s["end_mb"]
        else:
            out.append(dict(s))
    return out


def genotype_label(a: str, b: str) -> str:
    return f"{a}, homozygous" if a == b else f"{a} / {b}, heterozygous"
