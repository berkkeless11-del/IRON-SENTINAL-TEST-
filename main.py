# -*- coding: utf-8 -*-
"""Iron Sentinal - 2D masaüstü oyunu (Pygame).
Çalıştırmak için: pip install -r requirements.txt  ardından  python main.py
"""
import os, sys, math, random
import pygame
from content import ROSTER, SKINS, SEQUENCE, MJD
import draw as D

W, H = 1280, 720
FPS = 60
WORLD_R = 760


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def dist(x1, y1, x2, y2):
    return math.hypot(x1 - x2, y1 - y2)


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.state = "MENU"
        self.t = 0.0
        self.menu_t = 0.0
        self.anims = {}
        self.seq_i = 0

    def anim(self, key):
        a = self.anims.get(key)
        if a is None:
            a = {}
            self.anims[key] = a
        return a

    # ---------------- sequence control ----------------
    def start_sequence(self, i):
        self.seq_i = i
        if i >= len(SEQUENCE):
            self.state = "WIN_GAME"
            self.end_t = 0.0
            return
        node = SEQUENCE[i]
        if node["type"] == "cine":
            self.state = "CINE"
            self.cine_node = node
            self.cine_step = 0
            self.cine_timer = 0.0
            if node.get("chapter"):
                self.showing_title = True
                self.title_timer = 2.6
                self.title_text = node["chapter"]
            else:
                self.showing_title = False
        else:
            self.state = "LEVEL"
            self.setup_level(node)

    def next_sequence(self):
        self.start_sequence(self.seq_i + 1)

    # ---------------- level setup ----------------
    def setup_level(self, node):
        self.level = node
        kind = node["kind"]
        self.px, self.py = 0.0, 300.0
        self.pang = -1.5708
        self.pphase = 0.0
        self.hp = 100.0
        self.sd = 0.0
        self.cam = [self.px, self.py]
        self.bullets = []
        self.fx = []
        self.msg = node.get("intro", "")
        self.msg_t = 3.6
        self.points, self.tanks, self.patrols, self.minions = [], [], [], []
        self.boss = None
        self.hit_count = 0
        self.boss_intro_i = -1
        self.boss_intro_t = 0.0
        if kind == "reach":
            self.points = [{"x": p[0], "y": p[1], "text": p[2], "done": False} for p in node["points"]]
        elif kind == "shooter":
            self.tanks = [{"x": p[0], "y": p[1], "hp": 3, "cd": random.uniform(1.6, 3.4), "dead": False}
                          for p in node["tanks"]]
        elif kind == "nodes":
            self.points = [{"x": p[0], "y": p[1], "done": False} for p in node["nodes"]]
            self.patrols = [{"x": p[0], "y": p[1], "ang": random.uniform(0, 6.28), "phase": random.uniform(0, 6),
                              "home": (p[0], p[1])} for p in node["patrols"]]
        elif kind == "boss":
            self.boss = {"x": 0.0, "y": -420.0, "hp": 3, "shield": 0.0, "phase": 0.0}
            self.minions = [{"x": p[0], "y": p[1], "phase": random.uniform(0, 6), "ang": 0.0}
                             for p in node.get("minions", [])]
            self.boss_intro_i = 0
            self.boss_intro_t = 0.0
        self.objective = node.get("objective", "")

    # ---------------- update ----------------
    def update(self, dt, held, pressed):
        self.t += dt
        if self.state == "MENU":
            self.menu_t += dt
            for i in range(len(ROSTER)):
                D.anim_tick(self.anim(("r", i)), dt, False)
            D.anim_tick(self.anim("MJD"), dt, False)
        elif self.state == "CINE":
            self.update_cine(dt, pressed)
        elif self.state == "LEVEL":
            self.update_level(dt, held, pressed)
        elif self.state == "WIN_GAME":
            self.end_t += dt

    def update_cine(self, dt, pressed):
        if getattr(self, "showing_title", False):
            self.title_timer -= dt
            if self.title_timer <= 0 or "enter" in pressed or "space" in pressed:
                self.showing_title = False
            return
        steps = self.cine_node["steps"]
        step = steps[self.cine_step]
        speakers, text, focus = step
        for sp in speakers:
            key = "MJD" if sp == MJD else ("r", sp)
            D.anim_tick(self.anim(key), dt, True)
        self.cine_timer += dt
        dur = max(2.3, 0.052 * len(text))
        if "enter" in pressed or "space" in pressed or self.cine_timer >= dur:
            self.cine_timer = 0.0
            self.cine_step += 1
            if self.cine_step >= len(steps):
                self.next_sequence()

    def update_level(self, dt, held, pressed):
        if self.msg_t > 0:
            self.msg_t -= dt
        self.sd -= dt
        kind = self.level["kind"]
        is_robot_player = kind == "shooter"
        speed = 300 if is_robot_player else 230
        dx = (1 if held["right"] else 0) - (1 if held["left"] else 0)
        dy = (1 if held["down"] else 0) - (1 if held["up"] else 0)
        if dx or dy:
            ln = math.hypot(dx, dy)
            dx, dy = dx / ln, dy / ln
            self.px = clamp(self.px + dx * speed * dt, -WORLD_R, WORLD_R)
            self.py = clamp(self.py + dy * speed * dt, -WORLD_R, WORLD_R)
            self.pang = math.atan2(dy, dx)
            self.pphase += dt * 9
        if is_robot_player:
            alive_tanks = [t for t in self.tanks if not t["dead"]]
            if alive_tanks:
                nearest = min(alive_tanks, key=lambda t: (t["x"] - self.px) ** 2 + (t["y"] - self.py) ** 2)
                self.pang = math.atan2(nearest["y"] - self.py, nearest["x"] - self.px)
        key = "MJD" if is_robot_player else ("r", 0)
        D.anim_tick(self.anim(key), dt, False)
        self.cam[0] += (self.px - self.cam[0]) * min(1, dt * 4)
        self.cam[1] += (self.py - self.cam[1]) * min(1, dt * 4)

        if held.get("fire") and is_robot_player and self.sd <= 0:
            self.sd = 0.18
            self.bullets.append({"x": self.px, "y": self.py, "a": self.pang, "t": 0.0})
        for b in self.bullets:
            b["x"] += math.cos(b["a"]) * 900 * dt
            b["y"] += math.sin(b["a"]) * 900 * dt
            b["t"] += dt
        self.bullets = [b for b in self.bullets if b["t"] < 1.1 and not b.get("used")]

        for f in self.fx:
            f["t"] += dt
        self.fx = [f for f in self.fx if f["t"] < f["life"]]

        if kind == "reach":
            self.upd_reach()
        elif kind == "shooter":
            self.upd_shooter(dt)
        elif kind == "nodes":
            self.upd_nodes(dt, pressed)
        elif kind == "boss":
            self.upd_boss(dt, pressed)

        if self.hp <= 0 and self.state == "LEVEL":
            self.state = "LOSE"

    def upd_reach(self):
        for p in self.points:
            if not p["done"] and dist(self.px, self.py, p["x"], p["y"]) < 46:
                p["done"] = True
                self.msg = p["text"]
                self.msg_t = 3.4
        if all(p["done"] for p in self.points):
            self.next_sequence()

    def upd_shooter(self, dt):
        for tk in self.tanks:
            if tk["dead"]:
                continue
            d = dist(self.px, self.py, tk["x"], tk["y"])
            ang = math.atan2(self.py - tk["y"], self.px - tk["x"])
            if d > 230:
                tk["x"] += math.cos(ang) * 50 * dt
                tk["y"] += math.sin(ang) * 50 * dt
            tk["cd"] -= dt
            if tk["cd"] <= 0 and d < 480:
                tk["cd"] = random.uniform(2.8, 4.2)
                self.hp -= 8
                self.fx.append({"x": self.px, "y": self.py, "t": 0.0, "life": .35, "k": "hit"})
        for b in self.bullets:
            for tk in self.tanks:
                if tk["dead"]:
                    continue
                if dist(b["x"], b["y"], tk["x"], tk["y"]) < 34:
                    tk["hp"] -= 1
                    b["used"] = True
                    self.fx.append({"x": tk["x"], "y": tk["y"], "t": 0.0, "life": .4, "k": "boom"})
                    if tk["hp"] <= 0:
                        tk["dead"] = True
                    break
        if all(tk["dead"] for tk in self.tanks):
            self.next_sequence()

    def upd_nodes(self, dt, pressed):
        for pt in self.patrols:
            pt["phase"] += dt
            hx0, hy0 = pt["home"]
            d = dist(self.px, self.py, pt["x"], pt["y"])
            if d < 240:
                ang = math.atan2(self.py - pt["y"], self.px - pt["x"])
                pt["x"] += math.cos(ang) * 92 * dt
                pt["y"] += math.sin(ang) * 92 * dt
                pt["ang"] = ang
                if d < 40:
                    self.hp -= 24 * dt
            else:
                tx = hx0 + math.sin(pt["phase"] * .5) * 120
                ty = hy0 + math.cos(pt["phase"] * .4) * 120
                ang = math.atan2(ty - pt["y"], tx - pt["x"])
                pt["x"] += math.cos(ang) * 58 * dt
                pt["y"] += math.sin(ang) * 58 * dt
                pt["ang"] = ang
        if "e" in pressed:
            for p in self.points:
                if not p["done"] and dist(self.px, self.py, p["x"], p["y"]) < 60:
                    p["done"] = True
                    self.msg = "Hat kesildi ({}/{})".format(sum(1 for q in self.points if q["done"]), len(self.points))
                    self.msg_t = 2.2
        if all(p["done"] for p in self.points):
            self.next_sequence()

    def upd_boss(self, dt, pressed):
        b = self.boss
        if self.boss_intro_i >= 0:
            self.boss_intro_t += dt
            lines = self.level["intro_lines"]
            if self.boss_intro_t > 2.6 or "enter" in pressed or "space" in pressed:
                self.boss_intro_t = 0.0
                self.boss_intro_i += 1
                if self.boss_intro_i >= len(lines):
                    self.boss_intro_i = -1
            return
        b["shield"] -= dt
        b["phase"] += dt
        d = dist(self.px, self.py, b["x"], b["y"])
        if d > 170:
            ang = math.atan2(self.py - b["y"], self.px - b["x"])
            b["x"] += math.cos(ang) * 38 * dt
            b["y"] += math.sin(ang) * 38 * dt
        if "e" in pressed and d < 130 and b["shield"] <= 0:
            b["shield"] = 1.8
            self.hit_count += 1
            self.fx.append({"x": b["x"], "y": b["y"], "t": 0.0, "life": .5, "k": "boom"})
            self.msg = "Koruyucu panel aşınıyor: {}/3".format(self.hit_count)
            self.msg_t = 2.0
        if d < 55:
            self.hp -= 20 * dt
        for m in self.minions:
            m["phase"] += dt
            dm = dist(self.px, self.py, m["x"], m["y"])
            ang = math.atan2(self.py - m["y"], self.px - m["x"])
            m["ang"] = ang
            if dm < 320:
                m["x"] += math.cos(ang) * 108 * dt
                m["y"] += math.sin(ang) * 108 * dt
                if dm < 42:
                    self.hp -= 22 * dt
        if self.hit_count >= 3:
            self.next_sequence()

    # ---------------- draw ----------------
    def draw(self):
        s = self.screen
        s.fill((0, 0, 0))
        if self.state == "MENU":
            self.draw_menu(s)
        elif self.state == "CINE":
            self.draw_cine(s)
        elif self.state == "LEVEL":
            self.draw_level(s)
        elif self.state == "LOSE":
            self.draw_level(s)
            self.draw_overlay(s, "GÖREV BAŞARISIZ", "R: yeniden dene")
        elif self.state == "WIN_GAME":
            self.draw_end(s)

    def draw_menu(self, s):
        D.draw_background(s, "hangar", self.menu_t, (0, 0))
        f = D.font(80)
        title = f.render("IRON SENTİNAL", True, (232, 51, 42))
        s.blit(title, title.get_rect(center=(W / 2, 108)))
        D.draw_text_block(s, "Bir fikir, bir robot ve kontrolden çıkan bir koruma emri.", W / 2, 168, W * .7, 24)
        row = (self.menu_t * 42) % (len(ROSTER) * 92)
        for i in range(len(ROSTER)):
            x = 70 + i * 92 - row
            if -90 < x < W - 170:
                D.draw_portrait(s, i, x, 430, 0.26, self.anim(("r", i)))
        D.draw_portrait_robot(s, W - 140, 430, 0.5, self.anim("MJD"))
        D.draw_text_block(s, "Ok tuşları / WASD: hareket   SPACE: ateş (MJD-04)   E: etkileşim   ENTER: atla",
                           W / 2, H - 66, W * .85, 22)
        pulse = 1 + 0.08 * math.sin(self.menu_t * 4)
        D.draw_text_block(s, "ENTER ile başla", W / 2, H - 112, W * .6, int(30 * pulse), color=(255, 220, 60))

    def draw_cine(self, s):
        node = self.cine_node
        if getattr(self, "showing_title", False):
            s.fill((6, 6, 7))
            alpha = clamp(self.title_timer, 0, 1) if self.title_timer < 1 else 1
            D.draw_chapter_title(s, self.title_text, alpha)
            return
        step = node["steps"][self.cine_step]
        speakers, text, focus = step
        D.draw_background(s, node["bg"], self.t, (0, 0))
        if focus == "eyes" and speakers:
            sp = speakers[0]
            if sp == MJD:
                D.draw_eyes_closeup(s, True, None, self.anim("MJD"))
            else:
                _, skin, _s, _p, _h, _m = ROSTER[sp]
                D.draw_eyes_closeup(s, False, SKINS[skin], self.anim(("r", sp)))
        else:
            n = len(speakers)
            for i, sp in enumerate(speakers[:2]):
                cx = W / 2 if n == 1 else (W * .33 if i == 0 else W * .67)
                if sp == MJD:
                    D.draw_portrait_robot(s, cx, H * .40, 1.0, self.anim("MJD"))
                else:
                    D.draw_portrait(s, sp, cx, H * .40, 1.0, self.anim(("r", sp)))
        D.draw_letterbox(s, 1.0)
        D.draw_subtitle(s, text)
        f = D.font(20)
        hint = f.render("ENTER: devam / atla", True, (230, 230, 230))
        s.blit(hint, (W - hint.get_width() - 18, H - 30))

    def draw_level(self, s):
        D.draw_background(s, self.level["bg"], self.t, self.cam)
        w, h = s.get_size()
        ox, oy = w / 2 - self.cam[0], h / 2 - self.cam[1]
        kind = self.level["kind"]
        ents = []
        if kind == "reach":
            for p in self.points:
                if not p["done"]:
                    ents.append((p["y"], "pt", p))
        elif kind == "nodes":
            for p in self.points:
                if not p["done"]:
                    ents.append((p["y"], "node", p))
            for pt in self.patrols:
                ents.append((pt["y"], "patrol", pt))
        elif kind == "shooter":
            for tk in self.tanks:
                if not tk["dead"]:
                    ents.append((tk["y"], "tank", tk))
        elif kind == "boss":
            ents.append((self.boss["y"], "boss", self.boss))
            for m in self.minions:
                ents.append((m["y"], "minion", m))
        is_robot_player = kind == "shooter"
        ents.append((self.py, "player", None))
        ents.sort(key=lambda e: e[0])
        for _, k, obj in ents:
            if k == "pt":
                x, y = obj["x"] + ox, obj["y"] + oy
                pulse = 10 + 4 * math.sin(self.t * 4)
                pygame.draw.circle(s, (60, 210, 255), (int(x), int(y)), int(18 + pulse), 3)
                pygame.draw.circle(s, (60, 210, 255), (int(x), int(y)), 6)
            elif k == "node":
                x, y = obj["x"] + ox, obj["y"] + oy
                blink = int(self.t * 3) % 2 == 0
                pygame.draw.rect(s, (60, 64, 70), (x - 16, y - 20, 32, 40), border_radius=4)
                pygame.draw.rect(s, (255, 210, 40) if blink else (120, 100, 20), (x - 9, y - 10, 18, 10))
                pygame.draw.rect(s, (30, 32, 36), (x - 16, y - 20, 32, 40), 2, border_radius=4)
            elif k == "patrol":
                D.draw_robot_td(s, obj["x"] + ox, obj["y"] + oy, obj.get("ang", 0.0), obj["phase"] * 6, 1.0)
            elif k == "tank":
                x, y = obj["x"] + ox, obj["y"] + oy
                ang = math.atan2(self.py - obj["y"], self.px - obj["x"])
                pygame.draw.rect(s, (74, 80, 62), (x - 30, y - 22, 60, 44), border_radius=6)
                pygame.draw.rect(s, (46, 50, 40), (x - 30, y - 22, 60, 44), 3, border_radius=6)
                pygame.draw.circle(s, (54, 58, 46), (int(x), int(y)), 16)
                pygame.draw.line(s, (54, 58, 46), (x, y), (x + math.cos(ang) * 34, y + math.sin(ang) * 34), 7)
            elif k == "boss":
                ang = math.atan2(self.py - obj["y"], self.px - obj["x"])
                D.draw_robot_td(s, obj["x"] + ox, obj["y"] + oy, ang, obj["phase"] * 5, 1.9, boss=True,
                                 flash=obj["shield"] > 0)
            elif k == "minion":
                D.draw_robot_td(s, obj["x"] + ox, obj["y"] + oy, obj.get("ang", 0.0), obj["phase"] * 6, 1.1)
            elif k == "player":
                if is_robot_player:
                    D.draw_robot_td(s, self.px + ox, self.py + oy, self.pang, self.pphase, 1.3)
                else:
                    D.draw_human_td(s, self.px + ox, self.py + oy, self.pang, self.pphase, 0, 1.1)
        for b in self.bullets:
            pygame.draw.line(s, (255, 150, 40), (b["x"] + ox, b["y"] + oy),
                              (b["x"] + ox - math.cos(b["a"]) * 16, b["y"] + oy - math.sin(b["a"]) * 16), 4)
        for f in self.fx:
            k = f["t"] / f["life"]
            r = int(10 + 50 * k)
            alpha = max(0, 255 - int(255 * k))
            gs = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            col = (255, 160, 60, alpha) if f["k"] == "boom" else (220, 30, 30, alpha)
            pygame.draw.circle(gs, col, (r, r), r)
            s.blit(gs, (f["x"] + ox - r, f["y"] + oy - r))

        D.draw_hud(s, self.hp, self.objective)
        if self.msg_t > 0:
            D.draw_text_block(s, self.msg, w / 2, h - 96, w * .78, 24)
        if kind == "boss" and self.boss_intro_i >= 0:
            sp, tx = self.level["intro_lines"][self.boss_intro_i]
            gs = pygame.Surface((w, h), pygame.SRCALPHA)
            gs.fill((0, 0, 0, 140))
            s.blit(gs, (0, 0))
            if sp:
                if sp[0] == MJD:
                    D.draw_portrait_robot(s, w / 2, h * .40, 1.0, self.anim("MJD"), boss=True)
                else:
                    D.draw_portrait(s, sp[0], w / 2, h * .40, 1.0, self.anim(("r", sp[0])))
            D.draw_subtitle(s, tx)
            f = D.font(20)
            hint = f.render("ENTER: devam", True, (230, 230, 230))
            s.blit(hint, (w - hint.get_width() - 18, h - 30))

    def draw_overlay(self, s, title, sub):
        gs = pygame.Surface((W, H), pygame.SRCALPHA)
        gs.fill((0, 0, 0, 170))
        s.blit(gs, (0, 0))
        f = D.font(64)
        img = f.render(title, True, (232, 51, 42))
        s.blit(img, img.get_rect(center=(W / 2, H / 2 - 20)))
        D.draw_text_block(s, sub, W / 2, H / 2 + 40, W * .6, 26)

    def draw_end(self, s):
        D.draw_background(s, "containment", self.t, (0, 0))
        gs = pygame.Surface((W, H), pygame.SRCALPHA)
        gs.fill((0, 0, 0, int(min(1.0, self.end_t / 2) * 200)))
        s.blit(gs, (0, 0))
        f = D.font(50)
        img = f.render("SON", True, (255, 255, 255))
        s.blit(img, img.get_rect(center=(W / 2, H / 2 - 60)))
        D.draw_text_block(s, "Berk sorumluluğunu kabul etti. Koruma, herkesin yerine karar vermek değildir.",
                           W / 2, H / 2, W * .65, 26)
        D.draw_text_block(s, "ENTER: yeniden oyna", W / 2, H / 2 + 90, W * .5, 24, color=(255, 220, 60))


