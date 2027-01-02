"""IQ Growth puzzle explainer renderer.

A puzzle job is a JSON plan written by Claude:
  {"id": "PZL-001", "kind": "puzzle", "title": "The Monty Hall puzzle",
   "beats": [{"say": "narration line", "pause": 0.6, "do": [actions...]}, ...]}

Each beat is one narration line. Its actions start when the line starts
(add "at": seconds to delay one). See PUZZLE_KIT.md for every action and item.
"""
import json, math, os, random, subprocess, sys, tempfile
import numpy as np
import cairocffi as cairo
import soundfile as sf
import worlds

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
             "gift": (160, 160), "key": (170, 90), "cake": (180, 150),
             "egg": (90, 120), "bat": (90, 260), "tag": (210, 110), "machine": (150, 150), "earth": (420, 420), "lake": (420, 420)}
import people  # noqa: E402,F401  (adds the acting people to worlds.PROPS)
ITEM_SIZE.update({k: v[:2] for k, v in worlds.PROPS.items()})
SCALE = {"xs": 0.45, "s": 0.65, "m": 1.0, "l": 1.25}
FADE = 0.45


def col(name, default="white"):
    return COLORS.get(str(name or default).lower(), COLORS[default])


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


class Track:
    """A property that changes at given times, easing between values."""
    def __init__(self, v0):
        self.keys = [(-1e9, v0)]; self.snaps = set()

    def set(self, t, v, snap=False):
        if snap: self.snaps.add(t)
        self.keys.append((t, v)); self.keys.sort(key=lambda k: k[0])

    def at(self, t, dur=FADE):
        prev = self.keys[0][1]
        for kt, kv in self.keys[1:]:
            if t < kt: return prev
            p = 1.0 if kt in self.snaps else ease((t - kt) / dur)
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
    room = 2 * min(x, W - x) - 100 if align == "c" else (W - x if align == "l" else x) - 50
    if tw > room > 60: font(c, face, size * room / tw, italic, bold); xb, yb, tw, th, xa, ya = c.text_extents(s)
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
    room = 2 * min(x, W - x) - 170 if align == "c" else (W - x if align == "l" else x) - 85   # stay clear of the edges
    if tw > room > 60: size *= room / tw; tw = math_width(c, toks, size, italic)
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
    if k in worlds.PROPS:
        c.save(); worlds.PROPS[k][2](c, x, y, w, h, a, t, val, ccol, e); c.restore(); c.new_path()
    elif k == "door":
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
    elif k == "egg": draw_egg(c, x, y, w * 0.95, a, color=ccol)
    elif k == "bat": draw_bat(c, x, y, h, ccol or COLORS["orange"], a)
    elif k == "machine": draw_machine(c, x, y, w, ccol or COLORS["white"], a, t)
    elif k == "earth": draw_earth(c, x, y, w, a, float(val or 0))
    elif k == "lake": draw_lake(c, x, y, w, a, float(val or 0))
    elif k == "tag":
        cc = ccol or COLORS["yellow"]; c.new_path(); c.move_to(x - w / 2, y); c.line_to(x - w * 0.36, y - h / 2)
        c.line_to(x + w / 2, y - h / 2); c.line_to(x + w / 2, y + h / 2); c.line_to(x - w * 0.36, y + h / 2); c.close_path()
        c.set_source_rgba(*cc, a * 0.15); c.fill_preserve(); c.set_source_rgba(*cc, a); c.set_line_width(4); c.stroke()
        c.new_path(); c.arc(x - w * 0.34, y, 6, 0, 2 * math.pi); c.stroke()
        text(c, str(val or "?"), x + w * 0.07, y + h * 0.17, h * 0.48, cc, a)
    elif k != "blank":
        draw_content(c, k, val, x, y, w, ccol, a)
    if k in worlds.PROPS and getattr(e, "label", None): sticker(c, str(e.label), x, y - h / 2 - 34, 40, COLORS["white"], a)
    elif k not in ("door", "cup", "person") and getattr(e, "label", None):
        text(c, str(e.label), x, y - h / 2 - 22, 34, COLORS["white"], a * 0.85)
    if k in worlds.PROPS and getattr(e, "sub", None): sticker(c, str(e.sub), x, y + h / 2 + 34, 36, COLORS["white"], a)
    elif getattr(e, "sub", None):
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


# ---------- bigger pieces and the Challenge look ----------
INK = (0.015, 0.03, 0.075)


def pop(x):
    """0 to 1 with a small overshoot."""
    x = max(0.0, min(1.0, x)); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def sticker(c, s, x, y, size, color, a=1.0, scale=1.0, face=SANS):
    """Bold word with a dark outline, centred on x, y. Shrinks to stay on screen."""
    if a <= 0.003 or not s: return 0
    font(c, face, size, bold=True); tw = c.text_extents(s)[2]
    room = 2 * min(x, W - x) - 90
    if tw > room > 50: size *= room / tw
    font(c, face, size, bold=True); xb, yb, tw, th, _, _ = c.text_extents(s)
    c.save(); c.translate(x, y); c.scale(scale, scale); c.new_path()
    c.move_to(-tw / 2 - xb, size * 0.35); c.text_path(s); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*INK, a); c.set_line_width(size * 0.24); c.stroke_preserve()
    c.set_source_rgba(*color, a); c.fill(); c.restore()
    return tw


