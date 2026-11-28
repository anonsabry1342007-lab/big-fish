import math
import random
import sys

import pygame

W, H = 800, 560
START_R, LEVEL_R = 16, 52
OUT = (20, 28, 60)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Big Fish")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)
big = pygame.font.SysFont(None, 72)
FX = pygame.Surface((W, H), pygame.SRCALPHA)

# ---------- أنواع الأسماك ----------
SMALL = [
    dict(body=(70, 140, 235), belly=(150, 205, 255), fin=(255, 215, 60)),
    dict(body=(255, 210, 60), belly=(255, 240, 160), fin=(255, 150, 40), pattern="spots", stripe=(230, 150, 30)),
    dict(body=(90, 200, 110), belly=(190, 240, 170), fin=(40, 150, 80), pattern="spots", stripe=(50, 150, 80)),
    dict(body=(240, 120, 175), belly=(255, 195, 220), fin=(200, 70, 130)),
]
MID = [
    dict(body=(255, 140, 40), belly=(255, 195, 110), fin=(255, 105, 20), pattern="stripes", stripe=(255, 255, 255)),
    dict(body=(150, 90, 215), belly=(205, 165, 245), fin=(105, 55, 170), pattern="stripes", stripe=(235, 210, 255)),
    dict(body=(40, 185, 195), belly=(150, 235, 235), fin=(20, 130, 150), pattern="spots", stripe=(20, 120, 140)),
]
BIG = [
    dict(body=(205, 70, 65), belly=(245, 155, 135), fin=(150, 40, 45), pattern="spots", stripe=(255, 205, 185)),
    dict(body=(80, 85, 170), belly=(160, 170, 235), fin=(50, 55, 120), pattern="stripes", stripe=(190, 195, 255)),
]
SHARK = dict(body=(115, 130, 150), belly=(228, 233, 242), fin=(80, 92, 112), shark=True)
PLAYER = dict(body=(255, 170, 40), belly=(255, 232, 140), fin=(60, 150, 230), pattern="stripes", stripe=(255, 255, 255))


def ell(cx, cy, r, d, x0, y0, x1, y1, color, width=0):
    ax, ay, bx, by = cx + d * x0 * r, cy + y0 * r, cx + d * x1 * r, cy + y1 * r
    rect = pygame.Rect(int(min(ax, bx)), int(min(ay, by)), max(2, int(abs(bx - ax))), max(2, int(abs(by - ay))))
    pygame.draw.ellipse(screen, color, rect, width)


