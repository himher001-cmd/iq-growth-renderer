"""IQ Growth puzzle explainer renderer.

A puzzle job is a JSON plan written by Claude:
  {"id": "PZL-001", "kind": "puzzle", "title": "The Monty Hall puzzle",
   "beats": [{"say": "narration line", "pause": 0.6, "do": [actions...]}, ...]}

Each beat is one narration line. Its actions start when the line starts
(add "at": seconds to delay one). See PUZZLE_KIT.md for every action and item.
"""
import json, math, os, subprocess, sys, tempfile
import numpy as np
import cairocffi as cairo
import soundfile as sf

W, H, FPS = 1080, 1920, 30
BG = (0.039, 0.078, 0.157)
COLORS = {"white": (0.93, 0.94, 0.96), "dim": (0.55, 0.60, 0.70), "yellow": (1.0, 0.788, 0.235),
          "green": (0.18, 0.80, 0.443), "blue": (0.36, 0.55, 0.94), "red": (0.90, 0.28, 0.30),
          "pink": (0.95, 0.45, 0.65), "orange": (1.0, 0.6, 0.25)}
PANEL = (0.075, 0.13, 0.25)
SERIF, SANS = "Latin Modern Roman", "Poppins"
SLOTS = {"top": 640, "upper": 860, "mid": 1060, "lower": 1260, "bottom": 1440}
AREAS = {"full": (90, 990), "left": (90, 640), "right": (660, 990)}
TEXT_SIZES = {"s": 40, "m": 54, "l": 78, "xl": 110}
# base item size (width, height) at size "m"
ITEM_SIZE = {"door": (200, 330), "car": (200, 110), "goat": (190, 150), "coin": (150, 150), "die": (140, 140),
             "card": (130, 190), "person": (120, 190), "cup": (150, 170), "ball": (90, 90), "box": (190, 130),
             "number": (130, 130), "dot": (50, 50), "check": (100, 100), "cross": (100, 100), "blank": (120, 120),
             "gift": (160, 160), "key": (170, 90), "cake": (180, 150)}
SCALE = {"xs": 0.45, "s": 0.65, "m": 1.0, "l": 1.25}
FADE = 0.45


def col(name, default="white"):
    return COLORS.get(str(name or default).lower(), COLORS[default])


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


class Track:
    """A property that changes at given times, easing between values."""
    def __init__(self, v0):
        self.keys = [(-1e9, v0)]

    def set(self, t, v):
        self.keys.append((t, v)); self.keys.sort(key=lambda k: k[0])

    def at(self, t, dur=FADE):
        prev = self.keys[0][1]
        for kt, kv in self.keys[1:]:
            if t < kt: return prev
            p = ease((t - kt) / dur)
            if isinstance(kv, (int, float)) and isinstance(prev, (int, float)):
                prev = prev + (kv - prev) * p
            else:
                prev = kv if p >= 0.5 else prev
        return prev

    def raw(self, t):
        prev = self.keys[0][1]
        for kt, kv in self.keys[1:]:
            if t >= kt: prev = kv
        return prev


class El:
    def __init__(self, kind, **kw):
        self.kind = kind; self.__dict__.update(kw)
        self.alpha = Track(0.0); self.hl = Track(0.0); self.hlcol = Track("white"); self.open = Track(0.0)
        self.value = Track(kw.get("value")); self.strike = Track(0.0); self.mark = Track(None)
        self.dim = Track(1.0); self.over = Track(None); self.reveal = Track(kw.get("reveal"))


# ---------- drawing helpers ----------
def font(c, face=SERIF, size=48, italic=False, bold=False):
    c.select_font_face(face, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)


def text(c, s, x, y, size=48, color=(1, 1, 1), a=1.0, face=SERIF, italic=False, bold=False, align="c"):
    if a <= 0.003 or not s: return 0
    font(c, face, size, italic, bold)
    xb, yb, tw, th, xa, ya = c.text_extents(s)
    ox = {"c": -tw / 2 - xb, "l": -xb, "r": -tw - xb}[align]
    c.move_to(x + ox, y); c.set_source_rgba(*color, a); c.show_text(s)
    return tw


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def math_tokens(s):
    """'P(win) = 2/3' -> [('t','P(win) = '), ('f','2','3')]"""
    out, buf = [], ""
    for tok in s.split(" "):
        parts = tok.split("/")
        if len(parts) == 2 and parts[0] and parts[1] and len(parts[0]) <= 6 and len(parts[1]) <= 6 \
                and not parts[0].isalpha():
            if buf: out.append(("t", buf)); buf = ""
            out.append(("f", parts[0], parts[1])); buf = " "
        else:
            buf += tok + " "
    if buf.strip(): out.append(("t", buf.rstrip()))
    return out


