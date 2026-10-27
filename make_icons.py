"""Ribbon icon assets for the Fusion add-in.

    python make_icons.py

Writes ``fusion_addin/resources/<name>/{16x16,32x32,64x64}.png``.

**Why a generator and not hand-drawn files.** Fusion asks for three sizes of
every icon, and an icon that reads well at 64 is mush at 16 -- which is the
size the ribbon panel's list actually draws. Defining each glyph once as
shapes in normalised coordinates and rasterising all three sizes from that one
definition keeps them in step, and still leaves the whole set in the
repository as plain PNGs anybody can open.

The add-in keeps its own last-resort fallback (``_setup_resources``) that
paints a flat coloured disc for any icon file that has gone missing. That is
for a damaged install, not a substitute for these: a disc says nothing about
which button it belongs to.

Re-run this after changing a glyph and commit the PNGs it writes.
"""
# Fusion to Blender Lite
# Copyright (C) 2026 inspace
#
# This file is part of Fusion to Blender Lite.
#
# Fusion to Blender Lite is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
# more details.
#
# You should have received a copy of the GNU General Public License along
# with this program. If not, see <https://www.gnu.org/licenses/>.

import math
import os
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
RESOURCES = os.path.join(HERE, "fusion_addin", "resources")

SIZES = (16, 32, 64)

# Samples per pixel per axis. 4 is enough to keep a diagonal edge smooth at 16
# px without the whole set taking noticeable time to draw.
SS = 4