def draw_egg(c, x, y, w, a, tilt=0.0, color=None):
    h = w * 1.3; c.save(); c.translate(x, y); c.rotate(tilt); c.new_path()
    c.move_to(0, -h / 2); c.curve_to(w * 0.36, -h / 2, w / 2, 0, w / 2, h * 0.14)
    c.curve_to(w / 2, h * 0.38, w * 0.28, h / 2, 0, h / 2); c.curve_to(-w * 0.28, h / 2, -w / 2, h * 0.38, -w / 2, h * 0.14)
    c.curve_to(-w / 2, 0, -w * 0.36, -h / 2, 0, -h / 2); c.close_path()
    c.set_source_rgba(*(color or (0.98, 0.94, 0.85)), a); c.fill_preserve()
    c.set_source_rgba(*INK, a); c.set_line_width(max(3, w * 0.05)); c.stroke()
    c.save(); c.translate(-w * 0.17, -h * 0.14); c.rotate(0.35); c.scale(w * 0.08, h * 0.13); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(1, 1, 1, a * 0.8); c.fill(); c.restore()


def draw_splat(c, x, y, w, a, p):
    """A broken egg on the ground at y; p goes 0 to 1 as it spreads."""
    c.save(); c.translate(x, y); s = 0.5 + 0.5 * p; c.scale(s, s)
    c.save(); c.scale(w * 0.85, w * 0.2); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0.96, 0.96, 0.98, a * 0.9); c.fill()
    c.save(); c.translate(0, -w * 0.08); c.scale(w * 0.3, w * 0.2); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*COLORS["yellow"], a); c.fill()
    for d in (-1, 1):
        c.save(); c.translate(d * w * 0.62, -w * 0.16); c.rotate(d * 0.5); c.new_path()
        c.move_to(-w * 0.24, -w * 0.06)
        for k, px in enumerate((-0.12, 0.0, 0.12, 0.24)): c.line_to(w * px, -w * (0.17 if k % 2 == 0 else 0.05))
        c.curve_to(w * 0.24, w * 0.24, -w * 0.24, w * 0.24, -w * 0.24, -w * 0.06); c.close_path()
        c.set_source_rgba(0.98, 0.94, 0.85, a); c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(3); c.stroke(); c.restore()
    c.restore()


def draw_bat(c, x, y, h, color, a):
    c.save(); c.translate(x, y); c.rotate(0.12); c.new_path()
    w = h * 0.17
    c.move_to(-w * 0.22, h * 0.46); c.curve_to(-w * 0.22, h * 0.1, -w * 0.5, -h * 0.05, -w * 0.5, -h * 0.4)
    c.curve_to(-w * 0.5, -h * 0.51, w * 0.5, -h * 0.51, w * 0.5, -h * 0.4)
    c.curve_to(w * 0.5, -h * 0.05, w * 0.22, h * 0.1, w * 0.22, h * 0.46); c.close_path()
    c.set_source_rgba(*color, a * 0.25); c.fill_preserve(); c.set_source_rgba(*color, a); c.set_line_width(4); c.stroke()
    rrect(c, -w * 0.38, h * 0.46, w * 0.76, h * 0.035, 4); c.stroke(); c.restore()


def draw_machine(c, x, y, w, color, a, t):
    rrect(c, x - w * 0.45, y - w * 0.3, w * 0.9, w * 0.7, 12); c.set_source_rgba(*PANEL, a); c.fill_preserve()
    c.set_source_rgba(*color, a); c.set_line_width(4); c.stroke()
    c.save(); c.translate(x, y + w * 0.03); c.rotate(t * 1.6); c.new_path()
    for k in range(16):
        r = w * (0.2 if k % 2 == 0 else 0.15); an = k * math.pi / 8
        c.line_to(r * math.cos(an - 0.13), r * math.sin(an - 0.13)); c.line_to(r * math.cos(an + 0.13), r * math.sin(an + 0.13))
    c.close_path(); c.stroke(); c.new_path(); c.arc(0, 0, w * 0.06, 0, 2 * math.pi); c.stroke(); c.restore()
    rrect(c, x + w * 0.12, y - w * 0.47, w * 0.14, w * 0.17, 4); c.stroke()


def draw_earth(c, x, y, w, a, gap):
    """Earth with a rope; gap 0 = tight on the ground, 1 = clearly floating."""
    r = w * 0.38; c.new_path(); c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgba(*COLORS["blue"], a * 0.3); c.fill_preserve(); c.set_source_rgba(*COLORS["blue"], a); c.set_line_width(4); c.stroke()
    c.save(); c.new_path(); c.arc(x, y, r - 2, 0, 2 * math.pi); c.clip()
    for ox, oy, rx, ry in ((-0.45, -0.35, 0.38, 0.3), (-0.2, 0.35, 0.2, 0.36), (0.45, -0.2, 0.34, 0.42), (0.6, 0.5, 0.2, 0.14)):
        c.save(); c.translate(x + ox * r, y + oy * r); c.rotate(ox); c.scale(rx * r, ry * r); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*COLORS["green"], a * 0.55); c.fill()
    c.restore()
    c.new_path(); c.arc(x, y, r + 7 + gap * w * 0.09, 0, 2 * math.pi)
    c.set_source_rgba(*COLORS["yellow"], a); c.set_line_width(7); c.set_dash([16, 8]); c.stroke(); c.set_dash([])


def draw_lake(c, x, y, w, a, cover):
    """Lake with lily pads covering a share of it (0 to 1)."""
    r = w * 0.45; c.new_path(); c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgba(*COLORS["blue"], a * 0.28); c.fill_preserve(); c.set_source_rgba(*COLORS["blue"], a); c.set_line_width(5); c.stroke()
    if cover <= 0: return
    c.save(); c.new_path(); c.arc(x, y, r - 3, 0, 2 * math.pi); c.clip()
    # area covered from the left edge: solve for the chord that cuts off that share
    lo, hi = -1.0, 1.0
    for _ in range(30):
        m = (lo + hi) / 2; share = (math.asin(m) + m * math.sqrt(1 - m * m)) / math.pi + 0.5
        lo, hi = (m, hi) if share < cover else (lo, m)
    edge = x + lo * r; c.rectangle(x - r, y - r, edge - (x - r), 2 * r); c.set_source_rgba(*COLORS["green"], a * 0.45); c.fill()
    c.rectangle(x - r, y - r, edge - (x - r), 2 * r); c.clip(); st = w * 0.115
    for i in range(9):
        for j in range(9):
            px = x - r + (i + (0.5 if j % 2 else 0)) * st; py = y - r + j * st
            c.new_path(); c.move_to(px, py); c.arc(px, py, st * 0.42, 0.35, 2 * math.pi - 0.1); c.close_path()
            c.set_source_rgba(*COLORS["green"], a); c.fill()
    c.restore()