def math_width(c, toks, size, italic):
    w = 0
    for tk in toks:
        if tk[0] == "t": font(c, SERIF, size, italic); w += c.text_extents(tk[1])[4]
        else:
            font(c, SERIF, size * 0.92); w += max(c.text_extents(tk[1])[2], c.text_extents(tk[2])[2]) + size * 0.3
    return w


def draw_math(c, s, x, y, size, color, a, italic=False, align="c"):
    toks = math_tokens(s)
    tw = math_width(c, toks, size, italic)
    cx = {"c": x - tw / 2, "l": x, "r": x - tw}[align]
    for tk in toks:
        if tk[0] == "t":
            font(c, SERIF, size, italic); c.move_to(cx, y + size * 0.33); c.set_source_rgba(*color, a)
            c.show_text(tk[1]); cx += c.text_extents(tk[1])[4]
        else:
            fs = size * 0.92; font(c, SERIF, fs)
            fw = max(c.text_extents(tk[1])[2], c.text_extents(tk[2])[2]) + size * 0.3
            m = cx + fw / 2
            text(c, tk[1], m, y - size * 0.15, fs, color, a)
            c.set_source_rgba(*color, a); c.set_line_width(size * 0.045)
            c.move_to(cx + size * 0.08, y + size * 0.05); c.line_to(cx + fw - size * 0.08, y + size * 0.05); c.stroke()
            text(c, tk[2], m, y + size * 0.95, fs, color, a)
            cx += fw
    return tw


# ---------- kit items ----------
def draw_car(c, x, y, w, color, a):
    s = w / 2.1
    c.save(); c.new_path(); c.translate(x, y); c.scale(s, s)
    c.set_line_width(0.06); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(-1.0, 0.25); c.line_to(-1.0, -0.05); c.line_to(-0.75, -0.12); c.line_to(-0.45, -0.45)
    c.line_to(0.35, -0.45); c.line_to(0.65, -0.12); c.line_to(1.0, -0.05); c.line_to(1.0, 0.25); c.close_path()
    c.set_source_rgba(*color, a * 0.18); c.fill_preserve(); c.set_source_rgba(*color, a); c.stroke()
    c.move_to(-0.38, -0.38); c.line_to(-0.05, -0.38); c.line_to(-0.05, -0.12); c.line_to(-0.62, -0.12); c.close_path(); c.stroke()
    c.move_to(0.05, -0.38); c.line_to(0.3, -0.38); c.line_to(0.55, -0.12); c.line_to(0.05, -0.12); c.close_path(); c.stroke()
    for wx in (-0.55, 0.55):
        c.new_sub_path(); c.arc(wx, 0.28, 0.2, 0, 2 * math.pi); c.set_source_rgba(*BG, a); c.fill_preserve()
        c.set_source_rgba(*color, a); c.stroke()
    c.restore()


def draw_goat(c, x, y, w, color, a):
    s = w / 1.8
    c.save(); c.new_path(); c.translate(x - 0.1 * s, y); c.scale(s, s)
    c.set_line_width(0.06); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.save(); c.translate(-0.1, 0); c.scale(0.6, 0.32); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*color, a * 0.15); c.fill_preserve(); c.set_source_rgba(*color, a); c.stroke()
    for lx in (-0.5, -0.25, 0.1, 0.32):
        c.move_to(lx, 0.25); c.line_to(lx, 0.62); c.stroke()
    c.move_to(0.42, -0.12); c.line_to(0.62, -0.42); c.stroke()
    c.save(); c.translate(0.72, -0.48); c.rotate(0.5); c.scale(0.22, 0.15); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*color, a * 0.15); c.fill_preserve(); c.set_source_rgba(*color, a); c.stroke()
    c.move_to(0.62, -0.6); c.curve_to(0.55, -0.85, 0.4, -0.9, 0.35, -0.82); c.stroke()
    c.move_to(0.82, -0.36); c.line_to(0.84, -0.22); c.stroke()
    c.move_to(-0.7, -0.08); c.line_to(-0.85, -0.25); c.stroke()
    c.restore()


def draw_person(c, x, y, w, h, color, a):
    c.new_path(); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    r = w * 0.22
    c.arc(x, y - h * 0.28, r, 0, 2 * math.pi); c.set_source_rgba(*color, a * 0.18); c.fill_preserve()
    c.set_source_rgba(*color, a); c.stroke()
    c.new_path(); c.move_to(x - w * 0.42, y + h * 0.42)
    c.curve_to(x - w * 0.42, y - h * 0.02, x + w * 0.42, y - h * 0.02, x + w * 0.42, y + h * 0.42); c.close_path()
    c.set_source_rgba(*color, a * 0.18); c.fill_preserve(); c.set_source_rgba(*color, a); c.stroke()


