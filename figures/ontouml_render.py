"""A small renderer for OntoUML class diagrams laid out by hand.

Each diagram is drawn once, through a backend-neutral list of primitives, and
written as vector PDF (fonts embedded), vector SVG and a high-resolution PNG.
Requires Pillow and ReportLab.
"""
import math
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT_DIR = "/System/Library/Fonts/Supplemental/"
FONTS = {False: FONT_DIR + "Arial.ttf", True: FONT_DIR + "Arial Bold.ttf"}
pdfmetrics.registerFont(TTFont("Arial", FONTS[False]))
pdfmetrics.registerFont(TTFont("Arial-Bold", FONTS[True]))

# Sizes, in points.
NAME_SIZE = 13
STEREO_SIZE = 10.5
SOURCE_SIZE = 9.5
LABEL_SIZE = 11
MULT_SIZE = 10.5
BOX_H = 46
PAD_X = 14
LINE = "#2b2b2b"
TEXT = "#111111"
STROKE_W = 1.0

# OntoUML colour conventions by ontological nature.
COLOURS = {
    "object": "#F9D3D6",      # kinds, roles, categories of objects
    "aspect": "#D3E2F5",      # intrinsic modes, qualities
    "relator": "#D5EDCC",     # relators
    "event": "#FAEFB5",       # events
    "situation": "#F6D9BC",   # situations
    "abstract": "#FFFFFF",    # abstract individuals
    "mixed": "#E9E9E9",       # non-sortals over several natures
}

# The ontologies a class is reused from, by class name; a box names them under the
# class. A figure script fills this in; a class that is not listed has no such line.
SOURCES = {}

_measure_cache = {}


def text_width(s, size, bold=False):
    key = (s, size, bold)
    if key not in _measure_cache:
        f = ImageFont.truetype(FONTS[bold], size=200)
        _measure_cache[key] = f.getlength(s) * size / 200.0
    return _measure_cache[key]


class Node:
    def __init__(self, nid, name, stereo, cx, cy, nature, minw=0):
        self.id, self.name, self.stereo = nid, name, stereo
        self.cx, self.cy, self.nature = cx, cy, nature
        self.source = f"from {SOURCES[name]}" if name in SOURCES else ""
        w = max(text_width(name, NAME_SIZE, True), text_width(f"«{stereo}»", STEREO_SIZE),
                text_width(self.source, SOURCE_SIZE))
        self.w = max(w + 2 * PAD_X, minw)
        self.h = BOX_H

    @property
    def x0(self): return self.cx - self.w / 2
    @property
    def x1(self): return self.cx + self.w / 2
    @property
    def y0(self): return self.cy - self.h / 2
    @property
    def y1(self): return self.cy + self.h / 2

    def port(self, side, at=None):
        """A point on a side; `at` is an absolute x (top/bottom) or y (left/right)."""
        if side == "t": return (self.cx if at is None else at, self.y0)
        if side == "b": return (self.cx if at is None else at, self.y1)
        if side == "l": return (self.x0, self.cy if at is None else at)
        if side == "r": return (self.x1, self.cy if at is None else at)
        raise ValueError(side)


