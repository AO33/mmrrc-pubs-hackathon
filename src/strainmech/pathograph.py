"""Draw a mechanism card's causal graph (its "pathograph") as inline SVG.

Nodes are the card's mechanisms and phenotypes; edges are the ``downstream``
links. Layout is a layered (Sugiyama) drawing read left to right: genetic
alteration on the left, organism-level outcomes on the right.
"""

from __future__ import annotations

import textwrap
from collections.abc import Callable
from html import escape

from grandalf.graphs import Edge, Graph, Vertex
from grandalf.layouts import SugiyamaLayout

NODE_W = 196
LINE_H = 14
PAD_X, PAD_Y = 10, 8
SCALE_LABEL = {"MOLECULAR": "molecular", "CELLULAR": "cellular", "TISSUE": "tissue", "ORGANISM": "organism"}


def _slug(prefix: str, name: str) -> str:
    return prefix + "-" + "".join(c.lower() if c.isalnum() else "-" for c in name).strip("-")


class _View:
    def __init__(self, w: float, h: float):
        self.w, self.h = w, h
        self.xy = (0.0, 0.0)


class _Route:
    """Receives an edge's waypoints from the layout (one per layer it crosses)."""

    def __init__(self) -> None:
        self.pts: list[tuple[float, float]] = []

    def setpath(self, pts) -> None:
        self.pts = [tuple(p) for p in pts]


def _curve(points: list[tuple[float, float]]) -> str:
    """Smooth path through the points, leaving and entering each one horizontally."""
    d = [f"M{points[0][0]:.1f},{points[0][1]:.1f}"]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if abs(y1 - y0) < 0.5:
            d.append(f"L{x1:.1f},{y1:.1f}")
            continue
        sign = 1 if x1 >= x0 else -1
        bend = sign * max(18.0, abs(x1 - x0) / 2)
        d.append(f"C{x0 + bend:.1f},{y0:.1f} {x1 - bend:.1f},{y1:.1f} {x1:.1f},{y1:.1f}")
    return " ".join(d)


