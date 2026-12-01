#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam.

Draws one 1024x1024 PNG of the cutest tiny robot buddy holding a cup
of coffee and writes it to /output/entry.png.

Python standard library only (struct + zlib for the PNG encoder).
No network, no randomness, no time: the output is deterministic.
"""
import math
import os
import struct
import zlib

W = H = 1024

# --- warm cozy palette -------------------------------------------------
BG_TOP = (253, 238, 205)
BG_BOT = (247, 213, 158)
GLOW = (255, 249, 232)
OUTLINE = (107, 74, 47)
BODY = (255, 246, 230)
BODY_SHADE = (255, 226, 178)
PANEL = (255, 233, 196)
ACCENT = (232, 120, 86)
ACCENT_DARK = (198, 88, 58)
GOLD = (245, 180, 60)
MUG = (224, 108, 66)
COFFEE = (74, 44, 26)
EYE = (58, 38, 28)
CHEEK = (244, 150, 140)
WHITE = (255, 255, 255)
SHADOW = (190, 140, 90)
BEAN = (122, 72, 40)
BEAN_DARK = (88, 50, 26)
SHOE = (122, 84, 54)
STEAM = (255, 255, 255)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = rgb[0]
            self.px[i + 1] = rgb[1]
            self.px[i + 2] = rgb[2]

    def blend(self, x, y, rgb, a):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            b = 1.0 - a
            self.px[i] = int(self.px[i] * b + rgb[0] * a + 0.5)
            self.px[i + 1] = int(self.px[i + 1] * b + rgb[1] * a + 0.5)
            self.px[i + 2] = int(self.px[i + 2] * b + rgb[2] * a + 0.5)

    def hline(self, x0, x1, y, rgb):
        if y < 0 or y >= self.h:
            return
        x0 = max(int(x0), 0)
        x1 = min(int(x1), self.w - 1)
        if x1 < x0:
            return
        row = bytes(rgb) * (x1 - x0 + 1)
        i = (y * self.w + x0) * 3
        self.px[i:i + len(row)] = row

    def hline_blend(self, x0, x1, y, rgb, a):
        if y < 0 or y >= self.h:
            return
        x0 = max(int(x0), 0)
        x1 = min(int(x1), self.w - 1)
        for x in range(x0, x1 + 1):
            self.blend(x, y, rgb, a)

    def disc(self, cx, cy, r, rgb):
        cx = int(cx)
        cy = int(cy)
        r = int(r)
        for dy in range(-r, r + 1):
            dx = math.isqrt(max(0, r * r - dy * dy))
            self.hline(cx - dx, cx + dx, cy + dy, rgb)

    def disc_blend(self, cx, cy, r, rgb, a):
        cx = int(cx)
        cy = int(cy)
        r = int(r)
        for dy in range(-r, r + 1):
            dx = math.isqrt(max(0, r * r - dy * dy))
            self.hline_blend(cx - dx, cx + dx, cy + dy, rgb, a)

    def ellipse(self, cx, cy, rx, ry, rgb):
        cx = int(cx)
        cy = int(cy)
        rx = int(rx)
        ry = int(ry)
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, t)))
            self.hline(cx - dx, cx + dx, cy + dy, rgb)

    def ellipse_blend(self, cx, cy, rx, ry, rgb, a):
        cx = int(cx)
        cy = int(cy)
        rx = int(rx)
        ry = int(ry)
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, t)))
            self.hline_blend(cx - dx, cx + dx, cy + dy, rgb, a)

    def rrect(self, x0, y0, x1, y1, rad, rgb):
        x0 = int(x0)
        y0 = int(y0)
        x1 = int(x1)
        y1 = int(y1)
        rad = int(rad)
        for y in range(y0, y1 + 1):
            if y < y0 + rad:
                dy = y - (y0 + rad)
                dx = math.isqrt(max(0, rad * rad - dy * dy))
                xa, xb = x0 + rad - dx, x1 - rad + dx
            elif y > y1 - rad:
                dy = y - (y1 - rad)
                dx = math.isqrt(max(0, rad * rad - dy * dy))
                xa, xb = x0 + rad - dx, x1 - rad + dx
            else:
                xa, xb = x0, x1
            self.hline(xa, xb, y, rgb)

    def poly(self, pts, rgb):
        n = len(pts)
        ys = [p[1] for p in pts]
        ymin = max(0, int(math.floor(min(ys))))
        ymax = min(self.h - 1, int(math.ceil(max(ys))))
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(math.ceil(xs[k]), math.floor(xs[k + 1]), y, rgb)

    def thick_line(self, x0, y0, x1, y1, w, rgb):
        dx = x1 - x0
        dy = y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx = -dy / ln * w / 2.0
        ny = dx / ln * w / 2.0
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                   (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], rgb)
        self.disc(x0, y0, w / 2, rgb)
        self.disc(x1, y1, w / 2, rgb)

    def arc(self, cx, cy, r, a0, a1, w, rgb, steps=28):
        pts = []
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        for i in range(steps):
            self.thick_line(pts[i][0], pts[i][1],
                            pts[i + 1][0], pts[i + 1][1], w, rgb)

    def star(self, cx, cy, r_out, r_in, rgb, points=4, rot=-math.pi / 2):
        pts = []
        for i in range(points * 2):
            r = r_out if i % 2 == 0 else r_in
            a = rot + i * math.pi / points
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.poly(pts, rgb)

    def heart(self, cx, cy, s, rgb):
        self.disc(cx - 0.45 * s, cy - 0.15 * s, 0.52 * s, rgb)
        self.disc(cx + 0.45 * s, cy - 0.15 * s, 0.52 * s, rgb)
        self.poly([(cx - 0.95 * s, cy - 0.05 * s),
                   (cx + 0.95 * s, cy - 0.05 * s),
                   (cx, cy + 0.95 * s)], rgb)

    def bean(self, cx, cy, rx, ry, ang_deg):
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(28):
            t = 2 * math.pi * i / 28
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
        self.poly(pts, BEAN)
        # centre crease along the long axis
        hx, hy = rx * 0.8 * ca, rx * 0.8 * sa
        self.thick_line(cx - hx, cy - hy, cx + hx, cy + hy, 5, BEAN_DARK)

    def steam(self, x0, y_top, y_bot, phase, rgb, alpha=0.55):
        steps = 26
        for i in range(steps + 1):
            t = i / steps
            y = y_bot + (y_top - y_bot) * t
            x = x0 + 14 * math.sin(t * math.pi * 2.2 + phase)
            self.disc_blend(x, y, 7, rgb, alpha * (0.5 + 0.5 * t))


def draw(c):
    # --- background: warm vertical gradient --------------------------
    for y in range(H):
        t = y / float(H - 1)
        rgb = tuple(int(BG_TOP[k] + (BG_BOT[k] - BG_TOP[k]) * t + 0.5)
                    for k in range(3))
        c.px[y * W * 3:(y + 1) * W * 3] = bytes(rgb) * W

    # --- soft glow behind the robot ----------------------------------
    gc, gy, gr = 512, 580, 340
    for dy in range(-gr, gr + 1):
        dx = math.isqrt(max(0, gr * gr - dy * dy))
        a = 0.16 * (1.0 - abs(dy) / float(gr))
        c.hline_blend(gc - dx, gc + dx, gy + dy, GLOW, a)

    # --- ground shadow -------------------------------------------------
    c.ellipse_blend(512, 872, 252, 34, SHADOW, 0.32)
    c.ellipse_blend(512, 868, 200, 26, SHADOW, 0.25)

    # --- floating coffee beans (top left) ------------------------------
    c.bean(196, 196, 30, 19, -30)
    c.bean(292, 132, 26, 17, 20)
    c.bean(166, 300, 24, 16, 40)

    # --- sparkles + heart ----------------------------------------------
    c.star(836, 168, 30, 12, GOLD)
    c.star(890, 262, 18, 7, GOLD)
    c.star(150, 648, 20, 8, GOLD)
    c.heart(858, 700, 22, ACCENT)

    # --- antenna ---------------------------------------------------------
    c.thick_line(512, 330, 512, 246, 16, OUTLINE)
    c.thick_line(512, 330, 512, 246, 8, ACCENT)
    c.star(512, 216, 36, 15, GOLD)
    c.disc(512, 216, 9, (255, 224, 130))

    # --- ears ------------------------------------------------------------
    c.disc(348, 440, 32, OUTLINE)
    c.disc(348, 440, 25, ACCENT)
    c.disc(348, 440, 10, ACCENT_DARK)
    c.disc(676, 440, 32, OUTLINE)
    c.disc(676, 440, 25, ACCENT)
    c.disc(676, 440, 10, ACCENT_DARK)

    # --- head --------------------------------------------------------------
    c.rrect(345, 315, 679, 563, 95, OUTLINE)
    c.rrect(352, 322, 672, 556, 88, BODY)
    # soft top light on the head
    c.rrect(410, 338, 614, 364, 14, (255, 252, 244))

    # --- eyes: big, warm, happy ------------------------------------------
    for ex in (442, 582):
        c.ellipse(ex, 442, 39, 45, OUTLINE)
        c.ellipse(ex, 442, 32, 38, EYE)
        c.disc(ex + 11, 428, 11, WHITE)
        c.disc(ex - 9, 452, 5, WHITE)
        # lashes on the outer top corner
        lx = -1 if ex < 512 else 1
        c.thick_line(ex + lx * 26, 408, ex + lx * 38, 396, 6, OUTLINE)
        c.thick_line(ex + lx * 32, 420, ex + lx * 44, 412, 6, OUTLINE)

    # --- cheeks --------------------------------------------------------------
    c.disc_blend(418, 506, 26, CHEEK, 0.55)
    c.disc_blend(606, 506, 26, CHEEK, 0.55)

    # --- smile -----------------------------------------------------------------
    c.arc(512, 478, 44, math.pi * 0.15, math.pi * 0.85, 10, OUTLINE)

    # --- body ---------------------------------------------------------------------
    c.rrect(379, 559, 645, 813, 63, OUTLINE)
    c.rrect(386, 566, 638, 806, 56, BODY)
    # belly panel (peeks out around the cup)
    c.rrect(429, 613, 595, 777, 41, (232, 190, 140))
    c.rrect(436, 620, 588, 770, 34, PANEL)

    # --- feet -----------------------------------------------------------------------
    c.rrect(421, 789, 507, 859, 29, OUTLINE)
    c.rrect(428, 796, 500, 852, 22, SHOE)
    c.rrect(517, 789, 603, 859, 29, OUTLINE)
    c.rrect(524, 796, 596, 852, 22, SHOE)
    c.hline(432, 496, 844, (255, 246, 230))
    c.hline(528, 592, 844, (255, 246, 230))

    # --- arms reaching forward to the cup ----------------------------------------------
    for (sx, hx) in ((398, 452), (626, 572)):
        c.thick_line(sx, 632, hx, 716, 48, OUTLINE)
        c.thick_line(sx, 632, hx, 716, 36, BODY)

    # --- coffee cup ----------------------------------------------------------------------
    # handle (ring) first, mug body overlaps its left side
    c.disc(590, 716, 34, OUTLINE)
    c.disc(590, 716, 22, BODY_SHADE)
    # mug body
    c.rrect(441, 641, 583, 791, 33, OUTLINE)
    c.rrect(448, 648, 576, 784, 26, MUG)
    # coffee surface
    c.ellipse(512, 666, 52, 14, (120, 70, 40))
    c.ellipse(512, 664, 52, 14, COFFEE)
    c.arc(512, 664, 10, math.pi * 0.15, math.pi * 0.85, 5, (150, 100, 60))
    # heart emblem on the mug
    c.heart(512, 730, 20, (255, 240, 214))
    # steam curls
    c.steam(486, 556, 640, 0.0, STEAM)
    c.steam(538, 548, 640, 1.6, STEAM)

    # --- hands gripping the cup sides ---------------------------------------------------------
    for hx in (452, 572):
        c.disc(hx, 716, 32, OUTLINE)
        c.disc(hx, 716, 25, BODY)
        c.disc(hx, 716, 25, BODY)
    # finger lines on the hands
    c.thick_line(438, 706, 452, 706, 4, OUTLINE)
    c.thick_line(438, 726, 452, 726, 4, OUTLINE)
    c.thick_line(572, 706, 586, 706, 4, OUTLINE)
    c.thick_line(572, 726, 586, 726, 4, OUTLINE)

    # --- thin warm frame, rounded corners ----------------------------------
    # lines stop at the corner centres; arcs join them there.
    c.thick_line(84, 44, 940, 44, 8, (214, 164, 110))
    c.thick_line(84, 980, 940, 980, 8, (214, 164, 110))
    c.thick_line(44, 84, 44, 940, 8, (214, 164, 110))
    c.thick_line(980, 84, 980, 940, 8, (214, 164, 110))
    c.arc(84, 84, 40, math.pi, math.pi * 1.5, 8, (214, 164, 110))
    c.arc(940, 84, 40, math.pi * 1.5, math.pi * 2.0, 8, (214, 164, 110))
    c.arc(84, 940, 40, math.pi * 0.5, math.pi, 8, (214, 164, 110))
    c.arc(940, 940, 40, 0.0, math.pi * 0.5, 8, (214, 164, 110))


def write_png(c, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += c.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    c = Canvas(W, H)
    draw(c)
    n = write_png(c, out)
    print("wrote %s (%d bytes, %dx%d)" % (out, n, W, H))


if __name__ == "__main__":
    main()