def draw_gift(c, x, y, w, color, a):
    s = w * 0.42; c.new_path(); c.set_line_width(4)
    rrect(c, x - s, y - s * 0.6, 2 * s, s * 1.5, 8); c.set_source_rgba(*color, a * 0.18); c.fill_preserve()
    c.set_source_rgba(*color, a); c.stroke()
    c.move_to(x, y - s * 0.6); c.line_to(x, y + s * 0.9); c.stroke()
    c.move_to(x, y - s * 0.6); c.curve_to(x - s * 0.8, y - s * 1.4, x - s * 0.9, y - s * 0.5, x, y - s * 0.6)
    c.curve_to(x + s * 0.9, y - s * 0.5, x + s * 0.8, y - s * 1.4, x, y - s * 0.6); c.stroke()


def draw_key(c, x, y, w, color, a):
    c.new_path(); c.set_line_width(5); c.set_source_rgba(*color, a)
    c.arc(x - w * 0.3, y, w * 0.18, 0, 2 * math.pi); c.stroke()
    c.move_to(x - w * 0.12, y); c.line_to(x + w * 0.45, y); c.line_to(x + w * 0.45, y + w * 0.12)
    c.move_to(x + w * 0.3, y); c.line_to(x + w * 0.3, y + w * 0.1); c.stroke()


def draw_cake(c, x, y, w, color, a):
    s = w * 0.45; c.new_path(); c.set_line_width(4)
    rrect(c, x - s, y - s * 0.2, 2 * s, s * 0.9, 8); c.set_source_rgba(*color, a * 0.18); c.fill_preserve()
    c.set_source_rgba(*color, a); c.stroke()
    c.move_to(x, y - s * 0.2); c.line_to(x, y - s * 0.6); c.stroke()
    c.new_path(); c.arc(x, y - s * 0.72, s * 0.09, 0, 2 * math.pi); c.set_source_rgba(*COLORS["orange"], a); c.fill()


def draw_content(c, kind, value, x, y, w, color, a):
    """Small things that can sit on their own or behind a door / under a cup."""
    if kind == "car": draw_car(c, x, y, w, color or COLORS["yellow"], a)
    elif kind == "goat": draw_goat(c, x, y, w, color or COLORS["white"], a)
    elif kind == "gift": draw_gift(c, x, y, w, color or COLORS["yellow"], a)
    elif kind == "key": draw_key(c, x, y, w, color or COLORS["yellow"], a)
    elif kind == "cake": draw_cake(c, x, y, w, color or COLORS["pink"], a)
    elif kind == "ball":
        c.new_path(); c.arc(x, y, w * 0.4, 0, 2 * math.pi); c.set_source_rgba(*(color or COLORS["yellow"]), a); c.fill()
    elif kind == "empty": text(c, "empty", x, y + 12, w * 0.22, COLORS["dim"], a, italic=True)
    elif kind:  # any other word is written as text
        text(c, str(kind if value is None else value), x, y + 14, w * 0.3, color or COLORS["white"], a)