class Diagram:
    def __init__(self, title):
        self.title = title
        self.nodes = {}
        self.ops = []          # drawing primitives, painted in order
        self.labels = []       # drawn last, above the lines

    # ---- model -------------------------------------------------------------
    def node(self, nid, stereo, cx, cy, nature, name=None, minw=0):
        self.nodes[nid] = Node(nid, name or nid, stereo, cx, cy, nature, minw)
        return self.nodes[nid]

    # ---- primitives --------------------------------------------------------
    def _line(self, pts, dash=None):
        self.ops.append(("line", pts, dash))

    def _poly(self, pts, fill):
        self.ops.append(("poly", pts, fill))

    def _text(self, x, y, s, size, bold=False, anchor="start", italic=False, halo=True, layer=None):
        (self.labels if layer is None else layer).append(("text", x, y, s, size, bold, anchor, halo))

    # ---- routing -----------------------------------------------------------
    def _clip(self, n, toward):
        """Where the line from a node's centre toward a point leaves the node."""
        dx, dy = toward[0] - n.cx, toward[1] - n.cy
        if dx == 0 and dy == 0:
            return (n.cx, n.cy)
        tx = (n.w / 2) / abs(dx) if dx else float("inf")
        ty = (n.h / 2) / abs(dy) if dy else float("inf")
        t = min(tx, ty)
        return (n.cx + dx * t, n.cy + dy * t)

    def _route(self, src, dst, via):
        if src[1] == "c" or dst[1] == "c":
            A, B = self.nodes[src[0]], self.nodes[dst[0]]
            first = via[0] if via else (B.cx, B.cy)
            last = via[-1] if via else (A.cx, A.cy)
            a = self._clip(A, first) if src[1] == "c" else A.port(src[1], src[2] if len(src) > 2 else None)
            b = self._clip(B, last) if dst[1] == "c" else B.port(dst[1], dst[2] if len(dst) > 2 else None)
            return [a] + list(via or []) + [b]
        a = self.nodes[src[0]].port(src[1], src[2] if len(src) > 2 else None)
        b = self.nodes[dst[0]].port(dst[1], dst[2] if len(dst) > 2 else None)
        if via:
            return [a] + list(via) + [b]
        if abs(a[0] - b[0]) < 0.5 or abs(a[1] - b[1]) < 0.5:
            return [a, b]
        if src[1] in "lr":
            mx = (a[0] + b[0]) / 2
            return [a, (mx, a[1]), (mx, b[1]), b]
        my = (a[1] + b[1]) / 2
        return [a, (a[0], my), (b[0], my), b]

    # ---- associations ------------------------------------------------------
    def assoc(self, src, dst, name="", stereo="", msrc="", mdst="", via=None,
              seg=None, pos=0.5, side=None, diamond=None, msrc_side=None, mdst_side=None,
              lab_dx=0, lab_dy=0, arrow=True):
        pts = self._route(src, dst, via)
        self._line(pts)
        if diamond:
            end, nxt = (pts[-1], pts[-2]) if diamond == "dst" else (pts[0], pts[1])
            self._diamond(end, nxt)
        if msrc:
            self._mult(pts[0], pts[1], msrc, msrc_side, 18 if diamond == "src" else 0)
        if mdst:
            self._mult(pts[-1], pts[-2], mdst, mdst_side, 18 if diamond == "dst" else 0)
        if name or stereo:
            self._assoc_label(pts, name, stereo, seg, pos, side, lab_dx, lab_dy, arrow)
        return pts

    def _diamond(self, tip, toward, length=17, width=10):
        ux, uy = _unit(tip, toward)
        px, py = -uy, ux
        mid = (tip[0] + ux * length / 2, tip[1] + uy * length / 2)
        back = (tip[0] + ux * length, tip[1] + uy * length)
        pts = [tip, (mid[0] + px * width / 2, mid[1] + py * width / 2), back,
               (mid[0] - px * width / 2, mid[1] - py * width / 2)]
        self._poly(pts, "#FFFFFF")

    def _mult(self, end, nxt, s, side, skip=0):
        ux, uy = _unit(end, nxt)
        end = (end[0] + ux * skip, end[1] + uy * skip)
        if abs(ux) > 0.2 and abs(uy) > 0.2:
            # Diagonal: along the line, then to one side of it.
            sgn = -1 if side in ("left", "below") else 1
            px, py = -uy * sgn, ux * sgn
            x = end[0] + ux * 16 + px * 9
            y = end[1] + uy * 16 + py * 9 + MULT_SIZE * 0.35
            self._text(x, y, s, MULT_SIZE, anchor="middle")
            return
        horizontal = abs(ux) > abs(uy)
        if horizontal:
            x = end[0] + ux * 7
            above = side != "below"
            y = end[1] - 5 if above else end[1] + MULT_SIZE + 3
            anchor = "start" if ux > 0 else "end"
        else:
            right = side != "left"
            x = end[0] + (5 if right else -5)
            y = end[1] + uy * 8 + (MULT_SIZE if uy > 0 else 0) - (0 if uy > 0 else 0)
            if uy < 0:
                y = end[1] - 8
            anchor = "start" if right else "end"
        self._text(x, y, s, MULT_SIZE, anchor=anchor)

    def _assoc_label(self, pts, name, stereo, seg, pos, side, dx, dy, arrow):
        segs = list(zip(pts[:-1], pts[1:]))
        if seg is None:
            seg = max(range(len(segs)), key=lambda i: _dist(*segs[i]))
        a, b = segs[seg]
        mx, my = a[0] + (b[0] - a[0]) * pos + dx, a[1] + (b[1] - a[1]) * pos + dy
        horizontal = abs(b[0] - a[0]) >= abs(b[1] - a[1])
        st = f"«{stereo}»" if stereo else ""
        if abs(b[0] - a[0]) > 4 and abs(b[1] - a[1]) > 4:
            # A diagonal segment: the label sits on the line, haloed.
            lines = ([(st, STEREO_SIZE)] if st else []) + ([(name, LABEL_SIZE)] if name else [])
            total = sum(size + 2 for _, size in lines)
            y = my - total / 2 + lines[0][1] - 1
            for s, size in lines:
                self._text(mx, y, s, size, anchor="middle")
                last_y, last_s, last_size = y, s, size
                y += size + 2
            if name and arrow:
                ux, uy = _unit(a, b)
                w = text_width(name, LABEL_SIZE)
                self._arrow_dir(mx + w / 2 + 9, last_y - LABEL_SIZE * 0.36, ux, uy)
            return
        if horizontal:
            below = side == "below"
            if below:
                y_st, y_nm = my + 14, my + (28 if st else 15)
            else:
                y_nm, y_st = my - 6, my - 6 - (LABEL_SIZE + 2)
                if not st:
                    y_nm = my - 6
            if st:
                self._text(mx, y_st, st, STEREO_SIZE, anchor="middle")
            if name:
                self._text(mx, y_nm, name, LABEL_SIZE, bold=False, anchor="middle")
                if arrow:
                    w = text_width(name, LABEL_SIZE)
                    d = 1 if b[0] > a[0] else -1
                    ax = mx + d * (w / 2 + 9)
                    self._arrow(ax, y_nm - LABEL_SIZE * 0.36, d, 0)
        else:
            left = side == "left"
            anchor = "end" if left else "start"
            x = mx + (-7 if left else 7)
            lines = [(st, STEREO_SIZE, False)] if st else []
            if name:
                lines.append((name, LABEL_SIZE, False))
            total = sum(l[1] + 3 for l in lines)
            y = my - total / 2 + lines[0][1]
            for s, size, bold in lines:
                self._text(x, y, s, size, bold=bold, anchor=anchor)
                last_y = y
                y += size + 3
            if name and arrow:
                w = text_width(name, LABEL_SIZE)
                d = 1 if b[1] > a[1] else -1
                ax = x + (w + 9 if not left else -w - 9)
                self._arrow(ax, last_y - LABEL_SIZE * 0.36, 0, d)

    def _arrow_dir(self, x, y, ux, uy, s=4.2):
        px, py = -uy, ux
        pts = [(x + ux * s, y + uy * s),
               (x - ux * s * 0.6 + px * s * 0.8, y - uy * s * 0.6 + py * s * 0.8),
               (x - ux * s * 0.6 - px * s * 0.8, y - uy * s * 0.6 - py * s * 0.8)]
        self.labels.append(("poly", pts, LINE))

    def _arrow(self, x, y, dx, dy, s=4.2):
        if dx:
            pts = [(x + dx * s, y), (x - dx * s * 0.6, y - s * 0.8), (x - dx * s * 0.6, y + s * 0.8)]
        else:
            pts = [(x, y + dy * s), (x - s * 0.8, y - dy * s * 0.6), (x + s * 0.8, y - dy * s * 0.6)]
        self.labels.append(("poly", pts, LINE))

    # ---- generalizations ---------------------------------------------------
    def gen_bus(self, parent, children, bus_y, at=None):
        """Children below the parent, joined by a horizontal bus."""
        p = self.nodes[parent]
        tip = (p.cx if at is None else at, p.y1)
        base_y = tip[1] + 13
        xs = [self.nodes[c].cx for c in children] + [tip[0]]
        self._line([(tip[0], base_y), (tip[0], bus_y)])
        self._line([(min(xs), bus_y), (max(xs), bus_y)])
        for c in children:
            n = self.nodes[c]
            self._line([(n.cx, bus_y), (n.cx, n.y0)])
        self._triangle(tip, (tip[0], base_y))

    def gen_trunk(self, parent, children, trunk_x):
        """Children stacked to the right of a vertical trunk under the parent."""
        p = self.nodes[parent]
        tip = (trunk_x, p.y1)
        base_y = tip[1] + 13
        last = max(self.nodes[c].cy for c in children)
        self._line([(trunk_x, base_y), (trunk_x, last)])
        for c in children:
            n = self.nodes[c]
            self._line([(trunk_x, n.cy), (n.x0, n.cy)])
        self._triangle(tip, (tip[0], base_y))

    def gen(self, child, parent, src_side="t", dst_side="b", via=None, src_at=None, dst_at=None):
        pts = self._route((child, src_side, src_at), (parent, dst_side, dst_at), via)
        tip, prev = pts[-1], pts[-2]
        ux, uy = _unit(tip, prev)
        base = (tip[0] + ux * 13, tip[1] + uy * 13)
        self._line(pts[:-1] + [base])
        self._triangle(tip, base)

    def _triangle(self, tip, base, width=13):
        ux, uy = _unit(tip, base)
        px, py = -uy, ux
        pts = [tip, (base[0] + px * width / 2, base[1] + py * width / 2),
               (base[0] - px * width / 2, base[1] - py * width / 2)]
        self._poly(pts, "#FFFFFF")

    # ---- notes ---------------------------------------------------------------
    def caption_text(self, x, y, s, size=10.5, anchor="start"):
        self._text(x, y, s, size, anchor=anchor, halo=False)

    # ---- painting --------------------------------------------------------------
    def _all_ops(self):
        ops = _with_hops(self.ops)
        for n in self.nodes.values():
            ops.append(("box", n))
        ops += self.labels
        return ops

    def bounds(self, margin=14):
        xs, ys = [], []
        for n in self.nodes.values():
            xs += [n.x0, n.x1]; ys += [n.y0, n.y1]
        for op in self.ops + self.labels:
            if op[0] in ("line", "poly"):
                for x, y in op[1]:
                    xs.append(x); ys.append(y)
            elif op[0] == "text":
                _, x, y, s, size, bold, anchor, _h = op
                w = text_width(s, size, bold)
                x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
                xs += [x0, x0 + w]; ys += [y - size, y + 3]
        return min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin

    def save(self, stem, png_width_px=4200):
        bx0, by0, bx1, by1 = self.bounds()
        W, H = bx1 - bx0, by1 - by0
        ops = self._all_ops()
        _save_svg(stem + ".svg", ops, bx0, by0, W, H, self.title)
        _save_png(stem + ".png", ops, bx0, by0, W, H, png_width_px)
        return W, H


