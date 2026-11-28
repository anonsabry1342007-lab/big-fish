import math
import random
import sys

import pygame

W, H = 800, 560
START_R, LEVEL_R = 16, 52

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Big Fish")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)
small = pygame.font.SysFont(None, 26)
big = pygame.font.SysFont(None, 64)

BUBBLES = [[random.randint(0, W), random.randint(0, H), random.randint(2, 6), random.uniform(0.3, 1.2)]
           for _ in range(30)]
WEEDS = [(x, random.randint(60, 140)) for x in range(20, W, 70)]
EDIBLE = [(70, 190, 220), (90, 210, 150), (120, 160, 240), (60, 200, 190)]


def draw_fish(cx, cy, r, d, col, angry=False, flash=False):
    cx, cy = int(cx), int(cy)
    body = (255, 255, 255) if flash else col
    dark = tuple(max(0, c - 50) for c in col)
    tail = [(cx - d * r * 0.9, cy), (cx - d * r * 1.7, cy - r * 0.65), (cx - d * r * 1.7, cy + r * 0.65)]
    pygame.draw.polygon(screen, dark, tail)
    pygame.draw.polygon(screen, dark, [(cx - d * r * 0.1, cy - r * 0.6), (cx + d * r * 0.3, cy - r * 1.1),
                                      (cx + d * r * 0.7, cy - r * 0.55)])
    pygame.draw.ellipse(screen, body, (cx - r * 1.1, cy - r * 0.75, r * 2.2, r * 1.5))
    pygame.draw.ellipse(screen, tuple(min(255, c + 60) for c in col),
                        (cx - r * 0.7, cy + r * 0.05, r * 1.5, r * 0.55))
    ex = cx + d * r * 0.55
    pygame.draw.circle(screen, (255, 255, 255), (int(ex), int(cy - r * 0.2)), max(3, int(r * 0.26)))
    pygame.draw.circle(screen, (10, 10, 30), (int(ex + d * r * 0.07), int(cy - r * 0.2)), max(2, int(r * 0.13)))
    if angry:
        pygame.draw.line(screen, (20, 0, 0), (ex - r * 0.3, cy - r * 0.62), (ex + d * r * 0.25, cy - r * 0.42), 3)
        mx = cx + d * r * 1.0
        pygame.draw.polygon(screen, (255, 255, 255), [(mx, cy + r * 0.1), (mx - d * r * 0.25, cy + r * 0.05),
                                                     (mx - d * r * 0.12, cy + r * 0.3)])


class Enemy:
    def __init__(self, pr, level):
        x = random.random()
        if x < 0.60:
            self.r = pr * random.uniform(0.35, 0.9)
        elif x < 0.78:
            self.r = pr * random.uniform(0.92, 1.12)
        else:
            self.r = pr * random.uniform(1.25, 2.2)
        self.r = max(7, min(self.r, 120))
        self.d = random.choice([-1, 1])
        self.x = -self.r * 2 if self.d > 0 else W + self.r * 2
        self.y = random.randint(40, H - 60)
        self.v = random.uniform(1.0, 2.6) + level * 0.15
        self.col = random.choice(EDIBLE)
        self.phase = random.random() * 6

    def update(self):
        self.x += self.d * self.v
        self.y += math.sin(pygame.time.get_ticks() / 400 + self.phase) * 0.4

    def alive(self):
        return -self.r * 3 < self.x < W + self.r * 3


class Game:
    def __init__(self):
        self.x, self.y = W / 2, H / 2
        self.vx = self.vy = 0.0
        self.d = 1
        self.r = START_R
        self.level, self.score, self.lives = 1, 0, 3
        self.fish = []
        self.pops = []
        self.inv = 0
        self.t = 0
        self.over = False

    def spawn(self):
        if len(self.fish) < 12 + self.level:
            self.fish.append(Enemy(self.r, self.level))

    def update(self, keys):
        self.t += 1
        for b in BUBBLES:
            b[1] -= b[3]
            if b[1] < -10:
                b[0], b[1] = random.randint(0, W), H + 10
        tx = keys[pygame.K_RIGHT] + keys[pygame.K_d] - keys[pygame.K_LEFT] - keys[pygame.K_a]
        ty = keys[pygame.K_DOWN] + keys[pygame.K_s] - keys[pygame.K_UP] - keys[pygame.K_w]
        speed = max(3.2, 6.2 - self.r * 0.04)
        if tx or ty:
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
        self.y = max(self.r, min(H - self.r, self.y + self.vy))
        if abs(self.vx) > 0.3:
            self.d = 1 if self.vx > 0 else -1
        self.inv = max(0, self.inv - 1)
        if self.t % 28 == 0:
            self.spawn()
        for e in self.fish[:]:
            e.update()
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
                    if self.r >= LEVEL_R:
                        self.level += 1
                        self.score += 200
                        self.r = START_R
                        self.fish.clear()
                        self.pops.append([W / 2, H / 2, f"LEVEL {self.level}!", 80])
                        break
                elif e.r > self.r * 1.05 and self.inv == 0:
                    self.lives -= 1
                    self.r = max(START_R, self.r * 0.8)
                    self.inv = 120
                    self.fish.remove(e)
                    if self.lives <= 0:
                        self.over = True
        for p in self.pops:
            p[1] -= 0.8
            p[3] -= 1
        self.pops = [p for p in self.pops if p[3] > 0]

    def draw(self):
        for y in range(0, H, 4):
            k = y / H
            pygame.draw.rect(screen, (int(20 - 15 * k), int(130 - 80 * k), int(200 - 90 * k)), (0, y, W, 4))
        for b in BUBBLES:
            pygame.draw.circle(screen, (160, 220, 240), (int(b[0]), int(b[1])), b[2], 1)
        for x, h in WEEDS:
            for i in range(0, h, 10):
                sway = math.sin(self.t / 30 + x + i / 20) * (3 + i / 12)
                pygame.draw.circle(screen, (30, 140, 80), (int(x + sway), H - i), 6)
        for e in self.fish:
            if e.r < self.r * 0.95:
                col, angry = e.col, False
            elif e.r > self.r * 1.05:
                col, angry = (210, 60, 80), True
            else:
                col, angry = (235, 200, 70), False
            draw_fish(e.x, e.y, e.r, e.d, col, angry)
        if not (self.inv and (self.inv // 6) % 2):
            draw_fish(self.x, self.y, self.r, self.d, (255, 150, 50))
        for x, y, txt, life in self.pops:
            t = font.render(txt, True, (255, 255, 255))
            screen.blit(t, t.get_rect(center=(int(x), int(y))))
        pygame.draw.rect(screen, (0, 0, 0, 0), (0, 0, W, 0))
        hud = font.render(f"Score {self.score}   Lives {self.lives}   Level {self.level}", True, (255, 255, 255))
        screen.blit(hud, (12, 10))
        prog = (self.r - START_R) / (LEVEL_R - START_R)
        pygame.draw.rect(screen, (20, 50, 80), (W - 212, 12, 200, 16), border_radius=8)
        pygame.draw.rect(screen, (255, 190, 60), (W - 212, 12, int(200 * min(1, prog)), 16), border_radius=8)
        if self.over:
            t = big.render("GAME OVER", True, (255, 255, 255))
            s = font.render(f"Score {self.score}   Press R to restart", True, (255, 255, 255))
            screen.blit(t, t.get_rect(center=(W // 2, H // 2 - 20)))
            screen.blit(s, s.get_rect(center=(W // 2, H // 2 + 30)))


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