def draw_item(c, e, t, A):
    a = A * e.alpha.at(t) * e.dim.at(t)
    if a <= 0.003: return
    x, y, w, h = e.x, e.y, e.w, e.h
    hl = e.hl.at(t); hc = col(e.hlcol.raw(t))
    ccol = col(e.color) if getattr(e, "color", None) else None
    val = e.value.at(t)
    k = e.kind
    if k == "door":
        left, top = x - w / 2, y - h / 2
        rrect(c, left, top, w, h, 12); c.set_source_rgba(0.02, 0.04, 0.09, a); c.fill()
        op = e.open.at(t, 0.7); rv = e.reveal.raw(t)
        if rv and op > 0.05: draw_content(c, rv, None, x, y + h * 0.12, w * 0.8, None, a * ease((op - 0.2) / 0.6))
        pw = w * (1 - 0.85 * op)
        if pw > 2:
            rrect(c, left, top, pw, h, 12); c.set_source_rgba(*PANEL, a); c.fill_preserve()
            c.set_source_rgba(*COLORS["white"], a * 0.9); c.set_line_width(3); c.stroke()
            if op < 0.6:
                c.set_source_rgba(*COLORS["white"], a * 0.22); c.set_line_width(2)
                rrect(c, left + pw * 0.14, top + h * 0.08, pw * 0.72, h * 0.36, 7); c.stroke()
                rrect(c, left + pw * 0.14, top + h * 0.52, pw * 0.72, h * 0.4, 7); c.stroke()
                c.new_path(); c.arc(left + pw * 0.86, y, max(4, w * 0.03), 0, 2 * math.pi)
                c.set_source_rgba(*COLORS["yellow"], a * 0.9); c.fill()
        if getattr(e, "label", None): text(c, str(e.label), x, top - 24, max(30, w * 0.24), COLORS["white"], a * 0.85)
    elif k == "cup":
        op = e.open.at(t, 0.7); rv = e.reveal.raw(t)
        if rv and op > 0.05: draw_content(c, rv, None, x, y + h * 0.3, w * 0.6, None, a * op)
        lift = op * h * 0.55
        c.new_path(); c.move_to(x - w * 0.3, y - h * 0.45 - lift); c.line_to(x + w * 0.3, y - h * 0.45 - lift)
        c.line_to(x + w * 0.45, y + h * 0.45 - lift); c.line_to(x - w * 0.45, y + h * 0.45 - lift); c.close_path()
        c.set_source_rgba(*PANEL, a); c.fill_preserve(); c.set_source_rgba(*(ccol or COLORS["white"]), a); c.set_line_width(3); c.stroke()
        if getattr(e, "label", None): text(c, str(e.label), x, y - h * 0.5 - 24 - lift, 36, COLORS["white"], a * 0.85)
    elif k == "coin":
        flip = val in ("T", "tails", "Tails")
        sx = abs(math.cos(math.pi * e.open.at(t, 0.5))) if hasattr(e, "open") else 1
        c.save(); c.translate(x, y); c.scale(max(sx, 0.05), 1)
        c.new_path(); c.arc(0, 0, w * 0.45, 0, 2 * math.pi)
        cc = ccol or (COLORS["blue"] if flip else COLORS["yellow"])
        c.set_source_rgba(*cc, a * 0.2); c.fill_preserve(); c.set_source_rgba(*cc, a); c.set_line_width(4); c.stroke()
        text(c, "T" if flip else "H", 0, w * 0.13, w * 0.38, cc, a, face=SERIF)
        c.restore()
    elif k == "die":
        rrect(c, x - w / 2, y - h / 2, w, h, 16); c.set_source_rgba(*PANEL, a); c.fill_preserve()
        c.set_source_rgba(*(ccol or COLORS["white"]), a); c.set_line_width(3); c.stroke()
        n = int(val or 1); pts = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)],
                                 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
                                 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}.get(n, [(0, 0)])
        for px, py in pts:
            c.new_path(); c.arc(x + px * w * 0.25, y + py * h * 0.25, w * 0.07, 0, 2 * math.pi)
            c.set_source_rgba(*(ccol or COLORS["white"]), a); c.fill()
    elif k == "card":
        op = e.open.at(t, 0.5); faceup = op > 0.5 or getattr(e, "faceup", True)
        sx = abs(math.cos(math.pi * op)) if op > 0 else 1
        c.save(); c.translate(x, y); c.scale(max(sx, 0.05), 1)
        rrect(c, -w / 2, -h / 2, w, h, 12)
        if faceup and val is not None:
            c.set_source_rgba(0.95, 0.95, 0.97, a); c.fill_preserve(); c.set_source_rgba(*COLORS["white"], a); c.set_line_width(3); c.stroke()
            text(c, str(val), 0, h * 0.12, w * 0.42, ccol or (0.08, 0.1, 0.18), a)
        else:
            c.set_source_rgba(*PANEL, a); c.fill_preserve(); c.set_source_rgba(*COLORS["white"], a); c.set_line_width(3); c.stroke()
            text(c, "?", 0, h * 0.12, w * 0.4, COLORS["dim"], a)
        c.restore()
    elif k == "person":
        draw_person(c, x, y, w, h, ccol or COLORS["white"], a)
    elif k == "box":
        rrect(c, x - w / 2, y - h / 2, w, h, 14); c.set_source_rgba(*(ccol or COLORS["white"]), a * 0.1); c.fill_preserve()
        c.set_source_rgba(*(ccol or COLORS["white"]), a); c.set_line_width(3); c.stroke()
        draw_math(c, str(val or ""), x, y - 6, min(h * 0.38, w * 0.3), ccol or COLORS["white"], a)
    elif k == "number":
        c.new_path(); c.arc(x, y, w * 0.45, 0, 2 * math.pi); c.set_source_rgba(*(ccol or COLORS["white"]), a); c.set_line_width(3); c.stroke()
        text(c, str(val or ""), x, y + w * 0.14, w * 0.4, ccol or COLORS["white"], a)
    elif k == "dot":
        c.new_path(); c.arc(x, y, w * 0.4, 0, 2 * math.pi); c.set_source_rgba(*(ccol or COLORS["white"]), a); c.fill()
    elif k in ("check", "cross"):
        mark_draw(c, k, x, y, w, a)
    elif k != "blank":
        draw_content(c, k, val, x, y, w, ccol, a)
    if k not in ("door", "cup", "person") and getattr(e, "label", None):
        text(c, str(e.label), x, y - h / 2 - 22, 34, COLORS["white"], a * 0.85)
    if getattr(e, "sub", None):
        text(c, str(e.sub), x, y + h / 2 + 48, 36, COLORS["dim"], a, italic=True)
    if hl > 0.01:
        rrect(c, x - w / 2 - 10, y - h / 2 - 10, w + 20, h + 20, 18)
        c.set_source_rgba(*hc, a * hl * 0.22); c.set_line_width(14); c.stroke_preserve()
        c.set_source_rgba(*hc, a * hl); c.set_line_width(4); c.stroke()
    m = e.mark.raw(t)
    if m:
        ma = a * e.mark.at(t) if False else a * ease((t - e.mark.keys[-1][0]) / 0.35)
        mark_draw(c, m, x + w * 0.38, y - h * 0.38, min(w, h) * 0.42, ma)