HOP_R = 6   # radius of the bridge a horizontal line makes over a vertical one


def _with_hops(ops):
    """Where a horizontal line crosses a vertical line of another polyline, the
    horizontal one jumps over it with a small semicircular bridge."""
    lines = [i for i, op in enumerate(ops) if op[0] == "line"]
    verticals = []
    for i in lines:
        for a, b in zip(ops[i][1][:-1], ops[i][1][1:]):
            if abs(a[0] - b[0]) < 0.01 and abs(a[1] - b[1]) > 0.01:
                verticals.append((i, a[0], min(a[1], b[1]), max(a[1], b[1])))
    out = list(ops)
    for i in lines:
        pts = ops[i][1]
        new = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            if abs(a[1] - b[1]) < 0.01 and abs(a[0] - b[0]) > 0.01:
                y, d = a[1], (1 if b[0] > a[0] else -1)
                xs = sorted({x for j, x, y0, y1 in verticals
                             if j != i and y0 + HOP_R < y < y1 - HOP_R
                             and min(a[0], b[0]) + 2 * HOP_R < x < max(a[0], b[0]) - 2 * HOP_R},
                            key=lambda x: d * x)
                for x in xs:
                    for k in range(9):
                        t = math.pi * k / 8
                        new.append((x - d * HOP_R * math.cos(t), y - HOP_R * math.sin(t)))
            new.append(b)
        out[i] = ("line", new, ops[i][2])
    return out


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1.0
    return dx / d, dy / d


