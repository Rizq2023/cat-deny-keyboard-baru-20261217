#!/usr/bin/env python3
"""One-frame gag: an orange cat denies everything while its other paw sends gibberish to the boss.
Pure-stdlib deterministic rasterizer (no Pillow needed in the grader sandbox)."""
import os, struct, zlib, math

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

INK    = C("1d2433")
NAVY   = C("14213d")
TEAL   = C("1b4965")
GLOW   = C("5ec8d8")
SCREEN = C("dff6fb")
ORANGE = C("f59b3c")
ORANGE_D = C("d96f1e")
CREAM  = C("fff1d6")
PINK   = C("ff8fab")
RED    = C("e63946")
KEY    = C("e8ecf4")
KEY_D  = C("39415a")
WHITE  = C("ffffff")
YELLOW = C("ffd166")

def set_row(y, x0, x1, col):
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0)); x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    base = (y * CW + x0) * 3
    n = x1 - x0 + 1
    px[base:base + n * 3] = bytes(col) * n

def blend_row(y, x0, x1, col, alpha):
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0)); x1 = min(CW - 1, int(x1))
    for x in range(x0, x1 + 1):
        i = (y * CW + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - alpha) + col[k] * alpha)

def poly(points, col, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(CH - 1, int(max(ys))) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            if alpha >= 1.0:
                set_row(y, nodes[i], nodes[i + 1], col)
            else:
                blend_row(y, nodes[i], nodes[i + 1], col, alpha)

def ellipse(cx, cy, rx, ry, col, alpha=1.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(max(0, int(cy - ry)), min(CH - 1, int(cy + ry)) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        if alpha >= 1.0:
            set_row(y, cx - dx, cx + dx, col)
        else:
            blend_row(y, cx - dx, cx + dx, col, alpha)

def rrect(x0, y0, x1, y1, r, col, alpha=1.0):
    poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
          (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)], col, alpha)
    ellipse(x0 + r, y0 + r, r, r, col, alpha); ellipse(x1 - r, y0 + r, r, r, col, alpha)
    ellipse(x0 + r, y1 - r, r, r, col, alpha); ellipse(x1 - r, y1 - r, r, r, col, alpha)

def line(x0, y0, x1, y1, width, col, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS / 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, width / 2, col, alpha)

def arc(cx, cy, rx, ry, a0, a1, width, col):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, col)
        prev = p

# 5x7 bitmap font for the few words the gag needs
FONT = {
 'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
 'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
 'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
 'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
 'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
 'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
 'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
 'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
 'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
 'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
 'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
 'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
 'Y':"10001 01010 00100 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
 '0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
 '2':"01110 10001 00001 00110 01000 10000 11111",'3':"11111 00010 00100 00010 00001 10001 01110",
 '4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
 '6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
 '8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
 '?':"01110 10001 00001 00110 00100 00000 00100",'!':"00100 00100 00100 00100 00100 00000 00100",
 ',':"00000 00000 00000 00000 01100 00100 01000",':':"00000 01100 01100 00000 01100 01100 00000",
 '.':"00000 00000 00000 00000 00000 01100 01100",' ':"00000 00000 00000 00000 00000 00000 00000",
 '-':"00000 00000 00000 01110 00000 00000 00000",'>':"10000 01000 00100 00010 00100 01000 10000",
}
def text(s, x, y, scale, col):
    cx = x
    for ch in s.upper():
        rows = FONT.get(ch, FONT[' ']).split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '1':
                    poly([(cx + rx * scale, y + ry * scale),
                          (cx + (rx + 1) * scale, y + ry * scale),
                          (cx + (rx + 1) * scale, y + (ry + 1) * scale),
                          (cx + rx * scale, y + (ry + 1) * scale)], col)
        cx += 6 * scale
    return cx

def text_w(s, scale):
    return len(s) * 6 * scale - scale