def draw_fish(cx, cy, r, d, sp, t, phase=0.0, angry=False, flash=False):
    L = lambda x, y: (cx + d * x * r, cy + y * r)
    col = lambda c: (255, 255, 255) if flash else c
    ow = 2 if r < 14 else 3
    w = math.sin(t * 0.25 + phase) * 0.28
    shark = sp.get("shark")
    tail = [(-0.85, 0), (-1.8, -0.9 + w), (-1.5, w * 0.5), (-1.8, 0.9 + w)] if shark else \
           [(-0.85, 0), (-1.7, -0.7 + w), (-1.4, w * 0.5), (-1.7, 0.7 + w)]
    dorsal = [(-0.3, -0.7), (0.05, -1.6 if shark else -1.2), (0.6, -0.65)]
    pelvic = [(0.0, 0.65), (-0.35, 1.1), (0.45, 0.75)]
    for pts in (tail, dorsal, pelvic):
        poly = [L(*p) for p in pts]
        pygame.draw.polygon(screen, col(sp["fin"]), poly)
        pygame.draw.polygon(screen, OUT, poly, ow)
    ell(cx, cy, r, d, -1.15, -0.8, 1.15, 0.8, col(sp["body"]))
    ell(cx, cy, r, d, -0.85, 0.08, 0.95, 0.72, col(sp["belly"]))
    pat = sp.get("pattern")
    if pat == "stripes" and not flash:
        for x0 in (-0.55, -0.05, 0.45):
            h = 0.76 * math.sqrt(max(0, 1 - (x0 / 1.15) ** 2))
            pygame.draw.line(screen, sp["stripe"], L(x0, -h), L(x0, h), max(2, int(0.2 * r)))
    elif pat == "spots" and not flash:
        for x0, y0, s in ((-0.45, -0.3, 0.15), (0.0, -0.45, 0.11), (-0.15, 0.05, 0.14), (0.3, -0.05, 0.1)):
            pygame.draw.circle(screen, sp["stripe"], L(x0, y0), max(1, int(s * r)))
    ell(cx, cy, r, d, -0.75, -0.7, 0.15, -0.42, col(tuple(min(255, c + 70) for c in sp["body"])))   # لمعة
    ell(cx, cy, r, d, -1.15, -0.8, 1.15, 0.8, OUT, ow)
    ex, er = L(0.62, -0.2), max(3, int(0.36 * r))
    pygame.draw.circle(screen, (255, 255, 255), ex, er)
    pygame.draw.circle(screen, OUT, ex, er, 2)
    pygame.draw.circle(screen, OUT, (ex[0] + d * er * 0.3, ex[1] + 1), max(2, int(er * 0.55)))
    pygame.draw.circle(screen, (255, 255, 255), (ex[0] + d * er * 0.1, ex[1] - er * 0.25), max(1, int(er * 0.2)))
    if angry:
        pygame.draw.line(screen, OUT, L(0.3, -0.7), L(0.98, -0.38), max(2, int(0.13 * r)))
        mouth = [L(1.14, 0.0), L(0.85, 0.2), L(1.14, 0.42)]
        pygame.draw.polygon(screen, (120, 20, 35), mouth)
        pygame.draw.polygon(screen, (255, 255, 255), [L(1.1, 0.03), L(1.0, 0.14), L(0.93, 0.05)])
        pygame.draw.polygon(screen, (255, 255, 255), [L(1.1, 0.4), L(1.0, 0.28), L(0.93, 0.37)])
        pygame.draw.polygon(screen, OUT, mouth, 2)
    else:
        pygame.draw.line(screen, OUT, L(1.12, 0.2), L(0.92, 0.28), 2)