def _dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _box_texts(n):
    if not n.name and not n.stereo:
        return []
    st = f"«{n.stereo}»"
    if n.source:
        return [(n.cx, n.cy - 10, st, STEREO_SIZE, False), (n.cx, n.cy + 5, n.name, NAME_SIZE, True),
                (n.cx, n.cy + 17.5, n.source, SOURCE_SIZE, False)]
    return [(n.cx, n.cy - 4, st, STEREO_SIZE, False), (n.cx, n.cy + 13, n.name, NAME_SIZE, True)]


# ---- SVG -------------------------------------------------------------------------
BOLD_ATTR = ' font-weight="bold"'


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _save_svg(path, ops, ox, oy, W, H, title):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" '
           f'width="{W:.1f}pt" height="{H:.1f}pt">',
           f"<title>{_esc(title)}</title>",
           '<style>text{font-family:Arial,Helvetica,"Liberation Sans",sans-serif;fill:%s}</style>' % TEXT,
           f'<rect x="0" y="0" width="{W:.1f}" height="{H:.1f}" fill="#ffffff"/>']
    T = lambda x, y: (x - ox, y - oy)
    anchors = {"start": "start", "middle": "middle", "end": "end"}
    for op in ops:
        if op[0] == "line":
            pts = " ".join("%.2f,%.2f" % T(*p) for p in op[1])
            out.append(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="{STROKE_W}" '
                       f'stroke-linejoin="miter"/>')
        elif op[0] == "poly":
            pts = " ".join("%.2f,%.2f" % T(*p) for p in op[1])
            out.append(f'<polygon points="{pts}" fill="{op[2]}" stroke="{LINE}" stroke-width="{STROKE_W}"/>')
        elif op[0] == "box":
            n = op[1]
            x, y = T(n.x0, n.y0)
            out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{n.w:.2f}" height="{n.h:.2f}" '
                       f'fill="{COLOURS[n.nature]}" stroke="{LINE}" stroke-width="{STROKE_W}"/>')
            for cx, cy, s, size, bold in _box_texts(n):
                tx, ty = T(cx, cy)
                out.append(f'<text x="{tx:.2f}" y="{ty:.2f}" font-size="{size}" text-anchor="middle"'
                           f'{BOLD_ATTR if bold else ""}>{_esc(s)}</text>')
        elif op[0] == "text":
            _, x, y, s, size, bold, anchor, halo = op
            tx, ty = T(x, y)
            h = ' stroke="#ffffff" stroke-width="3.2" paint-order="stroke" stroke-linejoin="round"' if halo else ""
            out.append(f'<text x="{tx:.2f}" y="{ty:.2f}" font-size="{size}" text-anchor="{anchors[anchor]}"'
                       f'{BOLD_ATTR if bold else ""}{h}>{_esc(s)}</text>')
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")


