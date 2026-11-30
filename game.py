"""Times Table Asteroids: type the answer to blast each asteroid before it lands.

Screens: Menu (pick tables) -> Play -> Summary. Each screen has handle(event),
update(dt) and draw(surface); the App swaps between them. Rules live in mission.py.
"""

import math
import random
import sys

import pygame

from mission import Mission

WIDTH, HEIGHT = 960, 720
GROUND_Y = HEIGHT - 150  # asteroids that fall past this line get away
MAX_ON_SCREEN = 4
SPAWN_EVERY = 2.6  # seconds between asteroids at starting speed

BG = (8, 10, 28)
WHITE = (240, 244, 255)
DIM = (130, 140, 175)
CYAN = (90, 220, 255)
GREEN = (110, 235, 140)
ORANGE = (255, 170, 70)
RED = (255, 95, 95)
ROCK = (120, 108, 98)
ROCK_EDGE = (175, 160, 145)
PANEL = (28, 34, 70)
PANEL_ON = (40, 120, 90)


def font(size, bold=True):
    f = pygame.font.Font(None, size)
    f.set_bold(bold)
    return f


class Starfield:
    def __init__(self, rng):
        self.stars = [
            [rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT), rng.choice((1, 1, 2, 3))]
            for _ in range(120)
        ]

    def update(self, dt):
        for s in self.stars:
            s[1] += s[2] * 12 * dt
            if s[1] > HEIGHT:
                s[0], s[1] = random.uniform(0, WIDTH), 0

    def draw(self, surf):
        for x, y, z in self.stars:
            shade = 80 + z * 45  # brightest (z=3) stays within 0-255 after the +20 blue tint
            pygame.draw.circle(surf, (shade, shade, shade + 20), (int(x), int(y)), z // 2 + 1)


def draw_ship(surf, x, y):
    body = [(x, y - 34), (x + 26, y + 20), (x, y + 8), (x - 26, y + 20)]
    pygame.draw.polygon(surf, (70, 90, 160), body)
    pygame.draw.polygon(surf, CYAN, body, 3)
    pygame.draw.circle(surf, WHITE, (x, y - 6), 6)


class Asteroid:
    def __init__(self, problem, x, rng):
        self.problem = problem
        self.x, self.y = x, -60.0
        self.radius = 52
        self.spin = rng.uniform(-0.6, 0.6)
        self.angle = 0.0
        # A lumpy outline: 11 points at slightly random distances from the centre.
        self.shape = [(i * math.tau / 11, rng.uniform(0.8, 1.05)) for i in range(11)]

    def update(self, dt, speed):
        self.y += speed * dt
        self.angle += self.spin * dt

    def draw(self, surf, label_font):
        pts = [
            (self.x + math.cos(a + self.angle) * r * self.radius,
             self.y + math.sin(a + self.angle) * r * self.radius)
            for a, r in self.shape
        ]
        pygame.draw.polygon(surf, ROCK, pts)
        pygame.draw.polygon(surf, ROCK_EDGE, pts, 3)
        label = label_font.render(self.problem.text, True, WHITE)
        surf.blit(label, label.get_rect(center=(self.x, self.y)))


class Particle:
    def __init__(self, x, y, rng, color):
        ang, spd = rng.uniform(0, math.tau), rng.uniform(60, 260)
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(ang) * spd, math.sin(ang) * spd
        self.life = rng.uniform(0.4, 0.9)
        self.color = color

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    def draw(self, surf):
        if self.life > 0:
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), max(1, int(self.life * 6)))


