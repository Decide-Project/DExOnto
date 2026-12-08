"""Automatic orthogonal routing for ontouml_render diagrams.

Nodes are placed by hand; this module chooses ports, finds orthogonal paths by
A* search on a grid (avoiding boxes, penalising bends, crossings and lines
running along each other) and places labels where they collide with nothing.
"""
import heapq
import math

from ontouml_render import text_width, LABEL_SIZE, STEREO_SIZE, MULT_SIZE

G = 6            # grid step, in points
MARGIN = 10      # clearance kept around boxes
STUB = 26        # straight run out of a box before a line may turn
SLOT = 32        # spacing between ports on one side
BEND = 30        # cost of a bend
CROSS = 150       # cost of crossing another line
ALONG = 400      # cost of running along another line
NEAR = 4         # cost of running next to another line
HUG = 5          # cost per step of running along a box side, where its labels go
HUG_BAND = 24     # width of that strip beyond MARGIN, in points
LBL_PAD = 2


class Router:
    def __init__(self, diagram):
        self.d = diagram
        xs = [n.x0 for n in diagram.nodes.values()] + [n.x1 for n in diagram.nodes.values()]
        ys = [n.y0 for n in diagram.nodes.values()] + [n.y1 for n in diagram.nodes.values()]
        self.x0, self.y0 = min(xs) - 120, min(ys) - 120
        self.W = int((max(xs) + 120 - self.x0) / G) + 1
        self.H = int((max(ys) + 120 - self.y0) / G) + 1
        self.blocked = set()
        for n in diagram.nodes.values():
            for i in range(self._gx(n.x0 - MARGIN), self._gx(n.x1 + MARGIN) + 1):
                for j in range(self._gy(n.y0 - MARGIN), self._gy(n.y1 + MARGIN) + 1):
                    self.blocked.add((i, j))
        # strips just outside each box: running along them squeezes the labels of the lines
        # that leave that side, so it costs a little ('v' strips left/right, 'h' above/below)
        self.hug = {}
        for n in diagram.nodes.values():
            for i in range(self._gx(n.x0 - MARGIN - HUG_BAND), self._gx(n.x1 + MARGIN + HUG_BAND) + 1):
                for j in range(self._gy(n.y0 - MARGIN - HUG_BAND), self._gy(n.y1 + MARGIN + HUG_BAND) + 1):
                    inx = self._gx(n.x0 - MARGIN) <= i <= self._gx(n.x1 + MARGIN)
                    iny = self._gy(n.y0 - MARGIN) <= j <= self._gy(n.y1 + MARGIN)
                    if iny and not inx:
                        self.hug.setdefault((i, j), set()).add("v")
                    elif inx and not iny:
                        self.hug.setdefault((i, j), set()).add("h")
        self.occ = {}          # cell -> set of axes ('h' or 'v') used by lines
        self.edges = []        # pending association specs
        self.label_boxes = []  # placed label rectangles
        self.side_load = {}    # (node, side) -> list of edge indices

    # ---- grid helpers -------------------------------------------------------------
    def _gx(self, x): return int(round((x - self.x0) / G))
    def _gy(self, y): return int(round((y - self.y0) / G))
    def _px(self, i): return self.x0 + i * G
    def _py(self, j): return self.y0 + j * G

    def mark_polyline(self, pts):
        for a, b in zip(pts[:-1], pts[1:]):
            self._mark_segment(a, b)

    def _mark_segment(self, a, b):
        ax, ay, bx, by = self._gx(a[0]), self._gy(a[1]), self._gx(b[0]), self._gy(b[1])
        if ay == by:
            for i in range(min(ax, bx), max(ax, bx) + 1):
                self.occ.setdefault((i, ay), set()).add("h")
        elif ax == bx:
            for j in range(min(ay, by), max(ay, by) + 1):
                self.occ.setdefault((ax, j), set()).add("v")

    def mark_existing_lines(self):
        for op in self.d.ops:
            if op[0] == "line":
                self.mark_polyline(op[1])

    # ---- specification ----------------------------------------------------------------
    def add(self, src, dst, sides=None, **kw):
        """Queue an association; `sides` may fix the (source, target) sides."""
        self.edges.append(dict(src=src, dst=dst, sides=sides, kw=kw))

    def _capacity(self, nid, side):
        n = self.d.nodes[nid]
        return max(1, int(((n.w if side in "tb" else n.h) - 10) // SLOT) + 1)

    def _pick_side(self, a, b):
        """The side of `a` facing `b`, or the next best one when it is full."""
        A, B = self.d.nodes[a], self.d.nodes[b]
        dx, dy = B.cx - A.cx, B.cy - A.cy
        h = "r" if dx > 0 else "l"
        v = "b" if dy > 0 else "t"
        prefs = [h, v] if abs(dx) * 0.55 > abs(dy) else [v, h]
        prefs += [{"r": "l", "l": "r", "t": "b", "b": "t"}[prefs[1]], {"r": "l", "l": "r", "t": "b", "b": "t"}[prefs[0]]]
        reserved = getattr(self, "reserved", {})
        for side in prefs:
            if (a, side) in reserved:
                continue
            if len(self.side_load.get((a, side), [])) < self._capacity(a, side):
                return side
        for side in prefs:
            if (a, side) not in reserved:
                return side
        return prefs[0]

    def _auto_sides(self, a, b):
        A, B = self.d.nodes[a], self.d.nodes[b]
        dx, dy = B.cx - A.cx, B.cy - A.cy
        # prefer leaving through the side facing the other node
        if abs(dx) * 0.55 > abs(dy):
            return ("r", "l") if dx > 0 else ("l", "r")
        return ("b", "t") if dy > 0 else ("t", "b")

    # ---- routing --------------------------------------------------------------------
    def route_all(self):
        # Decide sides, then spread ports along each side in the order of the
        # other end, so lines leaving one side do not cross each other there.
        order0 = sorted(range(len(self.edges)), key=lambda k: self._length(self.edges[k]))
        for k in order0:
            e = self.edges[k]
            if e["sides"]:
                ss, ts = e["sides"]
            else:
                ss = self._pick_side(e["src"], e["dst"])
                ts = self._pick_side(e["dst"], e["src"])
            e["s_side"], e["t_side"] = ss, ts
            self.side_load.setdefault((e["src"], ss), []).append((k, "s"))
            self.side_load.setdefault((e["dst"], ts), []).append((k, "t"))
        for (nid, side), lst in self.side_load.items():
            n = self.d.nodes[nid]
            other = []
            for k, which in lst:
                e = self.edges[k]
                o = self.d.nodes[e["dst"] if which == "s" else e["src"]]
                other.append(((o.cx if side in "tb" else o.cy), k, which))
            other.sort()
            m = len(other)
            span = (n.w if side in "tb" else n.h) - 12
            step = min(SLOT, span / max(m, 1))
            centre = n.cx if side in "tb" else n.cy
            for idx, (_, k, which) in enumerate(other):
                pos = centre + (idx - (m - 1) / 2) * step
                pos = (self._px(self._gx(pos)) if side in "tb" else self._py(self._gy(pos)))
                self.edges[k]["s_at" if which == "s" else "t_at"] = pos
        # Shortest edges first: they have the fewest choices.
        order = sorted(range(len(self.edges)), key=lambda k: self._length(self.edges[k]))
        for k in order:
            self._route_one(self.edges[k])
        # Texts are placed once every line is known, by trying where the
        # renderer would really draw them and keeping the clearest place.
        self._place_texts(order)
        for k in order:
            self._draw(self.edges[k])

    # ---- exact text placement --------------------------------------------------------
    def _place_texts(self, order):
        from figure_lint import text_boxes, shrink, overlap, seg_hits
        d = self.d
        boxes = [(n.x0, n.y0, n.x1, n.y1) for n in d.nodes.values() if n.name]
        segs = [s for op in d.ops if op[0] == "line" for s in zip(op[1][:-1], op[1][1:])]
        for e in self.edges:
            segs += list(zip(e["pts"][:-1], e["pts"][1:]))
        placed = text_boxes(d.labels)      # texts already in the diagram

        def trial(draw):
            n0 = len(d.labels)
            draw()
            new = d.labels[n0:]
            del d.labels[n0:]
            return text_boxes(new)

        def cost(tbs):
            c = 0
            for tb in tbs:
                s = shrink(tb)
                c += 1000 * sum(overlap(s, b) for b in boxes)
                c += 100 * sum(seg_hits(p, q, s) for p, q in segs)
                c += 100 * sum(overlap(s, shrink(pb)) for pb in placed)
            return c

        # multiplicities first: they are tied to the line ends
        for k in order:
            e = self.edges[k]
            pts, kw = e["pts"], e["kw"]
            for key, end, nxt, dia in (("msrc", pts[0], pts[1], "src"), ("mdst", pts[-1], pts[-2], "dst")):
                text = kw.get(key)
                if not text:
                    continue
                skip = 18 if kw.get("diamond") == dia else 0
                if key + "_side" in kw:
                    sides = [kw[key + "_side"]]
                else:
                    sides = [None, "left"] if abs(nxt[0] - end[0]) < 0.5 else [None, "below"]
                best = min(sides, key=lambda sd: cost(trial(lambda: d._mult(end, nxt, text, sd, skip))))
                kw[key + "_side"] = best
                placed += trial(lambda: d._mult(end, nxt, text, best, skip))
        # then names and stereotypes
        for k in order:
            e = self.edges[k]
            pts, kw = e["pts"], e["kw"]
            name, stereo = kw.get("name", ""), kw.get("stereo", "")
            if not name and not stereo:
                continue
            cands = []
            for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
                if "seg" in kw and kw["seg"] != i:
                    continue
                horiz = abs(b[0] - a[0]) >= abs(b[1] - a[1])
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                for pos in ([kw["pos"]] if "pos" in kw else (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8, 0.12, 0.88)):
                    for side in ([kw["side"]] if "side" in kw else ((None, "below") if horiz else (None, "left"))):
                        tbs = trial(lambda: d._assoc_label(pts, name, stereo, i, pos, side, 0, 0,
                                                           kw.get("arrow", True)))
                        need = max(tb[2] - tb[0] for tb in tbs) + 30 if horiz else \
                            max(tb[3] for tb in tbs) - min(tb[1] for tb in tbs) + 26
                        score = cost(tbs) + (60 if need > L else 0) + abs(pos - 0.5) * 10 - L * 0.01
                        cands.append((score, i, pos, side, tbs))
            score, i, pos, side, tbs = min(cands, key=lambda c: c[0])
            kw["seg"], kw["pos"], kw["side"] = i, pos, side
            placed += tbs

    def _length(self, e):
        A, B = self.d.nodes[e["src"]], self.d.nodes[e["dst"]]
        return abs(A.cx - B.cx) + abs(A.cy - B.cy)

    def _port(self, nid, side, at):
        n = self.d.nodes[nid]
        p = n.port(side, at)
        out = {"t": (0, -1), "b": (0, 1), "l": (-1, 0), "r": (1, 0)}[side]
        return p, out

    def _route_one(self, e):
        (pa, da), (pb, db) = self._port(e["src"], e["s_side"], e["s_at"]), self._port(e["dst"], e["t_side"], e["t_at"])
        sa = (pa[0] + da[0] * STUB, pa[1] + da[1] * STUB)
        sb = (pb[0] + db[0] * STUB, pb[1] + db[1] * STUB)
        # snap stubs to the grid along their own axis
        if da[0]: sa = (self._px(self._gx(sa[0])), pa[1])
        else: sa = (pa[0], self._py(self._gy(sa[1])))
        if db[0]: sb = (self._px(self._gx(sb[0])), pb[1])
        else: sb = (pb[0], self._py(self._gy(sb[1])))
        start, goal = (self._gx(sa[0]), self._gy(sa[1])), (self._gx(sb[0]), self._gy(sb[1]))
        path = self._astar(start, goal, da, db)
        pts = [pa, sa]
        for (i, j) in path[1:-1]:
            pts.append((self._px(i), self._py(j)))
        pts += [sb, pb]
        pts = _orthogonalise(pts)
        pts = _simplify(pts)
        e["pts"] = pts
        self.mark_polyline(pts)

    def _astar(self, start, goal, d_start, d_goal):
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        h = lambda c: (abs(c[0] - goal[0]) + abs(c[1] - goal[1]))
        openq = [(h(start), 0, start, d_start)]
        best = {(start, d_start): 0}
        prev = {}
        end_state = None
        while openq:
            f, g, c, d = heapq.heappop(openq)
            if c == goal:
                # arriving against the goal's outward direction means entering straight
                end_state = (c, d)
                break
            if best.get((c, d), 1e18) < g:
                continue
            for nd in dirs:
                if nd == (-d[0], -d[1]):
                    continue
                nc = (c[0] + nd[0], c[1] + nd[1])
                if not (0 <= nc[0] < self.W and 0 <= nc[1] < self.H):
                    continue
                if nc in self.blocked and nc != goal:
                    continue
                cost = 1
                if nd != d:
                    cost += BEND
                axis = "h" if nd[1] == 0 else "v"
                used = self.occ.get(nc)
                if used:
                    cost += ALONG if axis in used else CROSS
                else:
                    for off in ((0, 1), (0, -1)) if axis == "h" else ((1, 0), (-1, 0)):
                        u = self.occ.get((nc[0] + off[0], nc[1] + off[1]))
                        if u and axis in u:
                            cost += NEAR
                if axis in self.hug.get(nc, ()):
                    cost += HUG
                if nc == goal and nd != (-d_goal[0], -d_goal[1]):
                    cost += BEND
                ng = g + cost
                key = (nc, nd)
                if ng < best.get(key, 1e18):
                    best[key] = ng
                    prev[key] = (c, d)
                    heapq.heappush(openq, (ng + h(nc), ng, nc, nd))
        if end_state is None:
            return [start, goal]
        out = [end_state[0]]
        s = end_state
        while s in prev:
            s = prev[s]
            out.append(s[0])
        return out[::-1]

    # ---- drawing and labels ----------------------------------------------------------
    def _draw(self, e):
        kw = dict(e["kw"])
        pts = e["pts"]
        src = (e["src"], e["s_side"], e["s_at"])
        dst = (e["dst"], e["t_side"], e["t_at"])
        self.d.assoc(src, dst, via=pts[1:-1], **kw)

    def _mult_box(self, end, nxt, text, side):
        ux, uy = nxt[0] - end[0], nxt[1] - end[1]
        L = math.hypot(ux, uy) or 1
        ux, uy = ux / L, uy / L
        w = text_width(text, MULT_SIZE)
        if abs(ux) > abs(uy):
            x = end[0] + ux * 7
            x0 = x if ux > 0 else x - w
            y = end[1] - 5 if side != "below" else end[1] + MULT_SIZE + 3
        else:
            x = end[0] + (5 if side != "left" else -5)
            x0 = x if side != "left" else x - w
            y = end[1] + uy * 8 + MULT_SIZE if uy > 0 else end[1] - 8
        return (x0 - 1, y - MULT_SIZE * 0.8 - 1, x0 + w + 1, y + 2)

    def _decide_mults(self, e):
        pts, kw = e["pts"], e["kw"]
        for key, end, nxt in (("msrc", pts[0], pts[1]), ("mdst", pts[-1], pts[-2])):
            text = kw.get(key)
            if not text:
                continue
            if key + "_side" not in kw:
                cands = (["right", "left"] if abs(nxt[0] - end[0]) < 0.5 else ["above", "below"])
                best = min(cands, key=lambda sd: self._busy(*self._mult_box(end, nxt, text, sd)))
                kw[key + "_side"] = best if best in ("left", "below") else None
            box = self._mult_box(end, nxt, text, kw.get(key + "_side"))
            self.label_boxes.append(box)
            if kw.get(key + "_side") is None:
                kw.pop(key + "_side", None)

    def _busy(self, x0, y0, x1, y1):
        n = 0
        for i in range(self._gx(x0), self._gx(x1) + 1):
            for j in range(self._gy(y0), self._gy(y1) + 1):
                if (i, j) in self.occ:
                    n += 1
        for b in self.label_boxes:
            if x0 < b[2] and x1 > b[0] and y0 < b[3] and y1 > b[1]:
                n += 8
        return n

    def _free_side(self, end, nxt):
        """Put a multiplicity on whichever side of its line is clearer."""
        if abs(nxt[0] - end[0]) < 0.5:          # vertical end
            d = 1 if nxt[1] > end[1] else -1
            y0, y1 = sorted((end[1] + d * 4, end[1] + d * 20))
            right = self._busy(end[0] + 4, y0, end[0] + 26, y1)
            left = self._busy(end[0] - 26, y0, end[0] - 4, y1)
            return "left" if left < right else None
        d = 1 if nxt[0] > end[0] else -1
        x0, x1 = sorted((end[0] + d * 5, end[0] + d * 28))
        above = self._busy(x0, end[1] - 15, x1, end[1] - 3)
        below = self._busy(x0, end[1] + 3, x1, end[1] + 15)
        return "below" if below < above else None

    def _label_box(self, a, b, pos, side, name, stereo):
        mx, my = a[0] + (b[0] - a[0]) * pos, a[1] + (b[1] - a[1]) * pos
        st = f"«{stereo}»" if stereo else ""
        w = max(text_width(name, LABEL_SIZE) + (14 if name else 0), text_width(st, STEREO_SIZE))
        hgt = (LABEL_SIZE + 2 if name else 0) + (STEREO_SIZE + 2 if st else 0)
        if abs(b[0] - a[0]) >= abs(b[1] - a[1]):
            if side == "below":
                return (mx - w / 2, my + 3, mx + w / 2, my + 3 + hgt + 2)
            return (mx - w / 2, my - 4 - hgt, mx + w / 2, my - 2)
        if side == "left":
            return (mx - 7 - w, my - hgt / 2, mx - 5, my + hgt / 2)
        return (mx + 5, my - hgt / 2, mx + 7 + w, my + hgt / 2)

    def _place_label(self, pts, name, stereo):
        if not name and not stereo:
            return 0, 0.5, None
        segs = list(zip(pts[:-1], pts[1:]))
        cands = []
        for i, (a, b) in enumerate(segs):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            horiz = abs(b[0] - a[0]) >= abs(b[1] - a[1])
            for pos in (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8, 0.12, 0.88):
                for side in (("above", "below") if horiz else ("right", "left")):
                    box = self._label_box(a, b, pos, side, name, stereo)
                    fits = (box[2] - box[0]) + 30 <= L if horiz else (box[3] - box[1]) + 26 <= L
                    score = self._collisions(box) * 100 + (0 if fits else 60) - L * 0.05
                    cands.append((score, i, pos, side, box))
        cands.sort(key=lambda c: c[0])
        score, i, pos, side, box = cands[0]
        self.label_boxes.append(box)
        return i, pos, (None if side in ("above", "right") else side)

    def _collisions(self, box):
        x0, y0, x1, y1 = box[0] - LBL_PAD, box[1] - LBL_PAD, box[2] + LBL_PAD, box[3] + LBL_PAD
        n_hits = 0
        for n in self.d.nodes.values():
            if x0 < n.x1 and x1 > n.x0 and y0 < n.y1 and y1 > n.y0:
                n_hits += 20
        for b in self.label_boxes:
            if x0 < b[2] and x1 > b[0] and y0 < b[3] and y1 > b[1]:
                n_hits += 2
        for i in range(self._gx(x0), self._gx(x1) + 1):
            for j in range(self._gy(y0), self._gy(y1) + 1):
                if (i, j) in self.occ:
                    n_hits += 0.6
        return n_hits


def _orthogonalise(pts):
    """Insert a corner wherever two consecutive points differ on both axes."""
    out = [pts[0]]
    for p in pts[1:]:
        q = out[-1]
        if abs(p[0] - q[0]) > 0.01 and abs(p[1] - q[1]) > 0.01:
            out.append((p[0], q[1]))
        out.append(p)
    return out


def _simplify(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) < 0.01 and abs(p[1] - out[-1][1]) < 0.01:
            continue
        out.append(p)
    changed = True
    while changed:
        changed = False
        for i in range(1, len(out) - 1):
            a, b, c = out[i - 1], out[i], out[i + 1]
            if (abs(a[0] - b[0]) < 0.01 and abs(b[0] - c[0]) < 0.01) or \
               (abs(a[1] - b[1]) < 0.01 and abs(b[1] - c[1]) < 0.01):
                del out[i]
                changed = True
                break
    return out