def build(
    card: dict,
    anchor_prefix: str,
    *,
    marker_id: str | None = None,
    node_tip: Callable[[str], str] | None = None,
    edge_tip: Callable[[str, str], str] | None = None,
) -> str:
    """Return the pathograph SVG for one card, or "" when it has no edges.

    ``node_tip`` and ``edge_tip`` return extra attributes (a hover card) for a
    node or an edge. ``marker_id`` must be unique on the page when several
    graphs share an ``anchor_prefix``.
    """
    modifiers: dict[str, list[str]] = {}
    for mod in card.get("modifiers") or []:
        for target in mod.get("affects") or []:
            kind = mod["modifier_type"].replace("_", " ").lower()
            modifiers.setdefault(target, []).append("other factors" if kind == "other" else kind)

    nodes: dict[str, dict] = {}
    for m in card.get("mechanisms") or []:
        nodes[m["name"]] = {"kind": "mechanism", "meta": [SCALE_LABEL.get(m.get("biological_scale"), "")], "onset": m.get("onset")}
    for p in card.get("phenotypes") or []:
        nodes[p["name"]] = {"kind": "phenotype", "meta": ["phenotype"], "onset": p.get("onset")}
    edges = [
        (m["name"], e["target"], bool(e.get("evidence")), e.get("description", ""))
        for m in card.get("mechanisms") or []
        for e in m.get("downstream") or []
        if e["target"] in nodes and e["target"] != m["name"]
    ]
    if not edges:
        return ""
    linked = {a for a, *_ in edges} | {b for _, b, *_ in edges}

    vertices: dict[str, Vertex] = {}
    for name, node in nodes.items():
        if name not in linked:
            continue
        node["lines"] = textwrap.wrap(name, 29) or [name]
        meta = " · ".join(x for x in node["meta"] if x)
        if node["onset"]:
            meta += f" · from {node['onset']}" if len(str(node["onset"])) < 18 else ""
        node["meta_line"] = meta
        mods = sorted(set(modifiers.get(name, [])))
        node["mod_line"] = ("varies with " + ", ".join(mods)) if mods else ""
        if len(node["mod_line"]) > 34:
            node["mod_line"] = node["mod_line"][:33] + "…"
        n_lines = len(node["lines"]) + 1 + bool(node["mod_line"])
        node["h"] = n_lines * LINE_H + 2 * PAD_Y
        v = Vertex(name)
        # grandalf lays layers out top to bottom; swap width and height to read left to right.
        v.view = _View(node["h"] + 14, NODE_W + 56)
        vertices[name] = v

    routes = [_Route() for _ in edges]
    graph_edges = []
    for (a, b, *_), route in zip(edges, routes):
        edge = Edge(vertices[a], vertices[b])
        edge.view = route
        graph_edges.append(edge)
    graph = Graph(list(vertices.values()), graph_edges)
    for component in graph.C:
        layout = SugiyamaLayout(component)
        layout.init_all()
        layout.draw(8)

    # Stack connected components vertically.
    placed: dict[str, tuple[float, float]] = {}
    shift: dict[str, tuple[float, float]] = {}
    offset = 0.0
    for component in sorted(graph.C, key=lambda c: -len(c.sV)):
        pts = {v.data: (v.view.xy[1], v.view.xy[0]) for v in component.sV}  # transpose
        min_x = min(x for x, _ in pts.values())
        min_y = min(y - nodes[n]["h"] / 2 for n, (_, y) in pts.items())
        max_y = max(y + nodes[n]["h"] / 2 for n, (_, y) in pts.items())
        for n, (x, y) in pts.items():
            shift[n] = (NODE_W / 2 + 4 - min_x, offset + 6 - min_y)
            placed[n] = (x + shift[n][0], y + shift[n][1])
        offset += max_y - min_y + 26

    width = max(x for x, _ in placed.values()) + NODE_W / 2 + 6
    height = offset
    # Each graph needs its own marker: one defined inside a hidden view does not draw.
    marker = f"arrow-{marker_id or anchor_prefix}"
    # Moderately wide graphs shrink to fit; very wide ones keep their size and scroll.
    fit = ' style="max-width:100%;height:auto"' if width <= 1180 else ""
    out = [
        f'<svg class="pathograph" viewBox="0 0 {width:.0f} {height:.0f}" width="{width:.0f}" height="{height:.0f}"{fit} '
        f'role="img" aria-label="Causal graph of the model">',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto-start-reverse"><path class="arrowhead" d="M0,1 L9,5 L0,9 z"/></marker></defs>',
    ]
    for (a, b, has_evidence, description), route in zip(edges, routes):
        (ax, ay), (bx, by) = placed[a], placed[b]
        if bx >= ax:
            x1, x2 = ax + NODE_W / 2, bx - NODE_W / 2 - 2
        else:  # back edge
            x1, x2 = ax - NODE_W / 2, bx + NODE_W / 2 + 2
        sign = 1 if bx >= ax else -1
        # An edge that crosses a layer runs level through it, in the lane the layout kept free.
        dx, dy = shift[a]
        points = [(x1, ay)]
        for gy, gx in route.pts[1:-1]:
            points += [(gx + dx - sign * NODE_W / 2, gy + dy), (gx + dx + sign * NODE_W / 2, gy + dy)]
        points.append((x2, by))
        d = _curve(points)
        tip = f"{a} → {b}" + (f": {description}" if description else "") + ("" if has_evidence else " (no edge-specific quote)")
        cls = "edge" if has_evidence else "edge weak"
        out.append(f'<path class="{cls}" d="{d}" marker-end="url(#{marker})"/>')
        extra = edge_tip(a, b) if edge_tip else ""
        out.append(f'<path class="edge-hit" d="{d}" ' + (extra or f'data-tip="{escape(tip)}"') + "/>")
    for name, (x, y) in placed.items():
        node = nodes[name]
        h = node["h"]
        x0, y0 = x - NODE_W / 2, y - h / 2
        target = _slug(anchor_prefix, name)
        extra = (" " + node_tip(name)).replace(' tabindex="0"', "") if node_tip else ""
        out.append(
            f'<g class="node {node["kind"]}" data-goto="{escape(target)}" tabindex="0" role="link" aria-label="{escape(name)}"{extra}>'
        )
        out.append(f'<rect class="box" x="{x0:.1f}" y="{y0:.1f}" width="{NODE_W}" height="{h:.1f}" rx="6"/>')
        out.append(f'<rect class="stripe" x="{x0:.1f}" y="{y0 + 5:.1f}" width="3" height="{h - 10:.1f}" rx="1.5"/>')
        ty = y0 + PAD_Y + 10
        for line in node["lines"]:
            out.append(f'<text class="name" x="{x0 + PAD_X + 2:.1f}" y="{ty:.1f}">{escape(line)}</text>')
            ty += LINE_H
        out.append(f'<text class="meta" x="{x0 + PAD_X + 2:.1f}" y="{ty:.1f}">{escape(node["meta_line"])}</text>')
        if node["mod_line"]:
            ty += LINE_H
            out.append(f'<text class="meta mod" x="{x0 + PAD_X + 2:.1f}" y="{ty:.1f}">{escape(node["mod_line"])}</text>')
        out.append("</g>")
    out.append("</svg>")
    return "".join(out)


def upstream(card: dict, name: str) -> dict:
    """The part of ``card`` that leads to node ``name``: it and every mechanism with a path to it."""
    parents: dict[str, set[str]] = {}
    for m in card.get("mechanisms") or []:
        for e in m.get("downstream") or []:
            parents.setdefault(e["target"], set()).add(m["name"])
    keep, todo = {name}, [name]
    while todo:
        for parent in parents.get(todo.pop(), ()):
            if parent not in keep:
                keep.add(parent)
                todo.append(parent)
    mechanisms = [
        {**m, "downstream": [e for e in m.get("downstream") or [] if e["target"] in keep]}
        for m in card.get("mechanisms") or []
        if m["name"] in keep
    ]
    phenotypes = [p for p in card.get("phenotypes") or [] if p["name"] == name]
    modifiers = [{**x, "affects": [a for a in x.get("affects") or [] if a in keep]} for x in card.get("modifiers") or []]
    return {"mechanisms": mechanisms, "phenotypes": phenotypes, "modifiers": modifiers}


def slug(prefix: str, name: str) -> str:
    return _slug(prefix, name)