def held_state():
    k = pygame.key.get_pressed()
    return {
        "left": bool(k[pygame.K_a] or k[pygame.K_LEFT]),
        "right": bool(k[pygame.K_d] or k[pygame.K_RIGHT]),
        "up": bool(k[pygame.K_w] or k[pygame.K_UP]),
        "down": bool(k[pygame.K_s] or k[pygame.K_DOWN]),
        "fire": bool(k[pygame.K_SPACE]),
    }


def run(headless_frames=None, scripted=None):
    """scripted(frame_i, game) -> dict(held) | None  -- for automated testing only."""
    pygame.init()
    pygame.display.set_caption("Iron Sentinal")
    screen = pygame.display.set_mode((W, H))
    clock = pygame.time.Clock()
    game = Game(screen)
    frame_i = 0
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        pressed = set()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_RETURN:
                    pressed.add("enter")
                elif event.key == pygame.K_SPACE:
                    pressed.add("space")
                elif event.key == pygame.K_e:
                    pressed.add("e")
                elif event.key == pygame.K_r:
                    pressed.add("r")
        held = held_state()
        if scripted is not None:
            extra_held, extra_pressed = scripted(frame_i, game)
            if extra_held:
                held.update(extra_held)
            if extra_pressed:
                pressed |= extra_pressed

        game.update(dt, held, pressed)
        if game.state == "MENU" and ("enter" in pressed or "space" in pressed):
            game.start_sequence(0)
        elif game.state == "LOSE" and "r" in pressed:
            game.start_sequence(game.seq_i)
        elif game.state == "WIN_GAME" and "enter" in pressed:
            game.state = "MENU"
            game.menu_t = 0.0
        game.draw()
        pygame.display.flip()

        frame_i += 1
        if headless_frames is not None and frame_i >= headless_frames:
            running = False

    pygame.quit()


if __name__ == "__main__":
    run()