def mark_draw(c, kind, x, y, s, a):
    c.new_path(); c.set_line_width(max(4, s * 0.1)); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == "check":
        c.set_source_rgba(*COLORS["green"], a)
        c.move_to(x - s * 0.35, y); c.line_to(x - s * 0.08, y + s * 0.28); c.line_to(x + s * 0.4, y - s * 0.3)
    else:
        c.set_source_rgba(*COLORS["red"], a)
        c.move_to(x - s * 0.3, y - s * 0.3); c.line_to(x + s * 0.3, y + s * 0.3)
        c.move_to(x + s * 0.3, y - s * 0.3); c.line_to(x - s * 0.3, y + s * 0.3)
    c.stroke()


# ---------- the scene ----------
class Scene:
    def __init__(self, plan, voice_durs):
        self.plan = plan; self.els = {}; self.order = []; self.groups = {}
        self.sounds = []; self.follow = []; self.clears = []
        beats = plan["beats"]
        self.L, t = [], 0.6
        for b, d in zip(beats, voice_durs):
            self.L.append(t); t += d + float(b.get("pause", 0.6))
        self.durs = voice_durs
        self.end = t + 0.5
        for i, b in enumerate(beats):
            for j, act in enumerate(b.get("do", [])):
                at = self.L[i] + float(act.get("at", 0.3 + 0.35 * j))
                try: self.apply(act, at, i)
                except Exception as ex: print(f"skipped action in beat {i + 1}: {act} ({ex})", file=sys.stderr)

    def add(self, eid, el, at):
        if eid in self.els:  # re-used id: fade the old one out and keep drawing it until then
            old = self.els.pop(eid); old.alpha.set(at, 0.0)
            self.retired = getattr(self, "retired", 0) + 1; rid = f"{eid}#{self.retired}"
            self.els[rid] = old; self.order[self.order.index(eid)] = rid
            for g, members in self.groups.items():
                self.groups[g] = [rid if m == eid else m for m in members]
        self.els[eid] = el; self.order.append(eid); el.alpha.set(at, 1.0)

    def ids(self, ref):
        if ref in self.groups: return self.groups[ref]
        return [ref] if ref in self.els else []

    def layout_row(self, items, slot, area, size):
        x0, x1 = AREAS.get(area, AREAS["full"]); n = len(items)
        sc = SCALE.get(size, 1.0)
        dims = [ITEM_SIZE.get(it.get("type", "blank"), (120, 120)) for it in items]
        total = sum(d[0] for d in dims) * sc; gap = 40 * sc
        avail = x1 - x0
        if total + gap * (n - 1) > avail:
            sc *= avail / (total + gap * (n - 1)); gap = 40 * sc
            total = sum(d[0] for d in dims) * sc
        x = (x0 + x1) / 2 - (total + gap * (n - 1)) / 2
        y = SLOTS.get(slot, SLOTS["mid"]) if isinstance(slot, str) else float(slot)
        out = []
        for d in dims:
            w, h = d[0] * sc, d[1] * sc
            out.append((x + w / 2, y, w, h)); x += w + gap
        return out

    def anchor(self, ref):
        e = self.els[ref]
        return e.x, e.y, getattr(e, "w", 100), getattr(e, "h", 60)

    def apply(self, a, at, beat):
        if "row" in a:
            gid = a["row"]; items = a["items"]
            pos = self.layout_row(items, a.get("slot", "top"), a.get("area", "full"), a.get("size", "m"))
            ids = []
            for k, (it, (x, y, w, h)) in enumerate(zip(items, pos)):
                eid = f"{gid}.{k}"
                el = El(it.get("type", "blank"), x=x, y=y, w=w, h=h, label=it.get("label"), sub=it.get("sub"),
                        value=it.get("value"), reveal=it.get("hidden"), color=it.get("color"),
                        faceup=it.get("faceup", True))
                self.add(eid, el, at + 0.12 * k); ids.append(eid)
            self.groups[gid] = ids
        elif "text" in a or "math" in a:
            eid = a.get("text") or a.get("math"); val = str(a.get("value", ""))
            size = TEXT_SIZES.get(a.get("size", "m"), 54)
            x, y = self.place(a, size)
            el = El("math" if "math" in a else "text", x=x, y=y, w=600, h=size, value=val, size=size,
                    color=a.get("color", "white"), italic=a.get("italic", "text" in a), align=a.get("align", "c"),
                    boxed=a.get("boxed", False))
            self.add(eid, el, at)
        elif "highlight" in a:
            for eid in self.ids(a["highlight"]):
                self.els[eid].hlcol.set(at, a.get("color", "yellow")); self.els[eid].hl.set(at, 1.0)
            self.sounds.append(("blip", at, 660))
        elif "unhighlight" in a:
            for eid in self.ids(a["unhighlight"]): self.els[eid].hl.set(at, 0.0)
        elif "open" in a:
            for eid in self.ids(a["open"]):
                e = self.els[eid]
                if "reveal" in a: e.reveal.set(at, a["reveal"])
                e.open.set(at, 1.0)
            self.sounds.append(("whoosh", at, 0))
        elif "close" in a:
            for eid in self.ids(a["close"]): self.els[eid].open.set(at, 0.0)
        elif "flip" in a:
            for eid in self.ids(a["flip"]):
                e = self.els[eid]
                e.open.set(at, e.open.raw(at) + 1.0)
                if "to" in a: e.value.set(at + 0.25, a["to"])
            self.sounds.append(("blip", at, 520))
        elif "set" in a:
            for eid in self.ids(a["set"]): self.els[eid].value.set(at, a.get("value"))
        elif "strike" in a:
            for eid in self.ids(a["strike"]): self.els[eid].strike.set(at, 1.0)
            self.sounds.append(("blip", at, 330))
        elif "mark" in a:
            kind = a.get("as", "check")
            for eid in self.ids(a["mark"]): self.els[eid].mark.set(at, kind)
            self.sounds.append(("ding" if kind == "check" else "blip", at, 988 if kind == "check" else 330))
        elif "dim" in a:
            for eid in self.ids(a["dim"]): self.els[eid].dim.set(at, 0.3)
        elif "undim" in a:
            for eid in self.ids(a["undim"]): self.els[eid].dim.set(at, 1.0)
        elif "hide" in a:
            for eid in self.ids(a["hide"]): self.els[eid].alpha.set(at, 0.0)
        elif "clear" in a:
            for e in self.els.values(): e.alpha.set(at, 0.0)
        elif "arrow" in a:
            el = El("arrow", src=a["from"], dst=a["to"], label=a.get("label"), color=a.get("color", "blue"), x=0, y=0)
            self.add(a["arrow"], el, at)
        elif "bracket" in a:
            el = El("bracket", label=a.get("label"), color=a.get("color", "blue"), x=0, y=0, below=a.get("below", True))
            el.over = Track(list(a["over"])); self.add(a["bracket"], el, at)
        elif "move" in a:
            e = self.els[a["move"]]; e.over.set(at, list(a["over"]))
        elif "follow" in a:
            self.follow.append((self.L[beat] - 0.15, self.L[beat] + self.durs[beat] + 0.35))
        elif "sound" in a:
            self.sounds.append((a["sound"], at, 880))

    def place(self, a, size):
        if "under" in a or "above" in a:
            ref = a.get("under") or a.get("above"); x, y, w, h = self.anchor(ref)
            return x, (y + h / 2 + 30 + size * 0.7) if "under" in a else (y - h / 2 - 30 - size * 0.2)
        y = SLOTS.get(a.get("slot", "mid"), SLOTS["mid"]) if isinstance(a.get("slot", "mid"), str) else float(a["slot"])
        xs = {"left": 300, "center": 540, "right": 780, "far-left": 200, "far-right": 880}
        x = a.get("x", "center"); x = xs.get(x, 540) if isinstance(x, str) else float(x)
        return x, y

    def item_box(self, ref, t):
        e = self.els.get(ref)
        if not e: return None
        return e.x, e.y, e.w, e.h

    def stage_alpha(self, t):
        a = 1.0
        for s, e in self.follow:
            if s - 0.3 <= t <= e + 0.3: a = min(a, 1 - min(ease((t - s) / 0.3), 1 - ease((t - e) / 0.3)))
        return a

    def follow_alpha(self, t):
        return 1 - self.stage_alpha(t) if self.follow else 0

    def draw(self, c, t):
        c.set_source_rgb(*BG); c.paint()
        text(c, self.plan.get("title", ""), W / 2, 230, 44, COLORS["dim"], 0.9, italic=True)
        A = self.stage_alpha(t)
        for eid in self.order:
            e = self.els[eid]
            if e.alpha.at(t) <= 0.003: continue
            if e.kind in ("text", "math"): self.draw_text(c, e, t, A)
            elif e.kind == "arrow": self.draw_arrow(c, e, t, A)
            elif e.kind == "bracket": self.draw_bracket(c, e, t, A)
            else: draw_item(c, e, t, A)
            self.draw_strike(c, e, t, A)
        fa = self.follow_alpha(t)
        if fa > 0: draw_follow(c, fa)
        self.caption(c, t)

    def draw_text(self, c, e, t, A):
        a = A * e.alpha.at(t) * e.dim.at(t); color = col(e.color)
        if e.kind == "math":
            tw = draw_math(c, str(e.value.raw(t)), e.x, e.y, e.size, color, a, align=e.align)
        else:
            font(c, SERIF, e.size, e.italic); tw = text(c, str(e.value.raw(t)), e.x, e.y + e.size * 0.33, e.size, color, a,
                                                       italic=e.italic, align=e.align)
        e.w = tw
        if getattr(e, "boxed", False):
            pad = e.size * 0.45
            rrect(c, e.x - tw / 2 - pad, e.y - e.size * 0.9, tw + 2 * pad, e.size * 2.1, 16)
            c.set_source_rgba(*color, a); c.set_line_width(4); c.stroke()

    def draw_strike(self, c, e, t, A):
        s = e.strike.at(t, 0.4)
        if s <= 0.01: return
        a = A * e.alpha.at(t)
        if e.kind in ("text", "math"):
            w = max(e.w, 60) + 30; x0, y0 = e.x - w / 2, e.y + e.size * 0.55; x1, y1 = e.x + w / 2, e.y - e.size * 0.6
            if e.align == "l": x0, x1 = e.x - 15, e.x + w - 15
        else:
            x0, y0, x1, y1 = e.x - e.w / 2, e.y + e.h / 2, e.x + e.w / 2, e.y - e.h / 2
        c.new_path(); c.set_source_rgba(*COLORS["red"], a); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, y0); c.line_to(x0 + (x1 - x0) * s, y0 + (y1 - y0) * s); c.stroke()

    def draw_arrow(self, c, e, t, A):
        p = e.alpha.at(t, 0.7); a = A * min(1, p * 1.5)
        b0, b1 = self.item_box(e.src, t), self.item_box(e.dst, t)
        if not b0 or not b1: return
        color = col(e.color)
        x0, y0 = b0[0], b0[1] + b0[3] / 2 + 40; x1, y1 = b1[0], b1[1] + b1[3] / 2 + 40
        dip = 60 + abs(x1 - x0) * 0.25
        c.new_path(); c.set_source_rgba(*color, a); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        steps = 40
        for i in range(int(steps * p) + 1):
            u = i / steps
            bx = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * x0 + 3 * (1 - u) * u ** 2 * x1 + u ** 3 * x1
            by = (1 - u) ** 3 * y0 + 3 * (1 - u) ** 2 * u * (y0 + dip) + 3 * (1 - u) * u ** 2 * (y1 + dip) + u ** 3 * y1
            (c.move_to if i == 0 else c.line_to)(bx, by)
        c.stroke()
        if p > 0.95:
            c.move_to(x1 - 14, y1 + 22); c.line_to(x1, y1); c.line_to(x1 + 14, y1 + 22); c.stroke()
        if e.label: text(c, e.label, (x0 + x1) / 2, max(y0, y1) + dip + 60, 48, color, a, italic=True)

    def draw_bracket(self, c, e, t, A):
        a = A * e.alpha.at(t); color = col(e.color)
        refs_now = e.over.raw(t)
        boxes = lambda refs: [self.item_box(r, t) for r in refs if self.item_box(r, t)]
        def span(refs):
            if not refs: return None
            bs = boxes(refs)
            if not bs: return None
            return min(b[0] - b[2] / 2 for b in bs), max(b[0] + b[2] / 2 for b in bs), max(b[1] + b[3] / 2 for b in bs), \
                min(b[1] - b[3] / 2 for b in bs)
        cur = span(refs_now)
        if not cur: return
        # ease from the previous span after a move
        keys = e.over.keys
        for i in range(len(keys) - 1, 0, -1):
            if keys[i][0] <= t:
                old = span(keys[i - 1][1]); p = ease((t - keys[i][0]) / 0.7)
                if old: cur = tuple(o + (n - o) * p for o, n in zip(old, cur))
                break
        x0, x1, ybot, ytop = cur
        y = ybot + 28 if e.below else ytop - 28; d = 1 if e.below else -1
        m = (x0 + x1) / 2
        c.new_path(); c.set_source_rgba(*color, a); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, y); c.line_to(x0, y + 18 * d); c.line_to(m - 16, y + 18 * d); c.line_to(m, y + 36 * d)
        c.line_to(m + 16, y + 18 * d); c.line_to(x1, y + 18 * d); c.line_to(x1, y); c.stroke()
        if e.label: draw_math(c, e.label, m, y + (110 if e.below else -90) * 1, 72, color, a)

    def caption(self, c, t):
        beats = self.plan["beats"]
        for i, b in enumerate(beats):
            s = self.L[i]; e = s + self.durs[i] + float(b.get("pause", 0.6)) * 0.85
            if s - 0.1 <= t <= e + 0.25:
                a = min(ease((t - s + 0.1) / 0.25), 1 - ease((t - e) / 0.25))
                words = b["say"].split(); rows, cur = [], ""
                font(c, SERIF, 46)
                for w_ in words:
                    trial = (cur + " " + w_).strip()
                    if c.text_extents(trial)[2] > 860: rows.append(cur); cur = w_
                    else: cur = trial
                rows.append(cur)
                for k, r in enumerate(rows[:3]):
                    text(c, r, W / 2, 1640 + k * 60, 46, COLORS["white"], a * 0.9)


