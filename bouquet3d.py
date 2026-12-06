import math
import os
import random
import re
import shutil
import sys
import time

FPS = 24
SPIN_SPEED = 0.6
TILT = 0.30
CAM_DIST = 4.0
MESSAGE = "happy anniversary, Putri ♥"
NUM_HEARTS = 18
NUM_PETALS = 16
FINALE = "♥ another year with you, and still every single one is yours ♥"

WHITE = [244, 248, 251, 254, 255, 231]
PINK = [125, 162, 168, 205, 211, 218, 225]
RED = [52, 88, 124, 160, 196, 203]
PURPLE = [54, 91, 97, 134, 140, 183]
YELLOW = [136, 178, 214, 220, 226, 229]
ORANGE = [130, 166, 202, 208, 214, 216]
GOLD_CENTER = [94, 136, 178, 214, 220]
DARK_CENTER = [52, 58, 94, 130, 136]
GREENS = [22, 28, 28, 34, 35, 71, 77, 114]
PAPER = [101, 144, 187, 223, 230, 231]
RIBBON = [88, 125, 161, 197, 204, 211]
HEART_COLORS = [161, 197, 204, 205, 211, 218]
MSG_COLORS = [161, 168, 205, 211, 218, 225, 218, 211, 205, 168]
SHADE = ".:-=+*%@"
PETAL_SHADE = ".,-+*#%@"
RESET = "\033[0m"
PIVOT_Y = 0.2

_L = (-0.45, 0.6, 0.66)
_n = math.sqrt(sum(v * v for v in _L))
LX, LY, LZ = (v / _n for v in _L)

DISC_TYPES = [
    (WHITE, GOLD_CENTER, 18),
    (PINK, GOLD_CENTER, 14),
    (RED, DARK_CENTER, 10),
    (PURPLE, GOLD_CENTER, 12),
    (YELLOW, DARK_CENTER, 16),
    (ORANGE, DARK_CENTER, 14),
]
TULIP_COLORS = [RED, PINK, YELLOW]

# Custom full bouquet composition: pink lilies, red roses, white daisies, lavender & soft accents
MIX_SPEC = [
    ("lily", PINK, GOLD_CENTER, 6, 1.30),
    ("rose", RED, DARK_CENTER, 14, 1.16),
    ("disc", WHITE, GOLD_CENTER, 18, 1.05),
    ("rose", RED, DARK_CENTER, 14, 1.14),
    ("lily", PINK, GOLD_CENTER, 6, 1.26),
    ("lavender", PURPLE, GOLD_CENTER, 8, 1.12),
    ("disc", WHITE, GOLD_CENTER, 18, 1.02),
    ("rose", PINK, DARK_CENTER, 14, 1.10),
    ("rose", RED, DARK_CENTER, 14, 1.14),
    ("lily", PINK, GOLD_CENTER, 6, 1.24),
    ("disc", WHITE, GOLD_CENTER, 18, 1.04),
    ("lavender", PURPLE, GOLD_CENTER, 8, 1.10),
    ("tulip", PINK, None, 0, 1.05),
    ("rose", RED, DARK_CENTER, 14, 1.12),
    ("disc", WHITE, GOLD_CENTER, 18, 1.00),
    ("tulip", RED, None, 0, 1.05),
]

# (line typed under the bouquet, flower kind, petal palettes, size).
# Click / space cycles; first is the default. Rewrite the lines in your own words.
VARIANTS = [
    ("pink lilies, red roses & daisies · happy anniversary ♥", "mix", [PINK, RED, WHITE, PURPLE], 1.15),
    ("pink lilies · everything is softer with you", "lily", [PINK, WHITE, ORANGE], 1.28),
    ("red roses · I love you", "rose", [RED], 1.15),
    ("daisies · thank you for being my sunshine", "disc", [WHITE, YELLOW], 1.12),
    ("pink roses · thank you for being you", "rose", [PINK], 1.15),
    ("lavender · calm in every season with you", "lavender", [PURPLE], 1.15),
    ("sunflowers · because you are my sunshine", "sun", [YELLOW], 1.25),
    ("every rose · one color was never enough", "rose",
     [RED, PINK, WHITE, YELLOW, ORANGE, PURPLE], 1.15),
    ("wildflowers · I would pick you every time", None, [WHITE, PINK, PURPLE], 1.0),
]
CLICK = re.compile(r"\x1b\[<0;(\d+);(\d+)M| ")