# ---- PDF -------------------------------------------------------------------------
def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _save_pdf(path, ops, ox, oy, W, H, title):
    c = rl_canvas.Canvas(path, pagesize=(W, H), initialFontName="Arial", initialFontSize=10)
    c.setTitle(title)
    c.setLineWidth(STROKE_W)
    c.setLineJoin(0)
    T = lambda x, y: (x - ox, H - (y - oy))

    def draw_text(x, y, s, size, bold, anchor, halo):
        font = "Arial-Bold" if bold else "Arial"
        w = pdfmetrics.stringWidth(s, font, size)
        tx, ty = T(x, y)
        if anchor == "middle": tx -= w / 2
        elif anchor == "end": tx -= w
        if halo:
            c.setFillColorRGB(1, 1, 1)
            c.setStrokeColorRGB(1, 1, 1)
            t = c.beginText(tx, ty); t.setFont(font, size); t.setTextRenderMode(2)
            c.setLineWidth(3.2); c.setLineJoin(1)
            t.textOut(s); c.drawText(t)
            c.setLineWidth(STROKE_W); c.setLineJoin(0)
        c.setFillColorRGB(*_hex(TEXT))
        t = c.beginText(tx, ty); t.setFont(font, size); t.setTextRenderMode(0)
        t.textOut(s); c.drawText(t)

    for op in ops:
        c.setStrokeColorRGB(*_hex(LINE))
        if op[0] == "line":
            p = c.beginPath()
            pts = [T(*q) for q in op[1]]
            p.moveTo(*pts[0])
            for q in pts[1:]:
                p.lineTo(*q)
            c.drawPath(p, stroke=1, fill=0)
        elif op[0] == "poly":
            p = c.beginPath()
            pts = [T(*q) for q in op[1]]
            p.moveTo(*pts[0])
            for q in pts[1:]:
                p.lineTo(*q)
            p.close()
            c.setFillColorRGB(*_hex(op[2]))
            c.drawPath(p, stroke=1, fill=1)
        elif op[0] == "box":
            n = op[1]
            x, y = T(n.x0, n.y1)
            c.setFillColorRGB(*_hex(COLOURS[n.nature]))
            c.rect(x, y, n.w, n.h, stroke=1, fill=1)
            for cx, cy, s, size, bold in _box_texts(n):
                draw_text(cx, cy, s, size, bold, "middle", False)
        elif op[0] == "text":
            _, x, y, s, size, bold, anchor, halo = op
            draw_text(x, y, s, size, bold, anchor, halo)
    c.showPage()
    c.save()