# ─── Shapes, in normalised coordinates: x and y both run 0..1 ────────────────
def circle(cx, cy, r):
    return lambda x, y: (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def ring(cx, cy, r_out, r_in):
    def f(x, y):
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        return r_in * r_in <= d2 <= r_out * r_out
    return f


def rect(x0, y0, x1, y1, r=0.0):
    """Rectangle, optionally with rounded corners of radius r."""
    def f(x, y):
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            return False
        if r <= 0:
            return True
        # Nearest point of the inset rectangle the corner arcs are centred on.
        nx = min(max(x, x0 + r), x1 - r)
        ny = min(max(y, y0 + r), y1 - r)
        return (x - nx) ** 2 + (y - ny) ** 2 <= r * r
    return f


def poly(points):
    """Even-odd crossing test, so concave outlines work."""
    def f(x, y):
        inside = False
        n = len(points)
        for i in range(n):
            ax, ay = points[i]
            bx, by = points[(i + 1) % n]
            if (ay > y) != (by > y):
                cross = ax + (y - ay) * (bx - ax) / (by - ay)
                if x < cross:
                    inside = not inside
        return inside
    return f


def rot_rect(cx, cy, length, width, angle):
    """Rectangle whose `length` axis points along `angle`."""
    ca, sa = math.cos(-angle), math.sin(-angle)

    def f(x, y):
        dx, dy = x - cx, y - cy
        lx = dx * ca - dy * sa
        ly = dx * sa + dy * ca
        return abs(lx) <= length / 2 and abs(ly) <= width / 2
    return f


def union(*shapes):
    return lambda x, y: any(s(x, y) for s in shapes)


def gear(cx, cy, r_out, r_in, tooth_len, tooth_w, teeth):
    """A cog: an annulus with teeth straddling its rim.

    Few teeth on purpose. Eight of them land under a pixel each at 16 px and
    smear back into a plain circle; six stay countable.
    """
    parts = [ring(cx, cy, r_out, r_in)]
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        parts.append(rot_rect(cx + math.cos(a) * r_out,
                              cy + math.sin(a) * r_out,
                              tooth_len, tooth_w, a))
    return union(*parts)


# ─── The glyphs ──────────────────────────────────────────────────────────────
# One colour each, picked to survive Fusion's dark ribbon as well as its light
# one: nothing near-black, nothing near-white.
GREEN  = (46, 174, 86, 255)
RED    = (209, 67, 61, 255)
STEEL  = (154, 168, 184, 255)
AMBER  = (232, 168, 56, 255)
BLUE   = (74, 144, 226, 255)
ORANGE = (235, 122, 42, 255)
GREY   = (130, 130, 130, 200)

ICONS = {
    # The ribbon panel's own buttons.
    "start_server": (GREEN, poly([(0.30, 0.15), (0.30, 0.85), (0.85, 0.50)])),
    "stop_server":  (RED,   rect(0.25, 0.25, 0.75, 0.75, 0.08)),
    "settings":     (STEEL, gear(0.5, 0.5, 0.30, 0.13, 0.17, 0.17, teeth=6)),
    # A folder, not a document: the button opens the folder the log sits in.
    "log":          (AMBER, union(rect(0.10, 0.30, 0.90, 0.82, 0.05),
                                  rect(0.10, 0.20, 0.46, 0.34, 0.03))),
    "privacy":      (BLUE,  poly([(0.50, 0.09), (0.87, 0.23), (0.87, 0.50),
                                  (0.80, 0.67), (0.67, 0.81), (0.50, 0.91),
                                  (0.33, 0.81), (0.20, 0.67), (0.13, 0.50),
                                  (0.13, 0.23)])),
    # Save-to-disk: an arrow coming down onto a floor.
    "blender_addon": (ORANGE, union(rect(0.42, 0.12, 0.58, 0.52),
                                    poly([(0.25, 0.46), (0.75, 0.46),
                                          (0.50, 0.80)]),
                                    rect(0.16, 0.85, 0.84, 0.93, 0.03))),

    # The two status lights on the top-left toolbar, plus three names older
    # builds registered. Discs, because that is all a status light is.
    "server_on":  (GREEN, circle(0.5, 0.5, 0.44)),
    "server_off": (RED,   circle(0.5, 0.5, 0.44)),
    "push":       (BLUE,  circle(0.5, 0.5, 0.44)),
    "live_on":    (AMBER, circle(0.5, 0.5, 0.44)),
    "live_off":   (GREY,  circle(0.5, 0.5, 0.44)),
}


# ─── Rasteriser ──────────────────────────────────────────────────────────────
def render(shape, color, size):
    r, g, b, a = color
    rows = []
    for py in range(size):
        row = bytearray()
        for px in range(size):
            hits = 0
            for sy in range(SS):
                for sx in range(SS):
                    x = (px + (sx + 0.5) / SS) / size
                    y = (py + (sy + 0.5) / SS) / size
                    if shape(x, y):
                        hits += 1
            if hits:
                row += bytes((r, g, b, round(a * hits / (SS * SS))))
            else:
                # Fully transparent pixels carry no colour, so the icon cannot
                # show a coloured halo wherever it is composited.
                row += b"\x00\x00\x00\x00"
        rows.append(row)
    return rows


def write_png(path, rows, size):
    def chunk(ctype, data):
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    raw = bytearray()
    for row in rows:
        raw.append(0)          # filter: none
        raw += row
    idat = chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    iend = chunk(b"IEND", b"")

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + ihdr + idat + iend)


def preview(rows, size):
    """ASCII dump, for judging a glyph at 16 px without opening anything."""
    ramp = " .:-=+*#%@"
    out = []
    for row in rows:
        line = ""
        for px in range(size):
            alpha = row[px * 4 + 3]
            line += ramp[min(len(ramp) - 1, alpha * len(ramp) // 256)]
        out.append(line)
    return "\n".join(out)


def main(show_preview=False):
    count = 0
    for name, (color, shape) in sorted(ICONS.items()):
        for size in SIZES:
            rows = render(shape, color, size)
            write_png(os.path.join(RESOURCES, name, f"{size}x{size}.png"),
                      rows, size)
            count += 1
            if show_preview and size == 16:
                print(f"\n{name} @16\n{preview(rows, size)}")
    print(f"Wrote {count} PNGs for {len(ICONS)} icons into {RESOURCES}")


if __name__ == "__main__":
    import sys
    main(show_preview="--preview" in sys.argv)
