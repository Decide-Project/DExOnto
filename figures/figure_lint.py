"""Layout checks for ontouml_render diagrams.

A diagram is "broken" when boxes overlap, a line runs through a box, or a text
(name, stereotype, multiplicity, caption) collides with a box, a line or another
text. `problems(d)` lists every such defect; make_figures.py refuses to write a
figure that has any.
"""
from ontouml_render import text_width

EPS = 1.0  # tolerance, in points: touching a border is not a collision
GAP = 2.0  # least clear space between two texts, in points


def _text_box(op):
    _, x, y, s, size, bold, anchor, _halo = op
    w = text_width(s, size, bold)
    x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    return (x0, y - size * 0.75, x0 + w, y + size * 0.2)


def text_boxes(ops):
    """Boxes of the texts and arrowheads among drawing primitives."""
    out = []
    for op in ops:
        if op[0] == "text":
            out.append(_text_box(op))
        elif op[0] == "poly":
            xs, ys = [p[0] for p in op[1]], [p[1] for p in op[1]]
            out.append((min(xs), min(ys), max(xs), max(ys)))
    return out


def _shrink(b, e=EPS):
    return (b[0] + e, b[1] + e, b[2] - e, b[3] - e)


def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _seg_hits(p, q, b):
    """Does the axis-parallel (or general) segment p-q enter the open box b?"""
    x0, y0, x1, y1 = b
    if x0 >= x1 or y0 >= y1:
        return False
    # Liang-Barsky clipping
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pk == 0:
            if qk <= 0:
                return False
            continue
        t = qk / pk
        if pk < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 >= t1:
            return False
    return True


def problems(d):
    # legend swatches have no name and are skipped
    boxes = {k: (n.x0, n.y0, n.x1, n.y1) for k, n in d.nodes.items() if n.name}
    segs = []
    for op in d.ops:
        if op[0] == "line":
            pts = op[1]
            segs += list(zip(pts[:-1], pts[1:]))
    texts = [(op[3], _text_box(op)) for op in d.labels if op[0] == "text"]
    out = []
    ids = list(boxes)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if _overlap(_shrink(boxes[a]), boxes[b]):
                out.append(f"boxes overlap: {a} / {b}")
    for nid, b in boxes.items():
        for p, q in segs:
            if _seg_hits(p, q, _shrink(b)):
                out.append(f"line through box {nid}: {p} -> {q}")
                break
    for k, (s, tb) in enumerate(texts):
        for nid, b in boxes.items():
            if _overlap(_shrink(tb), b):
                out.append(f"text '{s}' overlaps box {nid}")
        for p, q in segs:
            if _seg_hits(p, q, _shrink(tb)):
                out.append(f"text '{s}' crossed by line {p} -> {q}")
                break
        for s2, tb2 in texts[k + 1:]:
            if _overlap(_shrink(tb, -GAP), tb2):
                out.append(f"texts overlap: '{s}' / '{s2}'")
    return out


shrink, overlap, seg_hits = _shrink, _overlap, _seg_hits