# ---------- the scene ----------
class Scene:
    def __init__(self, plan, voice_durs):
        self.plan = plan; self.els = {}; self.order = []; self.groups = {}
        self.sounds = []; self.follow = []; self.clears = []
        beats = plan["beats"]
        self.bold = plan.get("style") == "bold"
        self.cam = {"x": Track(W / 2), "y": Track(H / 2), "s": Track(1.0), "cx": Track(W / 2), "cy": Track(H / 2)}
        self.counts = []; self.skipped = []
        self.worlds = [(-1e9, plan["world"])] if plan.get("world") in worlds.WORLDS else []
        self.L, t = [], (0.25 if self.bold else 0.6)
        for b, d in zip(beats, voice_durs):
            self.L.append(t); t += d + float(b.get("pause", 0.6))
        self.durs = voice_durs
        self.end = t + 0.5
        for i, b in enumerate(beats):
            for j, act in enumerate(b.get("do", [])):
                late = self.durs[i] + float(b.get("pause", 0.6)) - 0.3   # nothing may start after its own line is over
                at = self.L[i] + min(float(act.get("at", 0.3 + 0.35 * j)), max(0.0, late))
                try: self.apply(act, at, i)
                except Exception as ex:
                    self.skipped.append(i + 1); print(f"skipped action in beat {i + 1}: {act} ({ex!r})", file=sys.stderr)

    def add(self, eid, el, at, snap=False):
        if eid in self.els:  # re-used id: fade the old one out and keep drawing it until then
            old = self.els.pop(eid); old.alpha.set(at, 0.0, snap)
            self.retired = getattr(self, "retired", 0) + 1; rid = f"{eid}#{self.retired}"
            self.els[rid] = old; self.order[self.order.index(eid)] = rid
            for g, members in self.groups.items():
                self.groups[g] = [rid if m == eid else m for m in members]
        self.els[eid] = el; self.order.append(eid); el.alpha.set(at, 1.0, snap)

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
                        faceup=it.get("faceup", True), look=it.get("look"), tagtext=it.get("badge"))
                self.add(eid, el, at + 0.12 * k); ids.append(eid)
            self.groups[gid] = ids
        elif "world" in a:
            if a["world"] not in worlds.WORLDS: raise ValueError("unknown world")
            self.worlds.append((at, a["world"], bool(a.get("cut")))); self.worlds.sort(key=lambda q: q[0])
        elif "put" in a:
            kind = a.get("type", "blank"); sc = SCALE.get(a.get("size", "m"), 1.0) if isinstance(a.get("size", "m"), str) else float(a["size"])
            w, h = (d * sc for d in ITEM_SIZE.get(kind, (120, 120))); w = float(a.get("w", w)); x, y = self.place(a, 40)
            self.add(a["put"], El(kind, x=x, y=y, w=w, h=h, label=a.get("label"), sub=a.get("sub"), value=a.get("value"), reveal=a.get("hidden"),
                                  color=a.get("color"), faceup=a.get("faceup", True), look=a.get("look"), tagtext=a.get("badge"), tail=a.get("tail"), z=a.get("z")), at, bool(a.get("cut")))
            if kind == "person": e = self.els[a["put"]]; e.poses = [(-1e9, a.get("pose", "idle"), a.get("face", 1))]; e.holding = Track(a.get("holding"))
            if kind == "shade": self.sounds += [("thud", at, 0), ("thud", at + 0.09, 0), ("whoosh", at, 0)]
        elif "pose" in a:
            e = self.els[a["pose"]]; e.poses.append((at, a["to"], a.get("face", e.poses[-1][2]))); e.poses.sort(key=lambda q: q[0])
        elif "hold" in a: self.els[a["hold"]].holding.set(at, a.get("item"))
        elif "go" in a:
            refs = a["go"] if isinstance(a["go"], list) else [a["go"]]
            for eid in [q for ref in refs for q in self.ids(ref)]:
                e = self.els[eid]; x0, y0 = getattr(e, "goto", (e.x, e.y))
                x1 = x0 + float(a["dx"]) if "dx" in a else self.place(a, 40)[0] if "x" in a else x0
                y1 = y0 + float(a["dy"]) if "dy" in a else self.place(a, 40)[1] if "slot" in a else y0
                e.goto = (x1, y1); e.trips = getattr(e, "trips", [(-1e9, 0.01, e.x, e.y)]) + [(at, float(a.get("dur", 1.0)), x1, y1)]
        elif "link" in a:
            src, dst = self.ids(a["from"])[0], self.ids(a["to"])[0]
            self.add(a["link"], El("link", x=0, y=0, w=10, h=10, src=src, dst=dst, color=a.get("color", "yellow")), at)
        elif "choices" in a:
            y = self.place(a, 40)[1]; n = len(a["items"]); rh = float(a.get("row", 128))
            self.add(a["choices"], El("choices", x=W / 2, y=y + n * rh / 2, w=880, h=n * rh, items=[str(q) for q in a["items"]], rh=rh, picks=[]), at)
            for k in range(n): self.sounds.append(("pop", at + 0.14 * k, 0))
        elif "pick" in a:
            self.els[a["pick"]].picks.append((at, str(a.get("n", "A")).upper(), a.get("color", "green")))
            self.sounds.append(("ding" if a.get("color", "green") == "green" else "blip", at, 988 if a.get("color", "green") == "green" else 330))
        elif "pile" in a:
            n, hd = int(a.get("count", 20)), int(a.get("heads", 5)); x, y = self.place(a, 40)
            el = El("pile", x=x, y=y, w=360, h=200, coins=[], r=float(a.get("coin", 22))); rnd = random.Random(5); hs = set(rnd.sample(range(n), hd))
            for k in range(n):
                q = El("coin", x=0, y=0); q.px, q.py, q.side = Track(0.0), Track(0.0), Track(1.0 if k in hs else 0.0); q.group = 0; el.coins.append(q)
            self.add(a["pile"], el, at); self.settle(el, at - 1, x, y, 0)
        elif "split" in a:
            el = self.els[a["split"]]; take, hd = int(a["take"]), int(a.get("heads", 0)); x, y = self.place({**a, "slot": a.get("slot", el.y)}, 40)
            H_ = [q for q in el.coins if q.side.raw(at) > 0.5]; T_ = [q for q in el.coins if q.side.raw(at) <= 0.5]
            for q in H_[:hd] + T_[:take - hd]: q.group = 1
            self.settle(el, at, float(a.get("rest_x", el.x)), el.y, 0); self.settle(el, at, x, y, 1); self.sounds.append(("whoosh", at, 0))
        elif "merge" in a:
            el = self.els[a["merge"]]
            for q in el.coins: q.group = 0
            self.settle(el, at, el.x, el.y, 0); self.sounds.append(("whoosh", at, 0))
        elif "turn" in a:
            g = int(a.get("group", 1))
            for q in self.els[a["turn"]].coins:
                if q.group == g: q.side.set(at, 1.0 - q.side.raw(at))
            self.sounds.append(("blip", at, 520))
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
            for eid in self.ids(a["hide"]): self.els[eid].alpha.set(at, 0.0, bool(a.get("cut")))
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
            last = beat == len(self.L) - 1  # as the final beat, the card stays until the end
            self.follow.append((self.L[beat] - 0.15, self.end + 2 if last else self.L[beat] + self.durs[beat] + 0.35))
        elif "sticker" in a:
            size = {"s": 50, "m": 68, "l": 96, "xl": 150, "xxl": 260}.get(a.get("size", "m"), 68)
            x, y = self.place(a, size)
            el = El("sticker", x=x, y=y, w=300, h=size, size=size, color=a.get("color", "white"), born=at, sub=a.get("sub"))
            el.value = Track(str(a.get("value", ""))); self.add(a["sticker"], el, at); self.sounds.append(("pop", at, 620))
        elif "count" in a:
            e = self.els[a["count"]]; frm = float(a.get("from", e.value.raw(at) or 0)); dur = float(a.get("dur", 1.5))
            e.count = getattr(e, "count", []) + [(at, dur, frm, float(a["to"]))]
            for k in range(min(14, int(abs(float(a["to"]) - frm)))): self.sounds.append(("tick", at + dur * k / 14, 1100))
        elif "zoom" in a:
            z = a["zoom"]
            if z in ("out", None, False): vals = dict(x=W / 2, y=H / 2, s=1.0, cx=W / 2, cy=H / 2)
            else:
                if isinstance(z, (list, tuple)): zx, zy = float(z[0]), float(z[1])
                else: zx, zy = self.anchor(self.ids(z)[0])[:2]
                if "floor" in a: zy = self.floor_y(self.els[z], a["floor"])
                vals = dict(x=zx, y=zy, s=max(0.6, min(2.6, float(a.get("scale", 1.6)))), cx=W / 2, cy=820)
            for k, v in vals.items(): self.cam[k].set(at, v, bool(a.get("cut")))
        elif "tower" in a and "egg" not in a:
            top, bot = float(a.get("top", 520)), float(a.get("bottom", 1230))
            el = El("tower", x=float(a.get("x", 300)), y=(top + bot) / 2, w=float(a.get("width", 170)), h=bot - top,
                    floors=int(a.get("floors", 100)), fills=[], levels=[])
            self.add(a["tower"], el, at)
        elif "fill" in a:
            self.els[a["fill"]].fills.append((at, float(a.get("dur", 0.7)), float(a["from"]), float(a["to"]), a.get("color", "green")))
        elif "unfill" in a:
            e = self.els[a["unfill"]]; e.fills.append((at, 0.3, None, None, None)); e.levels.append((at, None, None, None))
        elif "level" in a:
            self.els[a["level"]].levels.append((at, float(a["floor"]), a.get("label"), a.get("color", "yellow")))
        elif "egg" in a:
            tw = self.els[a["tower"]]; k = int(a.get("spot", 1))
            gx = tw.x + tw.w / 2 + 75 + 100 * (k - 1); gy = tw.y + tw.h / 2 - 42
            el = El("free_egg", x=gx, y=gy, w=70, h=92, tower=a["tower"], spot=k, ground=gy, moves=[(-1e9, 0.01, gx, gy, "go")], broke=None)
            self.add(a["egg"], el, at)
        elif "lift" in a:
            e = self.els[a["lift"]]; tw = self.els[e.tower]
            e.moves.append((at, float(a.get("dur", 0.6)), tw.x + tw.w / 2 + 75 + 100 * (e.spot - 1), self.floor_y(tw, a["floor"]) - 20, "go"))
        elif "drop" in a:
            e = self.els[a["drop"]]; dist = max(20, e.ground - e.moves[-1][3]); dur = 0.22 + 0.38 * math.sqrt(dist / 700)
            e.moves.append((at, dur, e.moves[-1][2], e.ground, "fall"))
            self.sounds.append(("fall", at, 0))
            if a.get("breaks"): e.broke = at + dur; self.sounds.append(("crack", at + dur, 0))
            else: self.sounds.append(("thud", at + dur, 0))
        elif "countdown" in a:
            n = int(a["countdown"]); self.counts.append((at, n, float(a.get("x", 540)), float(a.get("y", 900))))
            for k in range(n): self.sounds.append(("tock", at + k, 760 + 60 * k))
        elif "sound" in a:
            self.sounds.append((a["sound"], at, 880))
        else: raise ValueError("unknown action")

    def settle(self, el, at, x, y, group):
        """Pack the coins of one group into a flat round pile centred on x, y."""
        cs = [q for q in el.coins if q.group == group]
        for k, q in enumerate(cs):
            rad = el.r * 1.95 * math.sqrt(k + 0.4); an = k * 2.39996
            q.px.set(at, x + rad * math.cos(an)); q.py.set(at, y + rad * math.sin(an) * 0.72)

    def draw_pile(self, c, e, t, A):
        a = A * e.alpha.at(t)
        for q in sorted(e.coins, key=lambda q: q.py.at(t, 0.8)):
            x, y, s = q.px.at(t, 0.8), q.py.at(t, 0.8), q.side.at(t, 0.5); r = e.r; sy = max(0.06, abs(2 * s - 1)) * 0.74
            for dy, dark in ((5, 0.45), (0, 0)):
                c.save(); c.translate(x, y + dy); c.scale(r, r * sy); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
                base = worlds.hx("FFC93C") if s > 0.5 else worlds.hx("8FA9CF")
                c.set_source_rgba(*worlds.mix(base, INK, dark), a); c.fill_preserve(); c.set_source_rgba(*INK, a * 0.8); c.set_line_width(2.5); c.stroke()
            if sy > 0.4: worlds.word(c, "H" if s > 0.5 else "T", x, y, r * 1.05, INK, a * (1 if s > 0.5 else 0.45), False)

    def draw_link(self, c, e, t, A):
        p, q = self.els.get(e.src), self.els.get(e.dst)
        if not p or not q: return
        g = e.alpha.at(t, 0.6); a = A * min(1, g * 2) * min(p.alpha.at(t), q.alpha.at(t))
        x0, y0, x1, y1 = p.x, p.y + p.h / 2 + (64 if getattr(p, 'sub', None) else 6), q.x, q.y - q.h / 2 - 6; m = (y0 + y1) / 2
        c.new_path(); c.move_to(x0, y0)
        for k in range(1, int(30 * g) + 1):
            u = k / 30; v = 1 - u
            c.line_to(v ** 3 * x0 + 3 * v * v * u * x0 + 3 * v * u * u * x1 + u ** 3 * x1, v ** 3 * y0 + 3 * v * v * u * m + 3 * v * u * u * m + u ** 3 * y1)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*INK, a * 0.7); c.set_line_width(10); c.stroke_preserve(); c.set_source_rgba(*col(e.color), a); c.set_line_width(5); c.stroke()

    def draw_choices(self, c, e, t, A):
        a0 = A * e.alpha.at(t); y0 = e.y - e.h / 2; now = [q for q in e.picks if t >= q[0]]; born = e.alpha.keys[1][0]
        for k, s in enumerate(e.items):
            g = pop((t - born - 0.14 * k) / 0.35); a = a0 * max(0.0, min(1.0, g)); mine = [q for q in now if q[1] == "ABCD"[k]]
            if now and not mine and now[-1][2] == "green": a *= 0.4
            cc = col(mine[-1][2]) if mine else None; y = y0 + k * e.rh
            rrect(c, 100, y + 8, 880, e.rh - 16, 24); c.set_source_rgba(*(worlds.mix(cc, INK, 0.25) if cc else (0.97, 0.96, 0.92)), a); c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(5); c.stroke()
            c.new_path(); c.arc(162, y + e.rh / 2, 34, 0, 2 * math.pi); c.set_source_rgba(*COLORS["yellow"], a); c.fill_preserve(); c.set_source_rgba(*INK, a); c.stroke(); worlds.word(c, "ABCD"[k], 162, y + e.rh / 2, 40, INK, a, False)
            size = 44; font(c, SANS, size, bold=True); tw = c.text_extents(s)[2]
            if tw > 730: size *= 730 / tw
            text(c, s, 222, y + e.rh / 2 + size * 0.35, size, (1, 1, 1) if cc else INK, a, face=SANS, bold=True, align="l")

    def draw_world(self, c, t):
        cur = [q for q in self.worlds if t >= q[0]]
        if not cur: return False
        p = 1.0 if len(cur[-1]) > 2 and cur[-1][2] else ease((t - cur[-1][0]) / 0.6)
        if p < 1 and len(cur) > 1: worlds.START = cur[-2][0]; worlds.WORLDS[cur[-2][1]](c, t)
        worlds.START = cur[-1][0]
        if p < 1: c.push_group(); worlds.WORLDS[cur[-1][1]](c, t); c.pop_group_to_source(); c.paint_with_alpha(p)
        else: worlds.WORLDS[cur[-1][1]](c, t)
        c.new_path()
        if not self.bold: c.set_source_rgba(0.03, 0.05, 0.12, 0.42); c.paint()   # calmer behind the explanation
        return True

    @staticmethod
    def floor_y(tw, f):
        return tw.y + tw.h / 2 - tw.h * float(f) / tw.floors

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
        if self.bold:
            g = cairo.RadialGradient(W / 2, 820, 80, W / 2, 900, 1250)
            g.add_color_stop_rgb(0, 0.085, 0.175, 0.345); g.add_color_stop_rgb(1, *BG); c.set_source(g); c.paint()
        elif not self.worlds: text(c, self.plan.get("title", ""), W / 2, 230, 44, COLORS["dim"], 0.9, italic=True)
        A = self.stage_alpha(t)
        for e in self.els.values():
            if hasattr(e, "trips"):
                x, y = e.trips[0][2:]; e.moving = 0; e.walked = 0.0
                for at, dur, x1, y1 in e.trips[1:]:
                    if t < at: break
                    q = ease((t - at) / dur); e.walked += math.hypot(x1 - x, y1 - y) * q; x, y = x + (x1 - x) * q, y + (y1 - y) * q; e.moving = 1 if q < 1 else 0
                e.x, e.y = x, y
        k = {n: tr.at(t, 0.8) for n, tr in self.cam.items()}
        if self.worlds and k["s"] >= 1:   # never let the camera see past the edge of a painted world
            k["x"] = min(max(k["x"], k["cx"] / k["s"]), W - (W - k["cx"]) / k["s"])
            k["y"] = min(max(k["y"], k["cy"] / k["s"]), H - (H - k["cy"]) / k["s"])
        c.save(); c.translate(k["cx"], k["cy"]); c.scale(k["s"], k["s"]); c.translate(-k["x"], -k["y"])
        if self.worlds:
            self.draw_world(c, t)
            if A < 1: c.set_source_rgba(*BG, (1 - A) * 0.94); c.paint()
        self.draw_stage(c, t, A); c.restore()
        if self.worlds and not self.bold: sticker(c, self.plan.get("title", ""), W / 2, 215, 46, COLORS["white"], 0.95)
        for eid in self.order:
            e = self.els[eid]
            if e.kind == "sticker" and e.alpha.at(t, 0.25) > 0.003: self.draw_sticker(c, e, t, A)
        for at, n, x, y in self.counts:
            if at <= t < at + n:
                k_ = int(t - at); f = t - at - k_
                sticker(c, str(n - k_), x, y, 330, COLORS["yellow"], A * (1 - ease((f - 0.75) / 0.25)), 0.6 + 0.4 * pop(f / 0.3))
        if self.bold: self.draw_hook(c, t, A)
        fa = self.follow_alpha(t)
        if fa > 0: draw_follow(c, fa, self.plan.get("follow_text"), self.bold)
        if self.bold: self.word_caption(c, t)
        else: self.caption(c, t)

    def draw_hook(self, c, t, A):
        hk = self.plan.get("hook") or {}
        n = int(self.plan.get("hook_beats", 2)); end = self.L[n] if n < len(self.L) else self.end
        a = A * (1 - ease((t - end + 0.35) / 0.35))
        if a <= 0.003: return
        lines = [str(x) for x in (hk.get("title") if isinstance(hk.get("title"), list) else [hk.get("title", "")])]
        y = 235
        for ln in lines[:2]: sticker(c, ln, W / 2, y, 104, COLORS["yellow"], a); y += 118
        if hk.get("sub"): sticker(c, str(hk["sub"]), W / 2, y - 6, 58, COLORS["white"], a)

    def draw_sticker(self, c, e, t, A):
        a = A * e.alpha.at(t, 0.25); v = str(e.value.raw(t))
        for at, dur, frm, to in getattr(e, "count", []):
            if t >= at: v = str(int(round(frm + (to - frm) * ease((t - at) / dur))))
        sc = 0.5 + 0.5 * pop((t - e.born) / 0.32)
        e.w = sticker(c, v, e.x, e.y, e.size, col(e.color), a, sc)
        if e.sub: sticker(c, str(e.sub), e.x, e.y + e.size * 0.5 + 44, 44, COLORS["white"], a)

    def draw_tower(self, c, e, t, A):
        a = A * e.alpha.at(t) * e.dim.at(t); x0 = e.x - e.w / 2; top = e.y - e.h / 2; bot = e.y + e.h / 2; n = e.floors
        c.new_path(); c.move_to(40, bot + 16); c.line_to(W - 40, bot + 16); c.set_source_rgba(*COLORS["dim"], a * 0.5); c.set_line_width(4); c.stroke()
        c.rectangle(x0, top, e.w, e.h); c.set_source_rgba(*PANEL, a); c.fill()
        for j, (at, dur, f0, f1, cc) in enumerate(e.fills):
            if t < at or cc is None: continue
            gone = min([1.0] + [1 - ease((t - q[0]) / 0.3) for q in e.fills[j + 1:] if q[4] is None and t >= q[0]])
            p = ease((t - at) / dur); y0, y1 = self.floor_y(e, f0), self.floor_y(e, f0 + (f1 - f0) * p)
            c.rectangle(x0, min(y0, y1), e.w, abs(y1 - y0)); c.set_source_rgba(*col(cc), a * gone * 0.85); c.fill()
        c.set_line_width(1.5)
        for f in range(1, n):
            big = f % max(1, n // 10) == 0; y = self.floor_y(e, f)
            c.new_path(); c.move_to(x0, y); c.line_to(x0 + e.w, y); c.set_source_rgba(*(COLORS["white"] if big else INK), a * (0.35 if big else 0.55)); c.stroke()
        for f in range(max(1, n // 10), n + 1, max(1, n // 10)):
            text(c, str(f), x0 - 18, self.floor_y(e, f) + 10, 28, COLORS["dim"], a, face=SANS, bold=True, align="r")
        c.rectangle(x0, top, e.w, e.h); c.set_source_rgba(*COLORS["white"], a); c.set_line_width(5); c.stroke()
        rrect(c, x0 - 14, top - 20, e.w + 28, 22, 6); c.set_source_rgba(*COLORS["white"], a); c.fill()
        rrect(c, x0 - 14, bot - 2, e.w + 28, 20, 6); c.fill()
        cur = None
        for i, lv in enumerate(e.levels):
            if t >= lv[0]: cur = (i, lv)
        if cur and cur[1][1] is not None:
            i, (at, f, lab, cc) = cur; prev = e.levels[i - 1][1] if i and e.levels[i - 1][1] is not None else f
            f = prev + (f - prev) * ease((t - at) / 0.5); y = self.floor_y(e, f); la = a * ease((t - at) / 0.25)
            c.new_path(); c.move_to(x0 - 8, y); c.line_to(x0 + e.w + 34, y); c.set_source_rgba(*col(cc), la); c.set_line_width(8); c.stroke()
            if lab: text(c, str(lab), x0 + e.w + 48, y + 14, 42, col(cc), la, face=SANS, bold=True, align="l")

    def draw_free_egg(self, c, e, t, A):
        a = A * e.alpha.at(t) * e.dim.at(t); x, y = e.moves[0][2], e.moves[0][3]; tilt = 0.0
        for at, dur, x1, y1, mode in e.moves:
            if t < at: break
            p = max(0.0, min(1.0, (t - at) / dur))
            if mode == "fall":
                y = y + (y1 - y) * p * p; tilt = 0.5 * math.sin(p * 3)
                since = t - at - dur
                if 0 < since < 0.35 and e.broke is None: y -= 26 * math.sin(math.pi * since / 0.35)
            else: q = ease(p); x, y = x + (x1 - x) * q, y + (y1 - y) * q
        if e.broke is not None and t >= e.broke: draw_splat(c, x, e.ground + 50, e.w, a, ease((t - e.broke) / 0.2))
        else: draw_egg(c, x, y, e.w, a, tilt)

    def word_caption(self, c, t):
        """One or two words at a time, big, in the middle of the lower half."""
        for i, b in enumerate(self.plan["beats"]):
            s, d = self.L[i], self.durs[i]
            if not (s - 0.02 <= t <= s + d + 0.12) or b.get("caption") is False: continue   # a speech bubble already shows these words
            words = b["say"].split(); chunks, k = [], 0
            while k < len(words):
                w2 = " ".join(words[k:k + 2]); stop = words[k][-1] in ".,?!:"
                if k + 1 < len(words) and len(w2) <= 13 and not stop: chunks.append(w2); k += 2
                else: chunks.append(words[k]); k += 1
            wt = [len(x) + 2 + (3 if x[-1] in ".,?!:" else 0) for x in chunks]; tot = sum(wt); u = s
            for x, ww in zip(chunks, wt):
                e = u + d * ww / tot
                if t < e or x is chunks[-1]:
                    sticker(c, x.rstrip(".,:"), W / 2, float(self.plan.get("caption_y", 1400)), 84, (1, 1, 1), 1.0, 0.86 + 0.14 * pop((t - u) / 0.14)); return
                u = e

    def draw_stage(self, c, t, A):
        order = self.order
        if self.plan.get("depth"):   # whoever stands nearer to us is drawn in front
            def near(eid):
                e = self.els[eid]; z = getattr(e, "z", None)
                return z if z is not None else e.y + e.h / 2 if e.kind in ("person", "cat") else 1e6
            order = sorted(order, key=near)
        for eid in order:
            e = self.els[eid]
            if e.alpha.at(t) <= 0.003: continue
            if e.kind == "sticker": continue
            if e.kind in ("text", "math"): self.draw_text(c, e, t, A)
            elif e.kind == "tower": self.draw_tower(c, e, t, A)
            elif e.kind == "free_egg": self.draw_free_egg(c, e, t, A)
            elif e.kind in ("link", "choices", "pile"): getattr(self, "draw_" + e.kind)(c, e, t, A)
            elif e.kind == "arrow": self.draw_arrow(c, e, t, A)
            elif e.kind == "bracket": self.draw_bracket(c, e, t, A)
            else: draw_item(c, e, t, A)
            self.draw_strike(c, e, t, A)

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
            if i + 1 < len(beats): e = min(e, self.L[i + 1] - 0.36)  # gone before the next line appears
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


def draw_follow(c, a, line=None, bold=False):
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
    if bold: sticker(c, line or "Follow for the answer", W / 2, 1120, 62, COLORS["yellow"], a)
    else: text(c, line or "follow for more puzzles", W / 2, 1090, 46, COLORS["yellow"], a, italic=True)


def drama_score(scene, out, sr):
    """Quiet mystery music for longer stories: slow minor chords, a sparse music box, train wheels, and a heartbeat on lines marked "mood": "tense"."""
    n = len(out); tt = np.arange(n) / sr; rng = np.random.default_rng(3); bar = 4.8
    chords = [(110, 164.81, 220, 261.63), (87.31, 174.61, 220, 261.63), (73.42, 146.83, 220, 293.66), (82.41, 164.81, 207.65, 246.94)]
    music = np.zeros(n, np.float32)
    for b in range(int(scene.end / bar) + 1):
        s = int(b * bar * sr); m = min(int((bar + 1.2) * sr), n - s)
        if m <= 0: break
        kk = np.arange(m) / sr; env = np.minimum(1, kk / 1.3) * np.clip((bar + 1.2 - kk) / 1.2, 0, 1); ch = chords[b % 4]
        for ff in ch: music[s:s + m] += ((np.sin(2 * np.pi * ff * kk) + 0.5 * np.sin(2 * np.pi * ff * 1.004 * kk) + 0.2 * np.sin(4 * np.pi * ff * kk)) * env * 0.011).astype(np.float32)
        for q in range(4):   # music box
            if rng.random() < 0.62:
                ss = s + int((q * bar / 4 + 0.02) * sr); k2 = np.arange(int(1.6 * sr)) / sr; ff = ch[int(rng.integers(1, 4))] * 4
                seg = ((np.sin(2 * np.pi * ff * k2) + 0.3 * np.sin(2 * np.pi * ff * 2.76 * k2)) * np.exp(-k2 * 4.2) * 0.016).astype(np.float32); music[ss:ss + len(seg)] += seg[: max(0, n - ss)]
    out += music * np.minimum(1, tt / 1.0) * np.clip((scene.end - tt) / 2.0, 0, 1)
    noise = np.convolve(rng.standard_normal(n).astype(np.float32), np.ones(220) / 220, "same"); out += noise * 0.05 * np.clip((scene.end - tt) / 2.0, 0, 1)
    halt = scene.L[scene.plan["halt"]] + 1.5 if "halt" in scene.plan else scene.end   # the train stops here
    for b in range(int(halt / 1.5)):   # wheels on the rails
        for d in (0, 0.17):
            s = int((b * 1.5 + d) * sr); kk = np.arange(int(0.09 * sr)) / sr; seg = (np.sin(2 * np.pi * 150 * kk) * np.exp(-kk * 55) * 0.045).astype(np.float32); out[s:s + len(seg)] += seg[: max(0, n - s)]
    for i, b in enumerate(scene.plan["beats"]):
        if b.get("mood") != "tense": continue
        t0, t1 = scene.L[i], scene.L[i] + scene.durs[i] + float(b.get("pause", 0.6)); u = math.ceil(t0 / 0.95) * 0.95
        while u < t1:
            for d, g in ((0, 0.2), (0.2, 0.13)):
                s = int((u + d) * sr); kk = np.arange(int(0.22 * sr)) / sr; seg = (np.sin(2 * np.pi * 58 * kk) * np.exp(-kk * 17) * g).astype(np.float32); out[s:s + len(seg)] += seg[: max(0, n - s)]
            u += 0.95


def make_audio(scene, wavs, out_wav, sr=44100):
    n = int(scene.end * sr) + sr; out = np.zeros(n, np.float32)
    for i, w in enumerate(wavs):
        a, r = sf.read(w, dtype="float32")
        if a.ndim > 1: a = a.mean(axis=1)
        s = int(scene.L[i] * sr); out[s:s + len(a)] += a[: max(0, n - s)] * 0.95
    if scene.plan.get("score") == "drama": drama_score(scene, out, sr)
    else:
        tt = np.arange(n) / sr; pad = np.zeros(n, np.float32)
        for f in (110.0, 164.81, 220.0, 277.18):
            pad += np.sin(2 * np.pi * f * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * tt + f))
        out += pad * 0.012 * np.minimum(1, tt / 2) * np.minimum(1, (scene.end - tt).clip(0) / 2)
        if scene.bold:  # a soft pulse keeps the Challenge videos moving
            for b in range(int(scene.end / 0.56)):
                s = int(b * 0.56 * sr); kk = np.arange(int(0.2 * sr)) / sr
                seg = (np.sin(2 * np.pi * (95 * kk - 150 * kk ** 2)) * np.exp(-kk * 20) * 0.075).astype(np.float32); out[s:s + len(seg)] += seg[: n - s]
    for kind, at, f in scene.sounds:
        s = int(at * sr)
        if s >= n or s < 0: continue   # things already on screen at the start make no sound
        if kind in ("crack", "thud", "fall", "pop", "tick", "tock"):
            rng = np.random.default_rng(s); d = {"crack": .22, "thud": .16, "fall": .3, "pop": .12, "tick": .04, "tock": .16}[kind]
            kk = np.arange(int(d * sr)) / sr
            if kind == "crack": seg = rng.standard_normal(len(kk)) * np.exp(-kk * 28) * 0.16 + np.sin(2 * np.pi * 180 * kk) * np.exp(-kk * 30) * 0.2
            elif kind == "thud": seg = np.sin(2 * np.pi * 120 * kk) * np.exp(-kk * 26) * 0.25
            elif kind == "fall": seg = np.sin(2 * np.pi * (900 * kk - 1100 * kk ** 2)) * np.sin(np.pi * kk / d) * 0.05
            elif kind == "pop": seg = np.sin(2 * np.pi * (420 * kk + 2600 * kk ** 2)) * np.exp(-kk * 30) * 0.14
            else: seg = np.sin(2 * np.pi * f * kk) * np.exp(-kk * (90 if kind == "tick" else 24)) * (0.05 if kind == "tick" else 0.17)
            seg = seg.astype(np.float32); out[s:s + len(seg)] += seg[: max(0, n - s)]
        elif kind in ("meow", "sting", "boom"):
            d = {"meow": .55, "sting": 2.2, "boom": 1.1}[kind]; kk = np.arange(int(d * sr)) / sr
            if kind == "meow":
                fr = 620 + 330 * np.sin(np.pi * np.minimum(1, kk / 0.5)) - 120 * kk; ph = 2 * np.pi * np.cumsum(fr) / sr
                seg = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.sin(np.pi * kk / d) ** 0.7 * 0.1
            elif kind == "sting": seg = sum(np.sin(2 * np.pi * ff * kk + 0.6 * np.sin(2 * np.pi * 5 * kk)) for ff in (220, 261.63, 311.13, 440)) * np.exp(-kk * 1.9) * np.minimum(1, kk / 0.02) * 0.045
            else: seg = np.sin(2 * np.pi * (70 * kk - 14 * kk ** 2)) * np.exp(-kk * 4) * 0.34
            seg = seg.astype(np.float32); out[s:s + len(seg)] += seg[: max(0, n - s)]
        elif kind == "whoosh":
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
    if len(scene.skipped) > 3: raise RuntimeError(f"{len(scene.skipped)} drawing steps in the plan could not be used")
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