def draw_follow(c, a):
    s = 300 * (0.9 + 0.1 * a); x, y = W / 2, 760
    c.save(); c.translate(x - s / 2, y - s / 2); c.scale(s / 200, s / 200)
    c.new_path(); c.arc(100, 100, 100, 0, 2 * math.pi); c.set_source_rgba(0.043, 0.118, 0.247, a); c.fill()
    c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.new_path(); c.arc(100, 100, 66, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.16 * a); c.stroke()
    c.new_path(); c.arc(100, 100, 66, -math.pi / 2, math.atan2(-33, -57.2) + 2 * math.pi)
    c.set_source_rgba(*COLORS["yellow"], a); c.stroke()
    c.new_path(); c.arc(42.8, 67, 10, 0, 2 * math.pi); c.set_source_rgba(*COLORS["green"], a); c.fill()
    font(c, SANS, 58, bold=True); xb, yb, tw, th, _, _ = c.text_extents("IQ")
    c.move_to(100 - tw / 2 - xb, 121); c.set_source_rgba(1, 1, 1, a); c.show_text("IQ")
    c.restore()
    text(c, "IQ Growth", W / 2, 1010, 64, COLORS["white"], a, face=SANS, bold=True)
    text(c, "follow for more puzzles", W / 2, 1090, 46, COLORS["yellow"], a, italic=True)


