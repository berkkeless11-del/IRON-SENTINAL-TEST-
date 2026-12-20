# -*- coding: utf-8 -*-
import pygame, math, random
from content import ROSTER, SKINS, MJD

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


def wrap_text(text, f, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if f.size(test)[0] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(surf, text, cx, top_y, max_w, size=30, color=WHITE, shadow=True, align="mid"):
    f = font(size)
    lines = wrap_text(text, f, max_w)
    for i, line in enumerate(lines):
        img = f.render(line, True, color)
        if align == "mid":
            r = img.get_rect(midtop=(cx, top_y + i * (size + 6)))
        else:
            r = img.get_rect(topleft=(cx, top_y + i * (size + 6)))
        if shadow:
            sh = f.render(line, True, (0, 0, 0))
            surf.blit(sh, (r.x + 2, r.y + 2))
        surf.blit(img, r)
    return len(lines) * (size + 6)


# ---------- per-character animation state (blinking, eye drift, talk) ----------

def anim_tick(a, dt, talking):
    a["bt"] = a.get("bt", random.uniform(1, 4)) - dt
    if a["bt"] < 0:
        a["bt"] = random.uniform(2.2, 5.2)
        a["bk"] = 0.12
    a["bk"] = a.get("bk", 0) - dt
    a["lt"] = a.get("lt", random.uniform(.5, 1.6)) - dt
    if a["lt"] < 0:
        a["lt"] = random.uniform(.7, 2.0)
        a["lx"] = random.uniform(-1, 1)
        a["ly"] = random.uniform(-.5, .6)
    k = min(1, dt * 5)
    a["ex"] = a.get("ex", 0) + (a.get("lx", 0) - a.get("ex", 0)) * k
    a["ey"] = a.get("ey", 0) + (a.get("ly", 0) - a.get("ey", 0)) * k
    a["tt"] = a.get("tt", 0) + dt
    a["talking"] = talking


# ---------- portraits (visual-novel style, used in cutscenes) ----------

def draw_portrait(surf, idx, cx, cy, scale, a):
    name, skin, shirt, pants, hair, mil = ROSTER[idx]
    sk = SKINS[skin]
    s = scale
    pygame.draw.rect(surf, shirt, (cx - 175 * s, cy + 70 * s, 350 * s, 170 * s), border_radius=int(28 * s))
    pygame.draw.rect(surf, sk, (cx - 32 * s, cy + 36 * s, 64 * s, 54 * s))
    pygame.draw.ellipse(surf, sk, (cx - 112 * s, cy - 122 * s, 224 * s, 258 * s))
    if mil:
        pygame.draw.rect(surf, (0x2f, 0x3a, 0x22), (cx - 120 * s, cy - 150 * s, 240 * s, 66 * s), border_radius=int(18 * s))
        pygame.draw.rect(surf, (0x1c, 0x24, 0x14), (cx - 120 * s, cy - 92 * s, 240 * s, 14 * s))
    else:
        pygame.draw.ellipse(surf, hair, (cx - 120 * s, cy - 156 * s, 240 * s, 150 * s))
        pygame.draw.ellipse(surf, sk, (cx - 112 * s, cy - 108 * s, 224 * s, 232 * s))
        pygame.draw.ellipse(surf, hair, (cx - 120 * s, cy - 150 * s, 240 * s, 90 * s))
    ex, ey = a.get("ex", 0), a.get("ey", 0)
    for sg in (-1, 1):
        bx0 = cx + sg * 60 * s
        pygame.draw.line(surf, lerp_color(hair, (0, 0, 0), .2) if not mil else (30, 30, 30),
                          (bx0 - 20 * s, cy - 58 * s + ey * 2 * s), (bx0 + 20 * s, cy - 64 * s + ey * 2 * s), max(2, int(4 * s)))
    blink = a.get("bk", 0) > 0
    for sg in (-1, 1):
        ex0, ey0 = cx + sg * 60 * s, cy - 26 * s
        if blink:
            pygame.draw.line(surf, (40, 25, 15), (ex0 - 22 * s, ey0), (ex0 + 22 * s, ey0), max(2, int(4 * s)))
        else:
            pygame.draw.ellipse(surf, WHITE, (ex0 - 24 * s, ey0 - 14 * s, 48 * s, 28 * s))
            ix, iy = ex0 + ex * 9 * s, ey0 + ey * 6 * s
            pygame.draw.circle(surf, (58, 36, 22), (int(ix), int(iy)), int(10 * s))
            pygame.draw.circle(surf, BLACK, (int(ix), int(iy)), int(5 * s))
            pygame.draw.circle(surf, WHITE, (int(ix - 3 * s), int(iy - 3 * s)), max(1, int(2 * s)))
    pygame.draw.line(surf, lerp_color(sk, (0, 0, 0), .25), (cx, cy - 6 * s), (cx - 7 * s, cy + 16 * s), max(2, int(3 * s)))
    mt = (4 + int(7 * max(0, math.sin(a.get("tt", 0) * 9)))) if a.get("talking") else 3
    pygame.draw.ellipse(surf, (110, 55, 55), (cx - 30 * s, cy + 36 * s, 60 * s, mt * s))


def draw_portrait_robot(surf, cx, cy, scale, a, boss=False):
    base = (96, 101, 110) if not boss else (74, 78, 86)
    dark = (22, 24, 28)
    glow = (255, 45, 25)
    s = scale
    pygame.draw.rect(surf, base, (cx - 175 * s, cy + 60 * s, 350 * s, 180 * s))
    for i in range(3):
        pygame.draw.rect(surf, dark, (cx - 150 * s, cy + 70 * s + i * 42 * s, 300 * s, 12 * s))
    pts = [(cx - 95 * s, cy - 15 * s), (cx - 112 * s, cy - 112 * s), (cx - 58 * s, cy - 168 * s),
           (cx + 58 * s, cy - 168 * s), (cx + 112 * s, cy - 112 * s), (cx + 95 * s, cy - 15 * s),
           (cx + 58 * s, cy + 14 * s), (cx - 58 * s, cy + 14 * s)]
    pygame.draw.polygon(surf, base, pts)
    pygame.draw.polygon(surf, dark, pts, max(2, int(4 * s)))
    for i in range(5):
        xx = cx - 70 * s + i * 35 * s
        pygame.draw.line(surf, dark, (xx, cy - 8 * s), (xx, cy + 8 * s), max(1, int(3 * s)))
    blink = a.get("bk", 0) > 0
    ex, ey = a.get("ex", 0), a.get("ey", 0)
    for sg in (-1, 1):
        ex0, ey0 = cx + sg * 46 * s, cy - 72 * s
        if blink:
            pygame.draw.line(surf, dark, (ex0 - 22 * s, ey0), (ex0 + 22 * s, ey0), max(2, int(5 * s)))
        else:
            r = int(24 * s)
            gs = pygame.Surface((r * 5, r * 5), pygame.SRCALPHA)
            pygame.draw.circle(gs, (255, 40, 20, 150), (r * 2, r * 2), r * 2)
            surf.blit(gs, (ex0 - r * 2, ey0 - r * 2))
            pygame.draw.ellipse(surf, glow, (ex0 - 22 * s + ex * 5 * s, ey0 - 10 * s + ey * 4 * s, 44 * s, 20 * s))
            pygame.draw.ellipse(surf, (255, 190, 160), (ex0 - 9 * s + ex * 5 * s, ey0 - 4 * s + ey * 4 * s, 18 * s, 8 * s))
    orb = 160 + int(70 * math.sin(a.get("tt", 0) * 6))
    pygame.draw.circle(surf, (min(255, orb), 70, 20), (int(cx), int(cy + 24 * s)), int(10 * s))


def draw_eyes_closeup(surf, is_robot, skin, a):
    w, h = surf.get_size()
    surf.fill((9, 9, 11))
    cy = h * 0.5
    blink = a.get("bk", 0) > 0
    ex, ey = a.get("ex", 0), a.get("ey", 0)
    if is_robot:
        for sg in (-1, 1):
            ex0, ey0 = w / 2 + sg * 180, cy
            gr = 150
            gs = pygame.Surface((gr * 2, gr * 2), pygame.SRCALPHA)
            pygame.draw.circle(gs, (255, 50, 25, 95), (gr, gr), gr)
            surf.blit(gs, (ex0 - gr, ey0 - gr))
            if blink:
                pygame.draw.line(surf, (24, 24, 28), (ex0 - 95, ey0), (ex0 + 95, ey0), 16)
            else:
                pygame.draw.ellipse(surf, (255, 40, 20), (ex0 - 105 + ex * 22, ey0 - 48 + ey * 16, 210, 96))
                pygame.draw.ellipse(surf, (255, 195, 165), (ex0 - 42 + ex * 22, ey0 - 20 + ey * 16, 84, 42))
        pygame.draw.line(surf, (60, 62, 68), (0, cy + 150), (w, cy + 150), 6)
    else:
        for sg in (-1, 1):
            ex0, ey0 = w / 2 + sg * 165, cy
            pygame.draw.ellipse(surf, lerp_color(skin, (0, 0, 0), .12), (ex0 - 150, ey0 - 115, 300, 240))
            if blink:
                pygame.draw.line(surf, (35, 22, 13), (ex0 - 95, ey0), (ex0 + 95, ey0), 11)
            else:
                pygame.draw.ellipse(surf, WHITE, (ex0 - 105, ey0 - 58, 210, 118))
                ix, iy = ex0 + ex * 36, ey0 + ey * 20
                pygame.draw.circle(surf, (60, 38, 22), (int(ix), int(iy)), 48)
                pygame.draw.circle(surf, BLACK, (int(ix), int(iy)), 23)
                pygame.draw.circle(surf, WHITE, (int(ix - 15), int(iy - 15)), 10)
            pygame.draw.arc(surf, lerp_color(skin, (0, 0, 0), .35), (ex0 - 115, ey0 - 95, 230, 100), 0.25, 2.9, 7)


# ---------- top-down sprites (used in gameplay levels) ----------

def draw_topdown(surf, x, y, ang, phase, body_c, head_c, is_robot=False, scale=1.0, flash=False):
    s = 17 * scale
    if is_robot:
        gs = pygame.Surface((int(s * 7), int(s * 7)), pygame.SRCALPHA)
        pygame.draw.circle(gs, (255, 40, 20, 90), (int(s * 3.5), int(s * 3.5)), int(s * 3.5))
        surf.blit(gs, (x - s * 3.5, y - s * 3.5))
    shadow = pygame.Surface((int(s * 2.2), int(s * 1.1)), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
    surf.blit(shadow, (x - s * 1.1, y + s * 0.5))
    swing = math.sin(phase) * 7 * scale
    perp = ang + 1.5708
    for i, sg in enumerate((-1, 1)):
        lx = x + math.cos(perp) * 8 * scale * sg
        ly = y + math.sin(perp) * 8 * scale * sg
        off = swing * (1 if i == 0 else -1)
        fx = lx + math.cos(ang) * off
        fy = ly + math.sin(ang) * off
        pygame.draw.circle(surf, (26, 26, 30) if not is_robot else (18, 20, 24), (int(fx), int(fy)), int(5 * scale))
    col = (255, 230, 210) if flash else body_c
    pygame.draw.circle(surf, col, (int(x), int(y)), int(s))
    if is_robot:
        pygame.draw.circle(surf, (18, 20, 24), (int(x), int(y)), int(s), max(2, int(2 * scale)))
    hx_, hy_ = x + math.cos(ang) * s * 0.55, y + math.sin(ang) * s * 0.55
    pygame.draw.circle(surf, (255, 235, 220) if flash else head_c, (int(hx_), int(hy_)), int(s * 0.56))
    tip = (hx_ + math.cos(ang) * s * 0.75, hy_ + math.sin(ang) * s * 0.75)
    pygame.draw.line(surf, (255, 70, 40) if is_robot else (30, 30, 34), (hx_, hy_), tip, max(2, int(2.2 * scale)))


def draw_human_td(surf, x, y, ang, phase, idx, scale=1.0, flash=False):
    name, skin, shirt, pants, hair, mil = ROSTER[idx]
    draw_topdown(surf, x, y, ang, phase, shirt, SKINS[skin], False, scale, flash)


def draw_robot_td(surf, x, y, ang, phase, scale=1.0, boss=False, flash=False):
    draw_topdown(surf, x, y, ang, phase, (86, 90, 98) if not boss else (70, 74, 82), (60, 64, 70), True, scale, flash)


# ---------- backgrounds ----------

def vgrad(surf, top, bottom, y0=0, y1=None):
    w, h = surf.get_size()
    if y1 is None:
        y1 = h
    rng = max(1, y1 - y0)
    for y in range(y0, y1, 4):
        t = (y - y0) / rng
        pygame.draw.rect(surf, lerp_color(top, bottom, t), (0, y, w, 4))


def _seeded(seed):
    return random.Random(seed)


_prop_cache = {}
_lamp_glow = None


def lamp_glow():
    global _lamp_glow
    if _lamp_glow is None:
        gs = pygame.Surface((70, 70), pygame.SRCALPHA)
        pygame.draw.circle(gs, (255, 220, 140, 150), (35, 35), 32)
        _lamp_glow = gs
    return _lamp_glow


def _building_surf(r, bw, bh):
    bsurf = pygame.Surface((int(bw), int(bh)))
    bsurf.fill((36, 40, 50))
    rows = max(1, int(bh // 24))
    cols = max(1, int(bw // 20))
    for ry in range(rows):
        for rx in range(cols):
            if r.random() < 0.4:
                pygame.draw.rect(bsurf, (232, 206, 150), (6 + rx * 20, 8 + ry * 24, 10, 12))
    bwins = [(6 + r.randrange(cols) * 20, 8 + r.randrange(rows) * 24) for _ in range(2)]
    return bsurf, bwins


def props_for(bg, w, h):
    if bg in _prop_cache:
        return _prop_cache[bg]
    r = _seeded(hash(bg) & 0xffff)
    props = []
    if bg == "city":
        for gx in range(-2, 3):
            for gz in range(-2, 3):
                cx, cz = gx * 300, gz * 300
                if abs(cx) < 140 and abs(cz) < 140:
                    continue
                for u in range(4):
                    bw = r.uniform(70, 110)
                    bh = r.uniform(160, 420)
                    x0 = cx + (46 if u % 2 else -46)
                    z0 = cz + (46 if u > 1 else -46)
                    bsurf, bwins = _building_surf(r, bw, bh)
                    props.append({"t": "bld", "x": x0, "y": z0, "w": bw, "h": bh, "surf": bsurf, "bwins": bwins})
        for k in (-480, -160, 160, 480):
            for i in range(10):
                props.append({"t": "lamp", "x": k, "y": -600 + i * 140, "w": 0, "h": 0, "r": 0})
    elif bg == "border":
        for i in range(26):
            props.append({"t": "rock", "x": r.uniform(-650, 650), "y": r.uniform(-650, 650),
                           "w": r.uniform(18, 46), "h": 0, "r": 20})
        for i in range(5):
            props.append({"t": "wreck", "x": r.uniform(-500, 500), "y": r.uniform(-500, -300),
                           "w": 60, "h": 34, "r": 36})
    elif bg == "tunnel":
        for i in range(14):
            props.append({"t": "pipe", "x": r.uniform(-600, 600), "y": r.uniform(-600, 600),
                           "w": 26, "h": 0, "r": 16})
    elif bg == "factory":
        for i in range(10):
            props.append({"t": "machine", "x": r.uniform(-550, 550), "y": r.uniform(-550, 550),
                           "w": r.uniform(60, 110), "h": r.uniform(60, 110), "r": 50})
    _prop_cache[bg] = props
    return props


def draw_props(surf, bg, cam, w, h, t):
    for p in props_for(bg, w, h):
        sx, sy = p["x"] - cam[0] + w / 2, p["y"] - cam[1] + h / 2
        if sx < -140 or sx > w + 140 or sy < -140 or sy > h + 140:
            continue
        if p["t"] == "bld":
            surf.blit(p["surf"], (sx - p["w"] / 2, sy - p["h"] / 2))
            blink = int(t * 2 + p["x"]) % 2 == 0
            for (wx, wy) in p.get("bwins", []):
                col = (255, 230, 140) if blink else (40, 45, 55)
                pygame.draw.rect(surf, col, (sx - p["w"] / 2 + wx, sy - p["h"] / 2 + wy, 10, 12))
        elif p["t"] == "lamp":
            pygame.draw.line(surf, (40, 40, 44), (sx, sy), (sx, sy - 46), 4)
            surf.blit(lamp_glow(), (sx - 35, sy - 46 - 35))
            pygame.draw.circle(surf, (255, 230, 160), (int(sx), int(sy - 46)), 5)
        elif p["t"] == "rock":
            pygame.draw.circle(surf, (120, 100, 70), (int(sx), int(sy)), int(p["w"] / 2))
            pygame.draw.circle(surf, (90, 74, 50), (int(sx), int(sy)), int(p["w"] / 2), 2)
        elif p["t"] == "wreck":
            pygame.draw.rect(surf, (60, 58, 50), (sx - p["w"] / 2, sy - p["h"] / 2, p["w"], p["h"]), border_radius=6)
            pygame.draw.rect(surf, (25, 25, 22), (sx - p["w"] / 2, sy - p["h"] / 2, p["w"], p["h"]), 3, border_radius=6)
        elif p["t"] == "pipe":
            pygame.draw.circle(surf, (58, 62, 68), (int(sx), int(sy)), int(p["w"] / 2))
            pygame.draw.circle(surf, (30, 32, 36), (int(sx), int(sy)), int(p["w"] / 2), 3)
        elif p["t"] == "machine":
            blink = int(t * 2 + p["x"]) % 2 == 0
            pygame.draw.rect(surf, (70, 50, 48), (sx - p["w"] / 2, sy - p["h"] / 2, p["w"], p["h"]))
            pygame.draw.rect(surf, (30, 20, 20), (sx - p["w"] / 2, sy - p["h"] / 2, p["w"], p["h"]), 3)
            pygame.draw.circle(surf, (255, 60, 40) if blink else (90, 20, 20), (int(sx), int(sy - p["h"] / 2 + 10)), 5)


def draw_ground(surf, bg, cam, w, h, top, bottom, line_c=None, spacing=140):
    vgrad(surf, top, bottom)
    if line_c:
        ox = -cam[0] % spacing
        oy = -cam[1] % spacing
        for x in range(int(ox - spacing), w + spacing, spacing):
            pygame.draw.line(surf, line_c, (x, 0), (x, h), 1)
        for y in range(int(oy - spacing), h + spacing, spacing):
            pygame.draw.line(surf, line_c, (0, y), (w, y), 1)


BG_PALETTE = {
    "border_dark": ((26, 18, 15), (9, 8, 9), None),
    "home": ((38, 27, 19), (24, 17, 12), None),
    "office": ((22, 27, 36), (14, 16, 22), (34, 40, 52)),
    "city": ((8, 10, 18), (16, 18, 24), (30, 32, 40)),
    "hangar": ((40, 42, 46), (26, 27, 30), (54, 56, 62)),
    "border": ((150, 125, 95), (140, 110, 70), None),
    "factory": ((30, 16, 15), (18, 10, 10), (56, 30, 28)),
    "tunnel": ((10, 11, 13), (5, 6, 7), (36, 38, 42)),
    "containment": ((70, 74, 80), (44, 47, 52), None),
}


def draw_background(surf, bg, t, cam=(0, 0)):
    w, h = surf.get_size()
    top, bottom, grid = BG_PALETTE.get(bg, ((20, 20, 24), (10, 10, 12), None))
    draw_ground(surf, bg, cam, w, h, top, bottom, grid)
    if bg == "home":
        pygame.draw.rect(surf, (52, 36, 24), (0, h - 170, w, 170))
        pygame.draw.rect(surf, (12, 15, 26), (w * .74, h * .12, w * .15, h * .3))
        for i in range(5):
            yy = h * .14 + i * (h * .3 / 5)
            pygame.draw.circle(surf, (215, 205, 165), (int(w * .815), int(yy)), 2)
        flick = 180 + int(35 * math.sin(t * 9))
        pygame.draw.rect(surf, (14, 14, 17), (w * .07, h * .2, w * .22, h * .26))
        pygame.draw.rect(surf, (26, 55, min(255, flick)), (w * .085, h * .225, w * .19, h * .21))
        pygame.draw.rect(surf, (120, 40, 40), (w * .4, h * .74, w * .3, h * .2), border_radius=18)
        pygame.draw.rect(surf, (120, 40, 40), (w * .4, h * .62, w * .3, h * .14), border_radius=18)
    elif bg == "office":
        for i in range(6):
            pygame.draw.line(surf, (50, 58, 72), (w * .1 + i * w * .14, 0), (w * .1 + i * w * .14, h), 2)
        pygame.draw.rect(surf, (18, 20, 26), (w * .3, h * .55, w * .4, h * .3), border_radius=10)
    elif bg == "hangar":
        pygame.draw.rect(surf, (36, 36, 38), (0, h * .78, w, h * .22))
        for i in range(-4, 5):
            x = w / 2 + i * 90 - (cam[0] * .2) % 90
            pygame.draw.line(surf, (190, 150, 10), (x, h * .78), (x + 40, h), 6)
        for i in range(3):
            gx = w * (0.2 + i * 0.3)
            gs = pygame.Surface((260, 260), pygame.SRCALPHA)
            pygame.draw.circle(gs, (255, 250, 210, 70), (130, 130), 125)
            surf.blit(gs, (gx - 130, 20))
    elif bg == "factory":
        for i in range(6):
            blink = int(t * 2 + i) % 3 == 0
            pygame.draw.circle(surf, (255, 50, 40) if blink else (60, 20, 18), (int(w * (.1 + i * .16)), int(h * .08)), 6)
    elif bg == "tunnel":
        ox = -cam[0] * 0.15
        for i in range(-3, 8):
            x = (i * 180 + ox) % (w + 360) - 180
            pygame.draw.circle(surf, (150, 130, 60), (int(x), int(h * .22)), 5)
            gs = pygame.Surface((90, 90), pygame.SRCALPHA)
            pygame.draw.circle(gs, (210, 180, 90, 110), (45, 45), 40)
            surf.blit(gs, (x - 45, h * .22 - 45))
        pygame.draw.rect(surf, (18, 20, 23), (0, 0, w, h * .12))
        pygame.draw.rect(surf, (18, 20, 23), (0, h * .86, w, h * .14))
    elif bg == "containment":
        pygame.draw.rect(surf, (30, 32, 36), (w * .5 - 10, 0, 20, h))
        gs = pygame.Surface((320, 320), pygame.SRCALPHA)
        pygame.draw.circle(gs, (255, 255, 240, 100), (160, 160), 150)
        surf.blit(gs, (w / 2 - 160, -60))
    draw_props(surf, bg, cam, w, h, t)


# ---------- HUD ----------

def draw_hud(surf, hp, objective, extra=""):
    w, h = surf.get_size()
    pygame.draw.rect(surf, (20, 20, 20), (20, 20, 240, 22))
    pct = max(0, hp) / 100
    col = (210, 40, 30) if pct > .3 else (230, 150, 20)
    pygame.draw.rect(surf, col, (20, 20, int(240 * pct), 22))
    pygame.draw.rect(surf, (255, 255, 255), (20, 20, 240, 22), 2)
    draw_text_block(surf, objective + ("  " + extra if extra else ""), 20, 50, w - 40, 26, align="left")


def draw_letterbox(surf, amt):
    w, h = surf.get_size()
    bar = int(h * 0.11 * amt)
    if bar <= 0:
        return
    pygame.draw.rect(surf, (0, 0, 0), (0, 0, w, bar))
    pygame.draw.rect(surf, (0, 0, 0), (0, h - bar, w, bar))


def draw_subtitle(surf, text):
    if not text:
        return
    w, h = surf.get_size()
    size = 28
    f = font(size)
    lines = wrap_text(text, f, w * .78)
    total_h = len(lines) * (size + 6)
    top_y = h - h * 0.11 - 16 - total_h
    draw_text_block(surf, text, w / 2, top_y, w * .78, size)


def draw_chapter_title(surf, text, alpha):
    if alpha <= 0 or not text:
        return
    w, h = surf.get_size()
    f = font(54)
    img = f.render(text, True, WHITE)
    img.set_alpha(int(255 * alpha))
    r = img.get_rect(center=(w / 2, h / 2))
    surf.blit(img, r)