def norm(v):
    m = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1.0
    return (v[0] / m, v[1] / m, v[2] / m)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def basis(axis):
    helper = (0.0, 1.0, 0.0) if abs(axis[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = norm(cross(helper, axis))
    return u, cross(axis, u)


def add(p, d, k):
    return (p[0] + d[0] * k, p[1] + d[1] * k, p[2] + d[2] * k)


def build_scene(variant=0):
    _, v_kind, v_pals, v_size = VARIANTS[variant]  # line, kind, palettes, size
    rnd = random.Random(21)
    pts = []
    neck = (0.0, -0.12, 0.0)

    C, D = (0.0, 0.14, 0.0), 0.66
    N = 16
    golden = math.pi * (3 - math.sqrt(5))
    heads = []
    for i in range(N):
        el = math.radians(88 - 66 * math.sqrt(i / (N - 1)))
        az = i * golden
        d = (math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az))
        pos = add(C, d, D * rnd.uniform(0.92, 1.07))
        heads.append((pos, norm(d)))

    tulip_slots = {3, 8, 13}
    flowers = []
    disc_i = 0
    for idx, (pos, axis) in enumerate(heads):
        base = add(pos, axis, -0.03)
        for j in range(70):
            t = j / 69
            p = (base[0] + (neck[0] - base[0]) * t, base[1] + (neck[1] - base[1]) * t,
                 base[2] + (neck[2] - base[2]) * t)
            pts.append((p[0], p[1], p[2], axis[0], 0.0, axis[2], GREENS, -0.15, True, None))

        if v_kind == "mix":
            mk, mpal, mcpal, mnpet, msize = MIX_SPEC[idx % len(MIX_SPEC)]
            flowers.append((pos, mk, mpal, mcpal or DARK_CENTER, mnpet,
                            rnd.uniform(0.125, 0.145) * msize, rnd.uniform(0, 6.28)))
        elif v_kind:
            cpal = GOLD_CENTER if v_kind in ("disc", "lily", "lavender") else DARK_CENTER
            n_pet = 18 if v_kind == "disc" else 14
            flowers.append((pos, v_kind, v_pals[idx % len(v_pals)], cpal, n_pet,
                            rnd.uniform(0.12, 0.14) * v_size, rnd.uniform(0, 6.28)))
        elif idx in tulip_slots:
            n_t = len([k for k in tulip_slots if k < idx])
            flowers.append((pos, "tulip", TULIP_COLORS[n_t % len(TULIP_COLORS)], None, 0,
                            0.115, rnd.uniform(0, 6.28)))
        else:
            petals, center, n_pet = DISC_TYPES[disc_i % len(DISC_TYPES)]
            disc_i += 1
            flowers.append((pos, "disc", petals, center, n_pet,
                            rnd.uniform(0.12, 0.14), rnd.uniform(0, 6.28)))

    for layer, (count, r_base, y_base, L, W, pitch) in enumerate((
        (10, 0.27, 0.29, 0.33, 0.075, 0.12),
        (8, 0.21, 0.34, 0.24, 0.052, 0.28),
    )):
        for i in range(count):
            a = (i + 0.35 + layer * 0.5) / count * 2 * math.pi
            c, s = math.cos(a), math.sin(a)
            base = (r_base * c, y_base, r_base * s)
            d = norm((c, pitch, s))
            side = (-s, 0.0, c)
            n = norm(cross(side, d))
            for ti in range(32):
                t = ti / 31
                for wi in range(-5, 6):
                    w = wi / 5
                    curl = 0.025 * w * w
                    p = (base[0] + d[0] * L * t + side[0] * W * math.sin(math.pi * t) * w + n[0] * curl,
                         base[1] + d[1] * L * t - 0.10 * t * t + n[1] * curl,
                         base[2] + d[2] * L * t + side[2] * W * math.sin(math.pi * t) * w + n[2] * curl)
                    rib = -0.25 if wi == 0 else (0.08 if layer == 1 else 0.0)
                    pts.append((p[0], p[1], p[2], n[0], n[1], n[2], GREENS, rib, True, None))

    y0, y1, r0, r1 = -0.20, 0.30, 0.06, 0.36
    k = (r1 - r0) / (y1 - y0)
    rings = 50
    for i in range(rings):
        t = i / (rings - 1)
        r = r0 + (r1 - r0) * t
        count = max(8, int(170 * r))
        for j in range(count):
            ph = (j + rnd.random()) / count * 2 * math.pi
            c, s = math.cos(ph), math.sin(ph)
            y = y0 + (y1 - y0) * t
            if t > 0.9:
                y += 0.03 * math.sin(9 * ph)
            fold = 0.3 * (abs(math.sin(5 * ph)) - 0.6)
            nn = norm((c, -k, s))
            pts.append((r * c, y, r * s, nn[0], nn[1], nn[2], PAPER, fold, False, None))

    for i in range(7):
        a = i / 7 * 2 * math.pi
        sx, sz = 0.025 * math.cos(a), 0.025 * math.sin(a)
        for j in range(40):
            t = j / 39
            pts.append((sx * (1 + 1.2 * t), -0.20 - 0.30 * t, sz * (1 + 1.2 * t),
                        math.cos(a), 0.0, math.sin(a), GREENS, -0.1, True, None))

    by = -0.12
    br = r0 + k * (by - y0) + 0.01
    for j in range(90):
        ph = j / 90 * 2 * math.pi
        for dy in (-0.012, 0.0, 0.012):
            pts.append((br * math.cos(ph), by + dy, br * math.sin(ph),
                        math.cos(ph), 0.0, math.sin(ph), RIBBON, 0.0, False, None))
    knot = (0.0, by, br + 0.01)
    for side in (-1, 1):
        for j in range(70):
            a = j / 70 * 2 * math.pi
            lx = side * (0.07 + 0.07 * math.cos(a))
            ly = 0.04 * math.sin(a) + 0.02 * (0.07 + 0.07 * math.cos(a)) / 0.14
            for fill in (1.0, 0.7):
                pts.append((knot[0] + lx * fill, knot[1] + ly * fill, knot[2] + 0.01,
                            side * 0.3, 0.2, 0.93, RIBBON, 0.1, True, None))
        for j in range(30):
            t = j / 29
            pts.append((knot[0] + side * 0.06 * t, knot[1] - 0.15 * t, knot[2] + 0.015,
                        side * 0.2, 0.0, 0.98, RIBBON, -0.05 + 0.05 * math.sin(t * 9), True, None))
    for dx in (-0.01, 0.0, 0.01):
        pts.append((dx, by, knot[2] + 0.02, 0, 0, 1, RIBBON, 0.2, True, "@"))

    babies = []
    for _ in range(26):
        a = rnd.random() * 2 * math.pi
        el = rnd.uniform(0.28, 1.42)
        rr = rnd.uniform(0.42, 0.62)
        cx0 = rr * math.cos(a) * math.cos(el)
        cy0 = C[1] + rr * math.sin(el)
        cz0 = rr * math.sin(a) * math.cos(el)
        for _ in range(6):
            babies.append((cx0 + rnd.uniform(-0.045, 0.045),
                           cy0 + rnd.uniform(-0.035, 0.045),
                           cz0 + rnd.uniform(-0.045, 0.045),
                           rnd.uniform(0, 6.28)))

    sparkles = []
    for _ in range(30):
        a = rnd.random() * 2 * math.pi
        rr = rnd.uniform(0.75, 0.95)
        sparkles.append((rr * math.cos(a), rnd.uniform(-0.3, 1.0), rr * math.sin(a),
                         rnd.uniform(0, 6.28), rnd.uniform(1.5, 4.0)))

    return pts, flowers, babies, sparkles


def add_burst(bursts, x, y):
    for _ in range(28):
        a = random.uniform(0, 6.28)
        sp = random.uniform(3, 14)
        bursts.append([x, y, 2 * sp * math.cos(a), sp * math.sin(a) - 5,
                       random.uniform(0.7, 1.6), random.choice("♥♥♥*+"),
                       random.choice(HEART_COLORS)])


def update_bursts(bursts, dt):
    for p in bursts:
        p[0] += p[2] * dt
        p[1] += p[3] * dt
        p[3] += 12 * dt
        p[4] -= dt
    bursts[:] = [p for p in bursts if p[4] > 0]


def update_hearts(hearts, dt):
    while len(hearts) < NUM_HEARTS:
        hearts.append([random.random(), 1.0 + random.random(), random.uniform(0.03, 0.08),
                       random.uniform(0, 6.28), random.choice(HEART_COLORS)])
    for h in hearts:
        h[1] -= h[2] * dt
        if h[1] < 0:
            h[0], h[1], h[4] = random.random(), 1.0, random.choice(HEART_COLORS)


def open_input():
    """Returns (poll, restore). poll() gives pending raw input without blocking."""
    try:
        if os.name == "nt":
            import ctypes
            import msvcrt
            k = ctypes.windll.kernel32
            k.GetStdHandle.restype = ctypes.c_void_p
            h = ctypes.c_void_p(k.GetStdHandle(-10))
            old = ctypes.c_ulong()
            if not k.GetConsoleMode(h, ctypes.byref(old)):
                raise OSError
            # VT input on (mouse reports), quick-edit off (it swallows clicks)
            k.SetConsoleMode(h, (old.value | 0x200 | 0x80) & ~0x40)

            def poll():
                s = ""
                while msvcrt.kbhit():
                    s += msvcrt.getwch()
                return s

            return poll, lambda: k.SetConsoleMode(h, old)

        import select
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        tty.setcbreak(fd)

        def poll():
            s = ""
            while select.select([fd], [], [], 0)[0]:
                s += os.read(fd, 1024).decode(errors="ignore")
            return s

        return poll, lambda: termios.tcsetattr(fd, termios.TCSADRAIN, old)
    except Exception:
        return (lambda: ""), (lambda: None)


def render(scene, t, cols, rows, hearts, variant=0, tb=99.0, bursts=(), finale=None, hint=False):
    """tb = seconds since the current flowers started blooming, finale = time the heart appeared."""
    line, _, v_pals, _ = VARIANTS[variant]
    v_pals = v_pals or [PINK, YELLOW, PURPLE]
    grow = -0.55 + t * 0.8  # the bouquet rises from the stems up when it starts
    pts, flowers, babies, sparkles = scene
    chars = [[" "] * cols for _ in range(rows)]
    colors = [[0] * cols for _ in range(rows)]
    zbuf = [[-1e9] * cols for _ in range(rows)]

    view_rows = rows - 2
    scale = max(1.0, min((view_rows - 2) / 1.45, (cols - 2) / 2.7))
    sx_scale = scale * 2.0
    cx = cols / 2
    cy = 1 + 0.78 * scale

    ang = t * SPIN_SPEED
    ca, sa = math.cos(ang), math.sin(ang)
    ct, st = math.cos(TILT), math.sin(TILT)

    def project(x, y, z):
        xr = x * ca - z * sa
        zr = x * sa + z * ca
        yp = y - PIVOT_Y
        yt = yp * ct - zr * st
        zt = yp * st + zr * ct
        f = CAM_DIST / (CAM_DIST - zt)
        return int(cx + xr * f * sx_scale), int(cy - yt * f * scale), zt

    def project_f(x, y, z):
        xr = x * ca - z * sa
        zr = x * sa + z * ca
        yp = y - PIVOT_Y
        yt = yp * ct - zr * st
        zt = yp * st + zr * ct
        f = CAM_DIST / (CAM_DIST - zt)
        return cx + xr * f * sx_scale, cy - yt * f * scale, zt, f

    def plot(col, row, z, ch, color):
        if 0 <= row < view_rows and 0 <= col < cols and z > zbuf[row][col]:
            zbuf[row][col] = z
            chars[row][col] = ch
            colors[row][col] = color

    for x, y, _, phase, color in hearts:
        col = int((x + 0.015 * math.sin(t * 1.2 + phase)) * cols) % cols
        plot(col, int(y * view_rows), -50, "♥", color)

    # petals of the current flower drifting down
    for i in range(NUM_PETALS):
        fall = (t * (0.05 + 0.03 * (i * 7 % 5) / 4) + i * 0.618) % 1.0
        px = (i * 0.381 + 0.03 * math.sin(t * 0.9 + i)) % 1.0
        plot(int(px * cols), int(fall * view_rows), -49, ",'`"[i % 3], v_pals[i % len(v_pals)][-2])

    # the secret ending: a beating heart drawn around the bouquet
    if finale is not None:
        n = 150
        hs = min((view_rows - 2) / 30, (cols - 4) / 66)
        hs *= 1 + 0.05 * max(0.0, math.sin(t * 5)) ** 6
        for j in range(int(n * min(1.0, (t - finale) / 2.5))):
            a = j / n * 2 * math.pi
            hx = 16 * math.sin(a) ** 3
            hy = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            plot(int(cx + hx * hs * 2), int(view_rows / 2 - (hy + 2.5) * hs), -40, "♥",
                 MSG_COLORS[(j + int(t * 8)) % len(MSG_COLORS)])

    for x, y, z, nx, ny, nz, pal, tone, two_sided, override in pts:
        if y > grow:
            continue
        col, row, zt = project(x, y, z)
        nxr = nx * ca - nz * sa
        nzr = nx * sa + nz * ca
        nyt = ny * ct - nzr * st
        nzt = ny * st + nzr * ct
        dot = nxr * LX + nyt * LY + nzt * LZ
        if two_sided and dot < 0:
            dot = -dot * 0.55
        b = 0.25 + 0.75 * max(0.0, dot) + tone
        b = min(0.999, max(0.0, b))
        if override == "P":
            ch = PETAL_SHADE[int(b * len(PETAL_SHADE))]
        else:
            ch = override or SHADE[int(b * len(SHADE))]
        plot(col, row, zt, ch, pal[int(b * len(pal))])

    for i, ((x, y, z), kind, pal, cpal, n_pet, R, seed) in enumerate(flowers):
        g = (tb - 0.13 * i) / 0.6  # flowers pop open one after another
        if g <= 0.02:
            continue
        if g < 1:
            R *= 1 + 2.7 * (g - 1) ** 3 + 1.7 * (g - 1) ** 2
        fx, fy, zt, f = project_f(x, y, z)
        rx, ry = R * f * sx_scale, R * f * scale
        dim = -0.4 * (1 - min(1.0, max(0.0, (zt + 0.6) / 1.2)))
        rot = seed + ang * 0.7
        for row in range(int(fy - ry) - 1, int(fy + ry) + 2):
            dy = (row + 0.5 - fy) / ry
            for col in range(int(fx - rx) - 1, int(fx + rx) + 2):
                dx = (col + 0.5 - fx) / rx
                if kind == "rose":
                    s = math.sqrt(dx * dx + dy * dy)
                    ph = math.atan2(dy, dx) + rot
                    rim = 0.86 + 0.10 * abs(math.cos(2.5 * ph)) + 0.04 * math.sin(7 * ph)
                    if s > rim:
                        continue
                    if s < 0.14:
                        b = 0.18 + 0.25 * (s / 0.14) - 0.12 * dx - 0.15 * dy + dim
                        b = min(0.999, max(0.0, b))
                        plot(col, row, zt + 0.05, "@", pal[int(b * len(pal))])
                        continue
                    # multi-layer spiral petals with crisp lip highlights & deep creases
                    fr = (s * 3.1 - ph / (2 * math.pi) + 0.06 * math.sin(5 * ph)) % 1.0
                    lip = fr ** 1.35
                    b = 0.20 + 0.68 * lip - 0.16 * dx - 0.22 * dy + dim + (0.08 if s > rim - 0.10 else 0.0)
                    b = min(0.999, max(0.0, b))
                    ch = PETAL_SHADE[int(b * len(PETAL_SHADE))]
                    if fr > 0.88:
                        ch = ")" if dx > 0 else "("
                    plot(col, row, zt + 0.04 * (1 - s) + 0.015 * lip, ch, pal[int(b * len(pal))])
                elif kind == "lily":
                    s = math.sqrt(dx * dx + dy * dy)
                    if s > 1.0:
                        continue
                    th = math.atan2(dy, dx) + rot
                    c_in = abs(math.cos(3 * th))
                    c_out = abs(math.cos(3 * (th + math.pi / 6)))
                    in_petal = s <= 0.20 + 0.80 * (c_in ** 1.4)
                    out_petal = s <= 0.16 + 0.76 * (c_out ** 1.55)
                    if s < 0.10:
                        plot(col, row, zt + 0.07, "o", 190)
                        continue
                    # 6 radiating stamens with golden-amber anthers
                    stamen = abs(math.sin(3 * th)) < 0.22
                    if stamen and 0.14 < s < 0.44:
                        plot(col, row, zt + 0.065, "*" if s > 0.35 else "~", 208 if s > 0.35 else 220)
                        continue
                    if not in_petal and not out_petal:
                        continue
                    c = c_in if in_petal else c_out
                    layer_dim = 0.0 if in_petal else -0.18
                    stripe = -0.28 if c > 0.93 and s < 0.82 else 0.0
                    freckle = 0.20 < s < 0.46 and c > 0.55 and int((dx * 17 + dy * 23) * 10) % 7 == 0
                    edge = 0.14 if c < 0.55 else 0.0
                    b = 0.66 - 0.18 * dx - 0.22 * dy + stripe + edge + layer_dim + dim
                    b = min(0.999, max(0.0, b))
                    ch = ":" if freckle else PETAL_SHADE[int(b * len(PETAL_SHADE))]
                    col_idx = pal[0] if freckle else pal[int(b * len(pal))]
                    plot(col, row, zt + (0.045 if in_petal else 0.025) * (1 - s), ch, col_idx)
                elif kind in ("disc", "sun"):
                    core = 0.42 if kind == "sun" else 0.31
                    s = math.sqrt(dx * dx + dy * dy)
                    if s > 1.0:
                        continue
                    if s < core:
                        b = 0.58 - 0.32 * dx - 0.32 * dy + dim
                        b = min(0.999, max(0.0, b))
                        ch = "@" if s < core * 0.45 else ("O" if s < core * 0.78 else "o")
                        plot(col, row, zt + 0.06, ch, cpal[int(b * len(cpal))])
                        continue
                    ph = math.atan2(dy, dx)
                    wave = abs(math.cos(n_pet * (ph + rot) / 2))
                    reach = core + 0.02 + (0.98 - core) * (wave ** 0.58)
                    if s > reach:
                        continue
                    gap = -0.18 if wave < 0.35 else 0.0
                    tip = 0.10 if s > reach - 0.12 else (-0.12 if s < core + 0.08 else 0.0)
                    b = 0.64 - 0.20 * dx - 0.24 * dy + 0.10 * s + gap + tip + dim
                    b = min(0.999, max(0.0, b))
                    plot(col, row, zt + 0.04 * (1 - s),
                         PETAL_SHADE[int(b * len(PETAL_SHADE))], pal[int(b * len(pal))])
                elif kind == "lavender":
                    # tall slender spike of clustered violet florets
                    v = (1 - dy) / 2
                    if v < 0.05 or v > 0.98:
                        continue
                    taper = 0.42 * math.sin(math.pi * v) * (1.0 - 0.25 * v)
                    if abs(dx) > taper + 0.12:
                        continue
                    cluster = math.sin(v * 24 + rot) * math.cos(dx * 16)
                    if abs(dx) > taper and cluster < 0.15:
                        continue
                    if abs(dx) < 0.07 and v < 0.85 and cluster < -0.2:
                        plot(col, row, zt + 0.01, "|", GREENS[3])
                        continue
                    b = 0.50 + 0.35 * cluster - 0.2 * dx + 0.15 * v + dim
                    b = min(0.999, max(0.0, b))
                    ch = "*" if cluster > 0.45 else ("o" if cluster > 0.0 else "+")
                    plot(col, row, zt + 0.035 + 0.015 * cluster, ch, pal[int(b * len(pal))])
                else:
                    v = (1 - dy) / 2
                    if v < 0 or v > 1:
                        continue
                    hw = 0.64 * math.sin(math.pi * 0.5 * min(1.0, v * 1.5 + 0.05))
                    if hw <= 0 or abs(dx) > hw:
                        continue
                    xn = dx / hw
                    if v > 0.72 + 0.28 * math.cos(1.5 * math.pi * xn) ** 2:
                        continue
                    seam = -0.26 if abs(abs(xn) - 0.34) < 0.11 and v > 0.25 else 0.0
                    cup = 0.12 * (1 - xn * xn)
                    b = 0.52 - 0.28 * xn + 0.12 * v + cup + seam + dim
                    b = min(0.999, max(0.0, b))
                    plot(col, row, zt + 0.03 + 0.02 * (1 - abs(xn)),
                         PETAL_SHADE[int(b * len(PETAL_SHADE))], pal[int(b * len(pal))])

    for x, y, z, phase in babies:
        if y > grow:
            continue
        col, row, zt = project(x, y, z)
        star = math.sin(t * 2 + phase) > 0.6
        plot(col, row, zt + 0.02, "*" if star else "·", 231 if star else 255)

    for x, y, z, phase, speed in sparkles:
        col, row, zt = project(x, y, z)
        tw = math.sin(t * speed + phase)
        if tw > 0.85:
            plot(col, row, zt, "*", 231)
        elif tw > 0.4:
            plot(col, row, zt, "+", 225)
        elif tw > 0.0:
            plot(col, row, zt, "·", 218)

    for x, y, _, _, life, ch, color in bursts:
        plot(int(x), int(y), 60, ch if life > 0.3 else "·", color)

    mrow = rows - 2
    start = max(0, (cols - len(MESSAGE)) // 2)
    shift = int(t * 6)
    for i, ch in enumerate(MESSAGE):
        if start + i < cols:
            chars[mrow][start + i] = ch
            colors[mrow][start + i] = MSG_COLORS[(i + shift) % len(MSG_COLORS)]
    # the flower's own line, typed out letter by letter in its color
    hstart = max(0, (cols - len(line)) // 2)
    for i, ch in enumerate(line[:max(0, int(tb * 24))]):
        if hstart + i < cols:
            chars[rows - 1][hstart + i] = ch
            colors[rows - 1][hstart + i] = v_pals[0][-2]
    top = FINALE if finale is not None else "click the flowers" if hint and t > 3.5 else ""
    tstart = max(0, (cols - len(top)) // 2)
    for i, ch in enumerate(top):
        if tstart + i < cols:
            chars[0][tstart + i] = ch
            colors[0][tstart + i] = MSG_COLORS[(i + shift) % len(MSG_COLORS)] if finale is not None else 240

    lines = []
    for r in range(rows):
        rc, rcol = chars[r], colors[r]
        last = -1
        parts = []
        for c in range(cols):
            ch = rc[c]
            if ch != " " and rcol[c] != last:
                last = rcol[c]
                parts.append(f"\033[38;5;{last}m")
            parts.append(ch)
        lines.append("".join(parts))
    return "\033[H" + "\n".join(lines) + RESET


def main():
    global MESSAGE
    if len(sys.argv) > 1:  # python bouquet3d.py Her Name
        MESSAGE = f"for {' '.join(sys.argv[1:])} ♥"
    if os.name == "nt":
        os.system("")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    variant = 0
    scene = build_scene(variant)
    hearts, bursts = [], []
    seen, finale, hint = {0}, None, True
    poll, restore = open_input()
    sys.stdout.write(f"\033[?1049h\033]0;{MESSAGE}\007\033[?25l\033[2J\033[?1000h\033[?1006h")
    start = last = time.perf_counter()
    bloom_at = start + 1.3
    last_size = None
    try:
        while True:
            now = time.perf_counter()
            dt, last = now - last, now
            size = shutil.get_terminal_size((80, 30))
            cols, rows = max(20, size.columns - 1), max(12, size.lines - 1)
            if (cols, rows) != last_size:
                sys.stdout.write("\033[2J")
                last_size = (cols, rows)
            keys = poll()
            if "\x03" in keys:
                break
            for m in CLICK.finditer(keys):
                variant = (variant + 1) % len(VARIANTS)
                scene = build_scene(variant)
                seen.add(variant)
                hint, bloom_at = False, now
                if m[1]:
                    add_burst(bursts, int(m[1]) - 1, int(m[2]) - 1)
                else:
                    add_burst(bursts, cols // 2, rows // 3)
                if finale is None and len(seen) == len(VARIANTS):
                    finale = now - start
            if finale is not None and now - start - finale > 9:  # the big heart lets go
                finale, seen = None, {variant}
            update_hearts(hearts, dt)
            update_bursts(bursts, dt)
            sys.stdout.write(render(scene, now - start, cols, rows, hearts, variant,
                                    now - bloom_at, bursts, finale, hint))
            sys.stdout.flush()
            wait = 1 / FPS - (time.perf_counter() - now)
            if wait > 0:
                time.sleep(wait)
    except KeyboardInterrupt:
        pass
    finally:
        restore()
        sys.stdout.write(RESET + "\033[?1006l\033[?1000l\033[?25h\033[?1049l")
        print("\033[38;5;205m♥\033[0m")


main()