def make_audio(scene, wavs, out_wav, sr=44100):
    n = int(scene.end * sr) + sr; out = np.zeros(n, np.float32)
    for i, w in enumerate(wavs):
        a, r = sf.read(w, dtype="float32")
        if a.ndim > 1: a = a.mean(axis=1)
        s = int(scene.L[i] * sr); out[s:s + len(a)] += a[: max(0, n - s)] * 0.95
    tt = np.arange(n) / sr; pad = np.zeros(n, np.float32)
    for f in (110.0, 164.81, 220.0, 277.18):
        pad += np.sin(2 * np.pi * f * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * tt + f))
    out += pad * 0.012 * np.minimum(1, tt / 2) * np.minimum(1, (scene.end - tt).clip(0) / 2)
    for kind, at, f in scene.sounds:
        s = int(at * sr)
        if s >= n: continue
        if kind == "whoosh":
            m = int(0.6 * sr); rng = np.random.default_rng(s)
            nz = np.convolve(rng.standard_normal(m).astype(np.float32), np.ones(60) / 60, "same")
            seg = nz * np.sin(np.linspace(0, np.pi, m)) ** 2 * 0.08; out[s:s + m] += seg[: n - s]
        else:
            for k, ff in enumerate([f] if kind != "ding" else [f, f * 4 / 3]):
                ss = s + int(k * 0.13 * sr); kk = np.arange(int(0.3 * sr)) / sr
                seg = (np.sin(2 * np.pi * ff * kk) * np.exp(-kk * 13) * 0.1).astype(np.float32)
                out[ss:ss + len(seg)] += seg[: max(0, n - ss)]
    sf.write(out_wav, np.clip(out[: int(scene.end * sr)], -1, 1), sr)


def render(plan, wavs, durs, out, work):
    scene = Scene(plan, durs)
    audio = os.path.join(work, "audio.wav"); make_audio(scene, wavs, audio)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for f in range(int(scene.end * FPS)):
        scene.draw(c, f / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError("ffmpeg failed")
    return scene.end


def stills(plan, durs, times, prefix):
    scene = Scene(plan, durs)
    for t in times:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
        scene.draw(c, t); surf.write_to_png(f"{prefix}{t:05.1f}.png")
    return scene
