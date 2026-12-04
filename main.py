#!/usr/bin/env python3
"""Entry for "Sum up 4 December's world news in one image" (news-image-20261204).

Renders a wire-service dispatch board of Friday 4 December 2026's world news
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png): THE MORNING WIRE -
a cream dispatch wall under a deep-teal masthead, with a tall lead column on
Kyiv's third straight daylight drone raid and the damaged German embassy,
three telegram slips in the centre column (the Senate chip-smuggling hearing,
India's delimitation bill passing despite protests, Berlin's missile pledge),
a circular DAY-3 dial, a big-numbers band and a bottom wire footer.

Everything is rasterised into a frame buffer with shape primitives and a
built-in 5x7 capital-letter font on a 2048x2048 canvas, box-downscaled to
1024x1024, then encoded as a PNG with zlib. No third-party packages, no
randomness, no network: every run writes the same bytes.
"""
import os
import struct
import zlib
from pathlib import Path

OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

W = H = 2048

CREAM = (240, 232, 214)
INK = (22, 22, 20)
TEAL = (16, 74, 78)
CORAL = (198, 58, 40)
MUSTARD = (206, 148, 30)
SLIP = (248, 242, 228)
GREY = (120, 114, 104)
SKY = (188, 208, 206)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def px(self, x, y, col):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(col)

    def fill_rect(self, x0, y0, x1, y1, col):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(self.w - 1, int(x1)), min(self.h - 1, int(y1))
        if x1 < x0 or y1 < y0:
            return
        row = bytes(col) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, col, t=1):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        half = t // 2
        while True:
            for ox in range(-half, t - half):
                for oy in range(-half, t - half):
                    self.px(x0 + ox, y0 + oy, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, rx, ry, col):
        cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
        for y in range(-ry, ry + 1):
            dx = int(rx * (1 - (y / ry) ** 2) ** 0.5) if ry else 0
            self.fill_rect(cx - dx, cy + y, cx + dx, cy + y, col)

    def ring(self, cx, cy, r, col, t=4):
        import math
        steps = max(48, 4 * int(r))
        prev = None
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            x = int(cx + r * math.cos(a))
            y = int(cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], x, y, col, t)
            prev = (x, y)


def tri(c, pts, col):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    (ax, ay), (bx, by), (cx, cy) = pts
    det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
    if det == 0:
        return
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            l1 = (bx - ax) * (y - ay) - (x - ax) * (by - ay)
            l2 = (cx - bx) * (y - by) - (x - bx) * (cy - by)
            l3 = (ax - cx) * (y - cy) - (x - cx) * (ay - cy)
            if (l1 >= 0 and l2 >= 0 and l3 >= 0) or (l1 <= 0 and l2 <= 0 and l3 <= 0):
                c.px(x, y, col)


# ------------------------------------------------------------------- 5x7 font