# ---- PNG -------------------------------------------------------------------------
def _save_png(path, ops, ox, oy, W, H, width_px):
    ss = 2                                   # supersampling for anti-aliasing
    k = width_px / W
    K = k * ss
    img = Image.new("RGB", (int(W * K) + 1, int(H * K) + 1), "white")
    d = ImageDraw.Draw(img)
    T = lambda x, y: ((x - ox) * K, (y - oy) * K)
    lw = max(1, round(STROKE_W * K))
    fonts = {}

    def font(size, bold):
        key = (size, bold)
        if key not in fonts:
            fonts[key] = ImageFont.truetype(FONTS[bold], size=max(1, round(size * K)))
        return fonts[key]

    def draw_text(x, y, s, size, bold, anchor, halo):
        a = {"start": "ls", "middle": "ms", "end": "rs"}[anchor]
        kw = dict(font=font(size, bold), anchor=a, fill=TEXT)
        if halo:
            kw.update(stroke_width=max(1, round(1.6 * K)), stroke_fill="white")
        d.text(T(x, y), s, **kw)

    def polyline(pts):
        P = [T(*p) for p in pts]
        d.line(P, fill=LINE, width=lw, joint="curve")

    for op in ops:
        if op[0] == "line":
            polyline(op[1])
        elif op[0] == "poly":
            P = [T(*p) for p in op[1]]
            d.polygon(P, fill=op[2])
            d.line(P + [P[0]], fill=LINE, width=lw, joint="curve")
        elif op[0] == "box":
            n = op[1]
            (x0, y0), (x1, y1) = T(n.x0, n.y0), T(n.x1, n.y1)
            d.rectangle([x0, y0, x1, y1], fill=COLOURS[n.nature], outline=LINE, width=lw)
            for cx, cy, s, size, bold in _box_texts(n):
                draw_text(cx, cy, s, size, bold, "middle", False)
        elif op[0] == "text":
            _, x, y, s, size, bold, anchor, halo = op
            draw_text(x, y, s, size, bold, anchor, halo)
    img = img.resize((img.width // ss, img.height // ss), Image.LANCZOS)
    img.save(path, dpi=(600, 600))