class Menu:
    def __init__(self, app, chosen=None):
        self.app = app
        self.chosen = set(chosen or {2, 5, 10})
        self.buttons = {}
        for i, n in enumerate(range(1, 13)):
            col, row = i % 6, i // 6
            self.buttons[n] = pygame.Rect(150 + col * 115, 260 + row * 115, 95, 95)
        self.all_btn = pygame.Rect(WIDTH // 2 - 230, 520, 200, 60)
        self.start_btn = pygame.Rect(WIDTH // 2 + 30, 520, 200, 60)

    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for n, rect in self.buttons.items():
                if rect.collidepoint(e.pos):
                    self.chosen ^= {n}
            if self.all_btn.collidepoint(e.pos):
                self.chosen = set() if len(self.chosen) == 12 else set(range(1, 13))
            if self.start_btn.collidepoint(e.pos):
                self.start()
        elif e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.start()

    def start(self):
        if self.chosen:
            self.app.show(Play(self.app, sorted(self.chosen)))

    def update(self, dt):
        pass

    def draw(self, surf):
        title = font(84).render("Times Table Asteroids", True, CYAN)
        surf.blit(title, title.get_rect(center=(WIDTH // 2, 110)))
        sub = font(36, False).render("Click the tables you want to practice", True, DIM)
        surf.blit(sub, sub.get_rect(center=(WIDTH // 2, 190)))
        f = font(56)
        for n, rect in self.buttons.items():
            on = n in self.chosen
            pygame.draw.rect(surf, PANEL_ON if on else PANEL, rect, border_radius=14)
            pygame.draw.rect(surf, GREEN if on else DIM, rect, 3, border_radius=14)
            t = f.render(str(n), True, WHITE)
            surf.blit(t, t.get_rect(center=rect.center))
        label = "Clear all" if len(self.chosen) == 12 else "All tables"
        for rect, text, color in ((self.all_btn, label, DIM), (self.start_btn, "Start!", GREEN)):
            enabled = rect is self.all_btn or self.chosen
            pygame.draw.rect(surf, PANEL, rect, border_radius=12)
            pygame.draw.rect(surf, color if enabled else (60, 60, 80), rect, 3, border_radius=12)
            t = font(40).render(text, True, WHITE if enabled else DIM)
            surf.blit(t, t.get_rect(center=rect.center))
        tip = font(30, False).render("Type the answer and press Enter to blast an asteroid", True, DIM)
        surf.blit(tip, tip.get_rect(center=(WIDTH // 2, 640)))


class Play:
    def __init__(self, app, tables):
        self.app = app
        self.rng = random.Random()
        self.mission = Mission(tables, rng=self.rng)
        self.asteroids = []
        self.particles = []
        self.typed = ""
        self.spawn_timer = 0.5
        self.laser = None  # (target x, target y, seconds left)
        self.wobble = 0.0  # input box shake after a wrong answer
        self.reveal = None  # (text, seconds left) for a fact that got away
        self.label_font = font(44)
        self.big = font(64)
        self.small = font(32, False)

    def handle(self, e):
        if e.type != pygame.KEYDOWN:
            return
        if e.key == pygame.K_ESCAPE:
            self.app.show(Menu(self.app, self.mission.tables))
        elif e.key == pygame.K_BACKSPACE:
            self.typed = self.typed[:-1]
        elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.fire()
        elif e.unicode.isdigit() and len(self.typed) < 3:
            self.typed += e.unicode

    def fire(self):
        if not self.typed:
            return
        guess = int(self.typed)
        self.typed = ""
        targets = [a for a in self.asteroids if a.problem.answer == guess]
        if not targets:
            self.wobble = 0.4
            return
        target = max(targets, key=lambda a: a.y)  # the lowest one is most urgent
        self.asteroids.remove(target)
        self.mission.hit(target.problem)
        self.laser = (target.x, target.y, 0.15)
        self.burst(target.x, target.y, ORANGE, 30)

    def burst(self, x, y, color, count):
        self.particles += [Particle(x, y, self.rng, color) for _ in range(count)]

    def update(self, dt):
        m = self.mission
        self.spawn_timer -= dt
        x = self.spawn_x() if self.spawn_timer <= 0 else None
        if x is not None and len(self.asteroids) < MAX_ON_SCREEN:
            problem = m.next_problem(avoid={a.problem.answer for a in self.asteroids})
            if problem:
                self.asteroids.append(Asteroid(problem, x, self.rng))
            # Spawn faster as asteroids speed up, so the gap on screen stays similar.
            self.spawn_timer = SPAWN_EVERY * Mission.START_SPEED / m.speed
        if not self.asteroids and m.issued < m.length and self.spawn_timer > 0.6:
            self.spawn_timer = 0.6  # never leave the screen empty for long

        for a in list(self.asteroids):
            a.update(dt, m.speed)
            if a.y > GROUND_Y:
                self.asteroids.remove(a)
                m.miss(a.problem)
                self.reveal = (f"{a.problem.text} = {a.problem.answer}", 2.5)
                self.burst(a.x, GROUND_Y, RED, 20)

        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]
        if self.laser:
            x, y, t = self.laser
            self.laser = (x, y, t - dt) if t > dt else None
        if self.reveal:
            text, t = self.reveal
            self.reveal = (text, t - dt) if t > dt else None
        self.wobble = max(0.0, self.wobble - dt)

        if m.over and not self.particles:
            self.app.show(Summary(self.app, m))

    def spawn_x(self):
        """A spot along the top clear of asteroids still near it, or None to wait."""
        near_top = [a.x for a in self.asteroids if a.y < 2 * 52 + 20]
        options = [self.rng.uniform(80, WIDTH - 80) for _ in range(12)]
        clear = [x for x in options if all(abs(x - h) > 2 * 52 + 12 for h in near_top)]
        return clear[0] if clear else None

    def draw(self, surf):
        m = self.mission
        pygame.draw.line(surf, (50, 60, 110), (0, GROUND_Y + 40), (WIDTH, GROUND_Y + 40), 2)
        for a in self.asteroids:
            a.draw(surf, self.label_font)
        ship_x, ship_y = WIDTH // 2, HEIGHT - 95
        if self.laser:
            x, y, _ = self.laser
            pygame.draw.line(surf, GREEN, (ship_x, ship_y - 34), (x, y), 6)
        for p in self.particles:
            p.draw(surf)
        draw_ship(surf, ship_x, ship_y)

        # Answer box under the ship; shakes sideways after a wrong answer.
        shake = int(math.sin(self.wobble * 60) * 10 * (self.wobble / 0.4))
        box = pygame.Rect(0, 0, 180, 54)
        box.center = (ship_x + shake, HEIGHT - 32)
        pygame.draw.rect(surf, PANEL, box, border_radius=10)
        pygame.draw.rect(surf, RED if self.wobble else CYAN, box, 3, border_radius=10)
        shown = self.typed or ("Try again!" if self.wobble else "")
        t = (font(48) if self.typed else self.small).render(shown, True, WHITE)
        surf.blit(t, t.get_rect(center=box.center))

        hud = [
            (f"Score {m.score}", (20, 16), WHITE),
            (f"Streak {m.streak}", (20, 50), GREEN if m.streak >= 3 else DIM),
            (f"Asteroid {min(m.issued, m.length)} of {m.length}", (WIDTH - 260, 16), DIM),
        ]
        for text, pos, color in hud:
            surf.blit(self.small.render(text, True, color), pos)

        if self.reveal:
            text, _ = self.reveal
            t = self.big.render(text, True, ORANGE)
            surf.blit(t, t.get_rect(center=(WIDTH // 2, GROUND_Y - 20)))


class Summary:
    def __init__(self, app, mission):
        self.app = app
        self.m = mission

    def handle(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.app.show(Play(self.app, self.m.tables))
            elif e.key == pygame.K_ESCAPE:
                self.app.show(Menu(self.app, self.m.tables))

    def update(self, dt):
        pass

    def draw(self, surf):
        m = self.m
        great = m.correct >= m.length * 0.8
        title = font(80).render("Mission complete!" if great else "Good flying!", True, CYAN)
        surf.blit(title, title.get_rect(center=(WIDTH // 2, 100)))
        lines = [
            f"Asteroids blasted: {m.correct} of {m.length}",
            f"Best streak: {m.best_streak}",
            f"Score: {m.score}",
        ]
        for i, text in enumerate(lines):
            t = font(48).render(text, True, WHITE)
            surf.blit(t, t.get_rect(center=(WIDTH // 2, 200 + i * 56)))
        if m.to_practice:
            head = font(40).render("Facts to practice:", True, ORANGE)
            surf.blit(head, head.get_rect(center=(WIDTH // 2, 400)))
            facts = "    ".join(f"{p.text} = {p.answer}" for p in m.to_practice[:8])
            t = font(36, False).render(facts, True, WHITE)
            if t.get_width() > WIDTH - 40:
                t = pygame.transform.smoothscale_by(t, (WIDTH - 40) / t.get_width())
            surf.blit(t, t.get_rect(center=(WIDTH // 2, 450)))
        else:
            t = font(44).render("No asteroids got away. Perfect!", True, GREEN)
            surf.blit(t, t.get_rect(center=(WIDTH // 2, 420)))
        tip = font(34, False).render("Enter: fly again      Esc: pick tables", True, DIM)
        surf.blit(tip, tip.get_rect(center=(WIDTH // 2, 620)))


class App:
    def __init__(self, surface):
        self.surface = surface
        self.stars = Starfield(random.Random(7))
        self.screen = Menu(self)

    def show(self, screen):
        self.screen = screen

    def step(self, events, dt):
        for e in events:
            self.screen.handle(e)
        self.stars.update(dt)
        self.screen.update(dt)
        self.surface.fill(BG)
        self.stars.draw(self.surface)
        self.screen.draw(self.surface)


def main():
    pygame.init()
    pygame.display.set_caption("Times Table Asteroids")
    surface = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    app = App(surface)
    while True:
        events = pygame.event.get()
        if any(e.type == pygame.QUIT for e in events):
            pygame.quit()
            sys.exit()
        app.step(events, min(clock.tick(60) / 1000, 0.05))
        pygame.display.flip()


if __name__ == "__main__":
    main()