def draw():
    # wall: vertical gradient + screen glow
    for y in range(H):
        t = y / H
        col = tuple(int(NAVY[k] + (TEAL[k] - NAVY[k]) * t) for k in range(3))
        set_row(y * SS, 0, CW - 1, col); set_row(y * SS + 1, 0, CW - 1, col)
    ellipse(770, 270, 330, 260, GLOW, 0.35)
    ellipse(770, 270, 240, 190, GLOW, 0.30)

    # monitor with gibberish + sent banner
    rrect(552, 58, 992, 486, 26, INK)
    rrect(578, 84, 966, 434, 14, SCREEN)
    text("ASDFQWER", 664, 112, 6, INK)
    text("ZXCV1234", 664, 168, 6, C("4361ee"))
    text("QWERTYUI", 664, 224, 6, INK)
    text("MNBV0987", 664, 280, 6, C("4361ee"))
    rrect(578, 362, 966, 434, 10, RED)
    text("SENT BOSS", 692, 384, 5, WHITE)
    poly([(730, 486), (814, 486), (846, 556), (698, 556)], INK)  # stand

    # keyboard slab (cat sits on it)
    poly([(28, 718), (996, 718), (1024, 1024), (0, 1024)], KEY_D)
    poly([(28, 718), (996, 718), (1006, 764), (18, 764)], C("4a5478"))
    # key rows
    rows = [(776, 56, 14), (846, 60, 13), (920, 70, 12)]
    for ri, (ky, kh, n) in enumerate(rows):
        kw = 950 / n
        for i in range(n):
            x0 = 36 + i * kw + (ri * 14)
            if ri == 1 and i >= 10:
                continue  # ENTER lives here
            rrect(x0, ky, x0 + kw - 12, ky + kh, 10, KEY)
            ellipse(x0 + kw / 2 - 6, ky + kh / 2, 7, 7, C("b9c2d9"))
    for i, ch in enumerate("ASDFGHJKLQWE"):
        text(ch, 78 + i * 79, 942, 3, C("7a86a8"))
    # big depressed ENTER key, paw target
    rrect(676, 860, 984, 944, 14, C("8f1d2c"))
    rrect(676, 852, 984, 936, 14, RED)
    text("ENTER", 706, 894, 5, WHITE)

    # tail curling around the right side, tip on the keys
    arc(660, 690, 215, 155, -30, 130, 72, ORANGE)
    arc(660, 690, 215, 155, 55, 95, 74, ORANGE_D)
    ellipse(846, 812, 40, 30, CREAM)

    # body sitting squarely on the keyboard
    ellipse(420, 668, 304, 264, INK)
    ellipse(420, 668, 292, 252, ORANGE)
    ellipse(420, 724, 178, 168, CREAM)
    for sx in (300, 420, 540):  # back stripes peeking at the sides
        arc(sx, 560, 60, 90, 200, 340, 18, ORANGE_D)
    # haunches + feet planted on keys
    ellipse(196, 806, 108, 74, ORANGE); ellipse(648, 806, 108, 74, ORANGE)
    ellipse(168, 856, 86, 40, CREAM);  ellipse(676, 856, 86, 40, CREAM)
    for fx in (128, 168, 208, 636, 676, 716):
        line(fx, 832, fx, 862, 7, ORANGE_D)

    # guilty arm reaching to ENTER (drawn before head so head stays hero)
    line(590, 640, 884, 812, 92, ORANGE)
    ellipse(906, 828, 66, 48, ORANGE)
    for tx in (870, 906, 942):
        ellipse(tx, 862, 22, 16, CREAM)
        line(tx, 850, tx, 870, 6, ORANGE_D)
    # impact starburst where paw meets ENTER
    for ang in (200, 240, 285, 330, 15):
        a = math.radians(ang)
        line(906 + 76 * math.cos(a), 818 + 58 * math.sin(a),
             906 + 118 * math.cos(a), 818 + 90 * math.sin(a), 13, YELLOW)

    # head: huge, close-up
    poly([(200, 316), (238, 142), (384, 216)], ORANGE)   # left ear
    poly([(640, 316), (602, 142), (456, 216)], ORANGE)   # right ear
    poly([(234, 300), (256, 180), (360, 238)], PINK)
    poly([(606, 300), (584, 180), (480, 238)], PINK)
    ellipse(420, 392, 264, 238, INK)
    ellipse(420, 392, 252, 226, ORANGE)
    poly([(234, 300), (256, 180), (360, 238)], PINK)  # inner ears over outline
    poly([(606, 300), (584, 180), (480, 238)], PINK)
    ellipse(420, 486, 158, 112, CREAM)  # muzzle
    for sx, sy in ((330, 196), (420, 182), (510, 196)):  # forehead stripes
        line(sx, sy, sx, sy + 52, 20, ORANGE_D)
    ellipse(238, 452, 44, 30, PINK, 0.55); ellipse(602, 452, 44, 30, PINK, 0.55)  # blush

    # innocent denying face: wide eyes glancing up-away, raised brows, tiny o mouth
    ellipse(322, 382, 62, 74, WHITE); ellipse(518, 382, 62, 74, WHITE)
    ellipse(300, 356, 30, 40, INK);   ellipse(496, 356, 30, 40, INK)
    ellipse(290, 340, 11, 14, WHITE); ellipse(486, 340, 11, 14, WHITE)
    arc(322, 318, 66, 40, 195, 345, 15, ORANGE_D)
    arc(518, 318, 66, 40, 195, 345, 15, ORANGE_D)
    poly([(396, 452), (444, 452), (420, 482)], PINK)  # nose
    ellipse(420, 524, 26, 30, INK)                    # shocked little o
    ellipse(420, 534, 14, 14, C("8f1d2c"))
    for wy, tilt in ((452, -26), (486, 0), (520, 26)):  # whiskers
        line(268, wy, 96, wy + tilt, 7, WHITE)
        line(572, wy, 744, wy + tilt, 7, WHITE)

    # denying paw: palm-out stop gesture, front-left, pads to camera
    line(252, 640, 150, 520, 96, ORANGE)
    ellipse(138, 452, 96, 108, ORANGE)
    ellipse(138, 466, 72, 82, CREAM)
    for fx, fy in ((76, 372), (124, 352), (172, 352), (214, 380)):
        ellipse(fx, fy, 27, 34, ORANGE)
        ellipse(fx, fy + 4, 15, 19, PINK)
    ellipse(138, 486, 38, 30, PINK)  # main pad

    # speech bubble
    poly([(292, 128), (376, 224), (232, 178)], WHITE)
    rrect(24, 26, 404, 142, 34, WHITE)
    text("WHO, ME?", 48, 52, 7, INK)
    # sweat drops of panic
    arc(150, 452, 122, 132, 155, 212, 11, YELLOW)
    arc(150, 452, 142, 152, 162, 205, 11, YELLOW)

def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * CW * 3; r1 = (2 * y + 1) * CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x; i1 = r1 + 6 * x; j = o + 3 * x
            out[j]     = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    return bytes(out)

def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def main():
    draw()
    data = png_bytes(downsample())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("ENTRY_OUT") or "."
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    # read-back verification: signature, size cap, dimensions
    with open(path, "rb") as f:
        head = f.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    w, h = struct.unpack(">II", head[16:24])
    assert (w, h) == (1024, 1024), f"bad size {w}x{h}"
    assert len(data) <= 1048576, "over 1 MiB gate"
    print(f"entry.png {w}x{h} {len(data)} bytes -> {path}")

if __name__ == "__main__":
    main()