def draw_jelly(x, y, r, t):
    x, y = int(x), int(y)
    for i in range(-3, 4):
        sway = math.sin(t * 0.12 + i) * 5
        pygame.draw.line(screen, (225, 150, 235), (x + i * r * 0.3, y), (x + i * r * 0.3 + sway, y + r * 1.7), 3)
    pygame.draw.ellipse(screen, (240, 150, 220), (x - r, y - r, r * 2, r * 1.6))
    pygame.draw.rect(screen, (240, 150, 220), (x - r, y - r * 0.2, r * 2, r * 0.5))
    pygame.draw.ellipse(screen, (255, 210, 245), (x - r * 0.6, y - r * 0.85, r * 0.9, r * 0.5))
    pygame.draw.ellipse(screen, OUT, (x - r, y - r, r * 2, r * 1.6), 3)
    pygame.draw.circle(screen, OUT, (x - r // 3, y - r // 4), 3)
    pygame.draw.circle(screen, OUT, (x + r // 3, y - r // 4), 3)


def outlined(text, f, color, center):
    t = f.render(text, True, color)
    o = f.render(text, True, OUT)
    r = t.get_rect(center=center)
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2), (-2, -2)):
        screen.blit(o, r.move(dx, dy))
    screen.blit(t, r)


# ---------- الخلفية (بتترسم مرة واحدة) ----------
def branch(s, x, y, ang, length, depth, col, wid):
    if depth == 0:
        pygame.draw.circle(s, tuple(min(255, c + 50) for c in col), (int(x), int(y)), wid + 2)
        return
    x2, y2 = x + math.cos(ang) * length, y + math.sin(ang) * length
    pygame.draw.line(s, col, (x, y), (x2, y2), wid)
    branch(s, x2, y2, ang - 0.45, length * 0.72, depth - 1, col, max(2, wid - 2))
    branch(s, x2, y2, ang + 0.45, length * 0.72, depth - 1, col, max(2, wid - 2))


def build_bg():
    rnd = random.Random(7)
    s = pygame.Surface((W, H))
    for y in range(H):
        k = y / H
        s.fill((int(70 - 55 * k), int(205 - 125 * k), int(228 - 90 * k)), (0, y, W, 1))
    for x, y, rx, ry in ((90, H - 90, 110, 70), (340, H - 80, 90, 55), (640, H - 95, 130, 80), (790, H - 70, 70, 50)):
        pygame.draw.ellipse(s, (45, 105, 160), (x - rx, y - ry, rx * 2, ry * 2))
        pygame.draw.ellipse(s, (70, 135, 190), (x - rx + 12, y - ry + 8, rx, ry))
    for x, col in ((60, (240, 110, 145)), (250, (255, 150, 60)), (470, (185, 100, 225)), (700, (240, 110, 145))):
        branch(s, x, H - 50, -math.pi / 2, 42, 4, col, 8)
    for x in (160, 560):                                              # مروحة بحرية
        for a in range(-60, 61, 12):
            e = (x + math.sin(math.radians(a)) * 60, H - 55 - math.cos(math.radians(a)) * 80)
            pygame.draw.line(s, (240, 190, 70), (x, H - 50), e, 3)
        pygame.draw.circle(s, (255, 215, 100), (x, H - 130), 5)
    pts = [(x, H - 55 + math.sin(x / 60) * 8) for x in range(0, W + 20, 20)] + [(W, H), (0, H)]
    pygame.draw.polygon(s, (238, 216, 152), pts)
    pygame.draw.lines(s, (210, 185, 120), False, pts[:-2], 3)
    for _ in range(40):
        x, y = rnd.randint(0, W), rnd.randint(H - 40, H - 5)
        pygame.draw.ellipse(s, (215, 190, 125), (x, y, rnd.randint(6, 16), rnd.randint(4, 8)))
    for x in (110, 400, 620):                                         # شقائق النعمان
        pygame.draw.ellipse(s, (150, 70, 170), (x - 22, H - 38, 44, 18))
        for a in range(-5, 6):
            pygame.draw.line(s, (235, 120, 190), (x + a * 4, H - 32), (x + a * 6, H - 62 - rnd.randint(0, 10)), 3)
    return s


BG = build_bg()
RAYS = [(random.randint(-100, W), random.randint(40, 90), random.uniform(0.1, 0.35)) for _ in range(6)]
BUBBLES = [[random.randint(0, W), random.randint(0, H), random.randint(2, 6), random.uniform(0.3, 1.2)] for _ in range(30)]
WEEDS = [(x, random.randint(60, 130)) for x in (30, 200, 330, 520, 760)]


class Enemy:
    def __init__(self, pr, level):
        x = random.random()
        if x < 0.60:
            self.r, self.sp = pr * random.uniform(0.35, 0.9), random.choice(SMALL)
        elif x < 0.78:
            self.r, self.sp = pr * random.uniform(0.92, 1.12), random.choice(MID)
        else:
            self.r = pr * random.uniform(1.25, 2.2)
            self.sp = SHARK if self.r > pr * 1.8 else random.choice(BIG)
        self.r = max(7, min(self.r, 120))
        self.d = random.choice([-1, 1])
        self.x = -self.r * 2 if self.d > 0 else W + self.r * 2
        self.y = random.randint(40, H - 80)
        self.v = random.uniform(1.0, 2.6) + level * 0.15
        self.phase = random.random() * 6

    def update(self, t):
        self.x += self.d * self.v
        self.y += math.sin(t / 25 + self.phase) * 0.4

    def alive(self):
        return -self.r * 3 < self.x < W + self.r * 3


class Jelly:
    def __init__(self):
        self.x, self.y = random.randint(100, W - 100), random.randint(80, H - 200)
        self.vy, self.r = random.choice([-0.6, 0.6]), 24

    def update(self):
        self.y += self.vy
        if self.y < 70 or self.y > H - 170:
            self.vy *= -1


class Game:
    def __init__(self):
        self.x, self.y = W / 2, H / 2
        self.vx = self.vy = 0.0
        self.d = 1
        self.r = START_R
        self.level, self.score, self.lives = 1, 0, 3
        self.fish, self.pops, self.bub = [], [], []
        self.inv = self.stun = self.stun_cd = 0
        self.t = 0
        self.over = False
        self.jellies = []

    def new_level(self):
        self.level += 1
        self.score += 200
        self.r = START_R
        self.fish.clear()
        self.jellies = [Jelly() for _ in range(min(3, self.level - 1))]
        self.pops.append([W / 2, H / 2, f"LEVEL {self.level}!", 90])

    def burst(self, x, y, n=8):
        for _ in range(n):
            a = random.uniform(0, 6.28)
            self.bub.append([x, y, math.cos(a) * 1.4, math.sin(a) * 1.4 - 0.5, 30, random.randint(2, 5)])

    def update(self, keys):
        self.t += 1
        for b in BUBBLES:
            b[1] -= b[3]
            if b[1] < -10:
                b[0], b[1] = random.randint(0, W), H + 10
        tx = keys[pygame.K_RIGHT] + keys[pygame.K_d] - keys[pygame.K_LEFT] - keys[pygame.K_a]
        ty = keys[pygame.K_DOWN] + keys[pygame.K_s] - keys[pygame.K_UP] - keys[pygame.K_w]
        speed = max(3.2, 6.2 - self.r * 0.04)
        if self.stun:
            ax = ay = 0
        elif tx or ty:
            n = math.hypot(tx, ty)
            ax, ay = tx / n * speed, ty / n * speed
        else:
            mx, my = pygame.mouse.get_pos()
            dx, dy = mx - self.x, my - self.y
            dist = math.hypot(dx, dy)
            k = min(1, dist / 80)
            ax, ay = (dx / dist * speed * k, dy / dist * speed * k) if dist > 3 else (0, 0)
        self.vx += (ax - self.vx) * 0.15
        self.vy += (ay - self.vy) * 0.15
        self.x = max(self.r, min(W - self.r, self.x + self.vx))
        self.y = max(self.r, min(H - self.r - 20, self.y + self.vy))
        if abs(self.vx) > 0.3:
            self.d = 1 if self.vx > 0 else -1
        self.inv, self.stun, self.stun_cd = max(0, self.inv - 1), max(0, self.stun - 1), max(0, self.stun_cd - 1)
        if self.t % 28 == 0 and len(self.fish) < 12 + self.level:
            self.fish.append(Enemy(self.r, self.level))
        for j in self.jellies:
            j.update()
            if not self.stun_cd and math.hypot(j.x - self.x, j.y - self.y) < j.r + self.r * 0.7:
                self.stun, self.stun_cd = 60, 150
                self.burst(self.x, self.y, 10)
                self.pops.append([self.x, self.y - 30, "Zap!", 40])
        for e in self.fish[:]:
            e.update(self.t)
            if not e.alive():
                self.fish.remove(e)
                continue
            if math.hypot(e.x - self.x, e.y - self.y) < (e.r + self.r) * 0.75:
                if e.r < self.r * 0.95:
                    self.fish.remove(e)
                    pts = int(e.r)
                    self.score += pts
                    self.r = math.sqrt(self.r ** 2 + e.r ** 2 * 0.5)
                    self.pops.append([e.x, e.y, f"+{pts}", 40])
                    self.burst(e.x, e.y)
                    if self.r >= LEVEL_R:
                        self.new_level()
                        break
                elif e.r > self.r * 1.05 and self.inv == 0:
                    self.lives -= 1
                    self.r = max(START_R, self.r * 0.8)
                    self.inv = 120
                    self.fish.remove(e)
                    self.burst(self.x, self.y, 14)
                    if self.lives <= 0:
                        self.over = True
        for p in self.pops:
            p[1] -= 0.8
            p[3] -= 1
        self.pops = [p for p in self.pops if p[3] > 0]
        for b in self.bub:
            b[0] += b[2]
            b[1] += b[3]
            b[4] -= 1
        self.bub = [b for b in self.bub if b[4] > 0]

    def draw(self):
        screen.blit(BG, (0, 0))
        FX.fill((0, 0, 0, 0))
        for i, (x0, w, sp) in enumerate(RAYS):
            x = (x0 + self.t * sp) % (W + 300) - 150
            pygame.draw.polygon(FX, (255, 255, 255, 26 + int(10 * math.sin(self.t / 60 + i))),
                                [(x, 0), (x + w, 0), (x + w - 230, H), (x - 230, H)])
        screen.blit(FX, (0, 0))
        for x, h in WEEDS:
            for i in range(0, h, 8):
                sway = math.sin(self.t / 30 + x + i / 20) * (3 + i / 12)
                pygame.draw.circle(screen, (30, 150, 85), (int(x + sway), H - 30 - i), 7)
                pygame.draw.circle(screen, (70, 190, 110), (int(x + sway) - 2, H - 32 - i), 4)
        for b in BUBBLES:
            pygame.draw.circle(screen, (200, 240, 255), (int(b[0]), int(b[1])), b[2], 1)
        for j in self.jellies:
            draw_jelly(j.x, j.y, j.r, self.t)
        for e in self.fish:
            draw_fish(e.x, e.y, e.r, e.d, e.sp, self.t, e.phase, angry=e.r > self.r * 1.05)
        if not (self.inv and (self.inv // 6) % 2):
            draw_fish(self.x, self.y, self.r, self.d, PLAYER, self.t, 0, flash=bool(self.stun and self.t % 6 < 3))
        for b in self.bub:
            pygame.draw.circle(screen, (225, 248, 255), (int(b[0]), int(b[1])), b[5], 2)
        for x, y, txt, life in self.pops:
            outlined(txt, font, (255, 255, 255), (int(x), int(y)))
        # الواجهة
        panel = pygame.Surface((250, 62), pygame.SRCALPHA)
        pygame.draw.rect(panel, (10, 30, 70, 140), panel.get_rect(), border_radius=14)
        screen.blit(panel, (8, 8))
        outlined(f"Score {self.score}", font, (255, 255, 255), (80, 26))
        outlined(f"Lv {self.level}", font, (255, 230, 120), (210, 26))
        for i in range(self.lives):
            draw_fish(30 + i * 36, 52, 8, 1, PLAYER, self.t)
        bw = 220
        pygame.draw.rect(screen, (10, 30, 70), (W // 2 - bw // 2, 12, bw, 20), border_radius=10)
        prog = min(1, max(0, (self.r - START_R) / (LEVEL_R - START_R)))
        if prog > 0.02:
            pygame.draw.rect(screen, (255, 190, 60), (W // 2 - bw // 2 + 2, 14, int((bw - 4) * prog), 16), border_radius=8)
        pygame.draw.rect(screen, (255, 255, 255), (W // 2 - bw // 2, 12, bw, 20), 2, border_radius=10)
        draw_fish(W // 2 - bw // 2 + 2 + (bw - 4) * prog, 22, 11, 1, PLAYER, self.t)
        if self.over:
            ov = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((0, 15, 40, 150))
            screen.blit(ov, (0, 0))
            outlined("GAME OVER", big, (255, 255, 255), (W // 2, H // 2 - 30))
            outlined(f"Score {self.score}   Press R to restart", font, (255, 255, 255), (W // 2, H // 2 + 25))


game = Game()
while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN and game.over and e.key == pygame.K_r:
            game = Game()
    if not game.over:
        game.update(pygame.key.get_pressed())
    game.draw()
    pygame.display.flip()
    clock.tick(60)