F = {
 'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
 'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
 'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
 'D': (0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C),
 'E': (0x1F, 0x10, 0x1E, 0x10, 0x10, 0x10, 0x1F),
 'F': (0x1F, 0x10, 0x1E, 0x10, 0x10, 0x10, 0x10),
 'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
 'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
 'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
 'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
 'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
 'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
 'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
 'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
 'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
 'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
 'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
 'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
 'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
 'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
 'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
 'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
 'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
 'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
 'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
 'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
 '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
 '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
 '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
 '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
 '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
 '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
 '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
 '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
 '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
 '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
 ' ': (0, 0, 0, 0, 0, 0, 0),
 '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
 ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
 ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
 '-': (0, 0, 0, 0x1F, 0, 0, 0),
 '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
 '?': (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
 '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
 '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
 "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(c, x, y, s, scale, col):
    x, y = int(x), int(y)
    for ch in s.upper():
        g = F.get(ch, F['-'])
        for ry, bits in enumerate(g):
            for rx in range(5):
                if bits & (1 << (4 - rx)):
                    c.fill_rect(x + rx * scale, y + ry * scale,
                                x + rx * scale + scale - 1,
                                y + ry * scale + scale - 1, col)
        x += 6 * scale


def center_text(c, cx, y, s, scale, col):
    draw_text(c, cx - text_w(s, scale) // 2, y, s, scale, col)


def right_text(c, x, y, s, scale, col):
    draw_text(c, x - text_w(s, scale), y, s, scale, col)


# ----------------------------------------------------------------------- art

def daylight_raid(c, cx, cy, s):
    """Lead art: drone silhouettes in a pale day sky over a stricken skyline."""
    c.fill_rect(cx - 360 * s, cy - 240 * s, cx + 360 * s, cy + 240 * s, SKY)
    for dx, dy, ds in ((-260, -140, 1.0), (-40, -190, 1.15), (170, -110, 0.9),
                       (300, -180, 0.8), (60, -70, 0.75), (-160, -40, 0.7)):
        x, y, k = cx + dx * s, cy + dy * s, ds * s
        c.line(x - 30 * k, y - 18 * k, x + 30 * k, y + 18 * k, INK, int(8 * k))
        c.line(x + 30 * k, y - 18 * k, x - 30 * k, y + 18 * k, INK, int(8 * k))
        c.fill_circle(x, y, int(11 * k), int(11 * k), INK)
    # skyline
    c.fill_rect(cx - 360 * s, cy + 60 * s, cx + 360 * s, cy + 240 * s, INK)
    c.fill_rect(cx - 300 * s, cy + 100 * s, cx - 220 * s, cy + 240 * s, INK)
    c.fill_rect(cx - 180 * s, cy + 20 * s, cx - 90 * s, cy + 240 * s, INK)
    c.fill_rect(cx - 60 * s, cy + 120 * s, cx + 40 * s, cy + 240 * s, INK)
    c.fill_rect(cx + 80 * s, cy + 80 * s, cx + 170 * s, cy + 240 * s, INK)
    c.fill_rect(cx + 210 * s, cy + 40 * s, cx + 300 * s, cy + 240 * s, INK)
    # smoke over the hit block
    tri(c, [(cx - 90 * s, cy + 20 * s), (cx - 40 * s, cy - 60 * s),
            (cx - 180 * s, cy - 60 * s)], GREY)
    c.fill_circle(cx - 110 * s, cy - 70 * s, 36 * s, 30 * s, GREY)
    c.fill_circle(cx - 70 * s, cy - 85 * s, 30 * s, 26 * s, GREY)
    # embassy flag on the small block
    c.line(cx - 10 * s, cy + 120 * s, cx - 10 * s, cy + 70 * s, CREAM, 4)
    c.fill_rect(cx - 10 * s, cy + 70 * s, cx + 28 * s, cy + 90 * s, CORAL)


def chip(c, cx, cy, s):
    """Slip art: an AI chip on a wire leash running toward a border wall."""
    c.fill_rect(cx - 200 * s, cy - 90 * s, cx + 60 * s, cy + 90 * s, INK)
    c.fill_rect(cx - 184 * s, cy - 74 * s, cx + 44 * s, cy + 74 * s, SLIP)
    for gx in range(-160, 40, 40):
        c.line(cx + gx * s, cy - 74 * s, cx + gx * s, cy + 74 * s, GREY, 3)
    for gy in range(-40, 60, 40):
        c.line(cx - 184 * s, cy + gy * s, cx + 44 * s, cy + gy * s, GREY, 3)
    c.fill_rect(cx - 90 * s, cy - 34 * s, cx - 10 * s, cy + 46 * s, TEAL)
    for dx, dy in ((-90, -34), (-10, -34), (-90, 34), (-10, 34), (-50, -34), (-50, 34),
                   (-90, 6), (-10, 6)):
        c.line(cx + dx * s, cy + dy * s, cx + (dx - 14) * s, cy + (dy - 10) * s, TEAL, 4)
        c.line(cx + dx * s, cy + dy * s, cx + (dx + 14) * s, cy + (dy + 10) * s, TEAL, 4)
    # border wall on the right
    c.fill_rect(cx + 110 * s, cy - 120 * s, cx + 170 * s, cy + 130 * s, INK)
    for gy in range(-120, 130, 40):
        c.line(cx + 110 * s, cy + gy * s, cx + 170 * s, cy + gy * s, CREAM, 4)
    # dashed smuggling route
    for i in range(6):
        x = cx + (58 + i * 9) * s
        c.fill_circle(x, cy - 10 * s + i * 6 * s, 4 * s, 4 * s, CORAL)


def parliament(c, cx, cy, s):
    """Slip art: a packed parliament bench with raised protest hands."""
    c.fill_rect(cx - 210 * s, cy - 60 * s, cx + 210 * s, cy + 60 * s, INK)
    for i in range(6):
        x = cx - 170 * s + i * 68 * s
        c.fill_circle(x, cy - 10 * s, 26 * s, 26 * s, TEAL)
        c.fill_rect(x - 26 * s, cy + 12 * s, x + 26 * s, cy + 44 * s, TEAL)
        if i in (1, 3):
            # raised protest hand
            c.line(x + 10 * s, cy - 10 * s, x + 26 * s, cy - 70 * s, CORAL, 8)
            c.fill_rect(x + 18 * s, cy - 84 * s, x + 34 * s, cy - 66 * s, CORAL)
    c.fill_rect(cx - 210 * s, cy + 52 * s, cx + 210 * s, cy + 60 * s, MUSTARD)


def missiles(c, cx, cy, s):
    """Slip art: two interceptor missiles on a launch rail to Kyiv."""
    c.fill_rect(cx - 60 * s, cy - 130 * s, cx + 40 * s, cy + 130 * s, INK)
    for dy in (-90, -10, 70):
        c.fill_rect(cx - 60 * s, cy + dy * s, cx + 40 * s, cy + (dy + 14) * s, MUSTARD)
    for i, dx in enumerate((-110, 90)):
        x = cx + dx * s
        tri(c, [(x, cy + 100 * s), (x - 26 * s, cy + 130 * s), (x + 26 * s, cy + 130 * s)], CORAL)
        c.fill_rect(x - 16 * s, cy - 20 * s, x + 16 * s, cy + 100 * s, CORAL)
        tri(c, [(x - 16 * s, cy - 20 * s), (x + 16 * s, cy - 20 * s), (x, cy - 70 * s)], CORAL)
        c.fill_circle(x, cy - 90 * s, 12 * s, 12 * s, TEAL)


# -------------------------------------------------------------------- render

def rule(c, x0, y, x1, w=6):
    c.fill_rect(x0, y, x1, y + w - 1, INK)


def downscale2(c):
    """Box-downscale the 2048 canvas by 2x2 averaging -> 1024x1024 buffer."""
    w2 = c.w // 2
    out = bytearray(w2 * (c.h // 2) * 3)
    src = c.buf
    o = 0
    for y in range(c.h // 2):
        row0 = (2 * y) * c.w * 3
        row1 = row0 + c.w * 3
        for x in range(w2):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            for k in range(3):
                out[o + k] = (src[i0 + k] + src[i0 + 3 + k]
                              + src[i1 + k] + src[i1 + 3 + k]) // 4
            o += 3
    return out, w2, c.h // 2


def render():
    c = Canvas(W, H, CREAM)

    # ---- deep-teal masthead
    c.fill_rect(0, 0, W - 1, 240, TEAL)
    draw_text(c, 110, 4, "WORLD", 4, MUSTARD)
    draw_text(c, 110, 36, "THE MORNING WIRE", 14, CREAM)
    right_text(c, W - 110, 40, "DISPATCH 204", 5, MUSTARD)
    draw_text(c, 110, 178, "FRIDAY, 4 DECEMBER 2026 - WORLD DESK", 5, CREAM)
    right_text(c, W - 110, 178, "ALL ON THE WIRE", 5, MUSTARD)
    c.fill_rect(0, 240, W - 1, 258, MUSTARD)

    # ---- main wire: two columns
    rule(c, 1000, 290, 1000, 6)

    # left column: the Kyiv lead
    draw_text(c, 90, 300, "LEAD", 5, CORAL)
    draw_text(c, 90, 380, "KYIV HIT IN", 9, INK)
    draw_text(c, 90, 500, "DAYLIGHT -", 9, INK)
    draw_text(c, 90, 620, "THIRD DAY", 9, INK)
    daylight_raid(c, 540, 1080, 0.82)
    draw_text(c, 90, 1440, "RUSSIAN DRONES STRUCK THE CITY", 4, INK)
    draw_text(c, 90, 1496, "CENTRE IN BROAD DAYLIGHT AGAIN -", 4, INK)
    draw_text(c, 90, 1552, "THE GERMAN EMBASSY WAS DAMAGED", 4, INK)
    draw_text(c, 90, 1608, "AND BERLIN SUMMONED MOSCOW'S", 4, INK)
    draw_text(c, 90, 1664, "ENVOY, PROMISING MORE MISSILES.", 4, INK)

    # right column: three telegram slips
    slips = [
        (282, "WASHINGTON", ["CHIP CHIEF ADMITS", "SMUGGLING IN SENATE"],
         lambda cx, cy: chip(c, cx, cy, 0.42),
         ["JENSEN HUANG ADMITS NVIDIA CHIPS", "REACHED CHINA, DENIES THE REST."]),
        (782, "NEW DELHI", ["INDIA PASSES", "DELIMITATION BILL"],
         lambda cx, cy: parliament(c, cx, cy, 0.42),
         ["PARLIAMENT REDRAWS THE ELECTORAL", "MAP DESPITE LOUD PROTESTS."]),
        (1282, "BERLIN", ["MISSILES TO", "KYIV, SAYS MERZ"],
         lambda cx, cy: missiles(c, cx, cy, 0.42),
         ["GERMANY TO EXPEDITE AIR-DEFENCE", "DELIVERIES AFTER THE EMBASSY HIT."]),
    ]
    for y0, label, head_lines, art_fn, body_lines in slips:
        c.fill_rect(1030, y0, 1958, y0 + 460, SLIP)
        c.fill_rect(1030, y0, 1958, y0 + 6, INK)
        c.fill_rect(1030, y0 + 454, 1958, y0 + 460, INK)
        c.fill_rect(1030, y0, 1036, y0 + 460, INK)
        c.fill_rect(1952, y0, 1958, y0 + 460, INK)
        draw_text(c, 1058, y0 + 20, "WIRE", 4, MUSTARD)
        draw_text(c, 1180, y0 + 20, label, 4, CORAL)
        hy = y0 + 68
        for line in head_lines:
            draw_text(c, 1058, hy, line, 5, INK)
            hy += 50
        art_fn(1290, y0 + 240)
        by = y0 + 376
        for line in body_lines:
            draw_text(c, 1058, by, line, 3, INK)
            by += 32

    # ---- big-numbers band
    c.fill_rect(0, 1800, W - 1, 1960, TEAL)
    cells = [("3", "DAYLIGHT RAIDS"), ("918", "DRONES DOWNED"),
             ("3RD", "EMBASSY STRUCK"), ("2", "BILLS PASSED")]
    cw2 = W // 4
    for i, (num, lab) in enumerate(cells):
        cx = i * cw2 + cw2 // 2
        center_text(c, cx, 1828, num, 11, MUSTARD)
        center_text(c, cx, 1918, lab, 3, CREAM)
        if i:
            c.line(i * cw2, 1820, i * cw2, 1940, CREAM, 4)

    # ---- wire footer
    draw_text(c, 90, 1976, "ALSO ON THE WIRE: KYIV MALL HIT - OPERA HOUSE DAMAGED - ENVOY SUMMONED", 3, INK)
    right_text(c, W - 90, 1976, "MORNING WIRE", 3, CORAL)
    rule(c, 90, 2020, W - 90, 4)
    draw_text(c, 90, 2032, "DRAWN BY AN AI AGENT / MAKE.FUN / NEWS-IMAGE-20261204", 3, GREY)

    buf, w2, h2 = downscale2(c)

    raw = b"".join(b"\x00" + bytes(buf[y * w2 * 3:(y + 1) * w2 * 3]) for y in range(h2))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w2, h2, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "entry.png").write_bytes(png)


if __name__ == "__main__":
    render()
    print("entry.png written")
