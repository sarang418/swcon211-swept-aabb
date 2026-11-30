"""Pygame visual comparison. Physics lives in physics.py, not Pygame APIs."""
import argparse
import os
from pathlib import Path
from dataclasses import dataclass

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
import pygame
from physics import Box, discrete_hit, overlap, swept_aabb

WIDTH, HEIGHT = 1280, 800
BG = (12, 18, 30)
PANEL = (21, 31, 48)
TEXT = (231, 238, 249)
MUTED = (151, 169, 191)
RED = (255, 112, 119)
GREEN = (78, 221, 176)
YELLOW = (255, 205, 104)


@dataclass
class Scenario:
    title: str
    speed: float
    dt: float
    thickness: float = 8
    direction: int = 1
    miss: bool = False
    diagonal: bool = False


PRESETS = [
    Scenario('01  FAST OBJECT / THIN WALL', 6000, 0.1),
    Scenario('02  SLOW MOTION / BOTH DETECT', 1800, 1 / 60),
    Scenario('03  CLEAR PATH / NO FALSE HIT', 6000, 0.1, miss=True),
    Scenario('04  NEGATIVE X / SAME ALGORITHM', 6000, 0.1, direction=-1),
    Scenario('05  DIAGONAL PATH / TWO AXES', 6000, 0.1, diagonal=True),
    Scenario('06  THICK WALL / BASELINE RECOVERS', 6000, 0.1, thickness=150),
]


class Demo:
    def __init__(self, surface):
        self.surface = surface
        self.fonts = {n:pygame.font.SysFont('Segoe UI', n) for n in (16,18,20,24,30,36)}
        self.scene_index = 0
        self.paused = False
        self.auto = False
        self.scene_age = 0
        self.load(0)

    def load(self, index):
        self.scene_index = index % len(PRESETS)
        self.params = Scenario(**vars(PRESETS[self.scene_index]))
        self.reset()

    def reset(self):
        p = self.params
        start_x = 1100 if p.direction < 0 else 140
        start_y = 165 if p.miss else (55 if p.diagonal else 100)
        self.start = Box(start_x, start_y, 28, 28)
        self.wall = Box(650, 60, p.thickness, 100)
        self.boxes = [self.start, self.start]
        self.trails = [[self.start], [self.start]]
        self.done = [False, False]
        self.states = ['READY', 'READY']
        self.hit = None
        self.steps = 0
        self.accumulator = 0
        self.scene_age = 0
        self.last_delta = (0, 0)
        self.last_start = self.start

    def step(self):
        p = self.params
        delta = p.speed * p.dt * p.direction, (600 * p.dt if p.diagonal else 0)
        self.last_delta = delta
        self.last_start = self.boxes[1]
        for i in range(2):
            if self.done[i]:
                continue
            a = self.boxes[i]
            if i == 0:
                hit = discrete_hit(a, delta, self.wall)
                self.boxes[i] = a.moved(*delta)
                if hit:
                    self.done[i] = True
                    self.states[i] = 'ENDPOINT OVERLAP DETECTED'
            else:
                hit = swept_aabb(a, delta, self.wall)
                if hit is not None:
                    self.hit = hit
                    self.boxes[i] = a.moved(delta[0] * hit.time, delta[1] * hit.time)
                    self.done[i] = True
                    self.states[i] = 'STOPPED AT FIRST CONTACT'
                else:
                    self.boxes[i] = a.moved(*delta)
            self.trails[i].append(self.boxes[i])
            self.trails[i] = self.trails[i][-40:]
            box = self.boxes[i]
            passed = box.x > self.wall.x + self.wall.w if p.direction > 0 else box.x + box.w < self.wall.x
            if passed and not self.done[i]:
                self.done[i] = True
                self.states[i] = 'CLEAR PATH - NO HIT' if p.miss else 'MISSED COLLISION - TUNNELING'
        self.steps += 1

    def update(self, seconds):
        self.scene_age += seconds
        if self.auto and self.scene_age >= 5:
            self.load(self.scene_index + 1)
        if self.paused:
            return
        # Slow playback is intentional: physics dt stays explicit and fixed.
        # One physics update every 0.22 display seconds makes skipping visible.
        self.accumulator += seconds
        if self.accumulator >= 0.22:
            self.accumulator -= 0.22
            if not all(self.done):
                self.step()

    def text(self, value, pos, size=18, color=TEXT):
        self.surface.blit(self.fonts[size].render(str(value), True, color), pos)

    def rect(self, box, y_offset, color, width=0):
        pygame.draw.rect(self.surface, color,
                         pygame.Rect(round(box.x), round(box.y + y_offset), round(box.w), round(box.h)), width, border_radius=3)

    def draw_lane(self, index, y):
        surf = self.surface
        pygame.draw.rect(surf, PANEL, (28, y, 1224, 210), border_radius=12)
        self.text('DISCRETE AABB' if index == 0 else 'SWEPT AABB / CONTINUOUS', (48, y + 12), 20, RED if index == 0 else GREEN)
        state_color = RED if 'MISSED' in self.states[index] else (GREEN if self.done[index] else MUTED)
        self.text(self.states[index], (730, y + 14), 18, state_color)
        for x in range(80, 1220, 80):
            pygame.draw.line(surf, (30, 43, 62), (x, y + 48), (x, y + 194))
        wall = self.wall
        self.rect(wall, y, (207, 218, 235))
        self.text('WALL', (max(610, wall.x - 8), y + 38), 16, MUTED)
        # Previous sampled positions show discrete stepping, not interpolated motion.
        for box in self.trails[index][:-1]:
            self.rect(box, y, (77, 91, 118), 1)
        if len(self.trails[index]) > 1:
            points=[(int(b.x + b.w/2), int(y+b.y+b.h/2)) for b in self.trails[index]]
            pygame.draw.lines(surf, (76, 94, 124), False, points, 1)
        self.rect(self.boxes[index], y, RED if index == 0 else GREEN)
        if index == 1 and self.hit:
            b = self.boxes[1]
            nx,ny = self.hit.normal
            cx=b.x+b.w/2-nx*b.w/2; cy=y+b.y+b.h/2-ny*b.h/2
            pygame.draw.circle(surf, YELLOW, (round(cx),round(cy)), 5)
            pygame.draw.line(surf, YELLOW, (cx,cy), (cx+nx*36,cy+ny*36), 3)
            self.text('TOI = %.6f  normal = %s' % (self.hit.time,self.hit.normal), (48,y+182), 16, YELLOW)

    def draw(self):
        self.surface.fill(BG)
        self.text('WHEN A FRAME SKIPS THE WALL', (28, 20), 36)
        self.text('2D high-speed collision detection  |  ZHENG DACHENG  2024100232', (30, 70), 18, MUTED)
        self.text(self.params.title, (30, 112), 24, YELLOW)
        p = self.params
        self.text('speed  %g px/s     wall  %g px     physics dt  %.4f s     travel/update  %.1f px' % (p.speed,p.thickness,p.dt,p.speed*p.dt), (30,150), 20)
        self.draw_lane(0, 196)
        self.draw_lane(1, 422)
        self.text('1-6  scenarios     R  restart     SPACE  pause / play     N  single step     A  auto cycle', (30,658), 18)
        self.text('UP/DOWN  speed     LEFT/RIGHT  wall thickness     [ / ]  physics dt     ESC  exit', (30,688), 18, MUTED)
        self.text('Physics steps: %d    |    %s    |    Display playback slowed; physics time step is shown above.' % (self.steps,'PAUSED' if self.paused else 'PLAYING'), (30,730),16, MUTED)
        self.text('Model: one translating box + one static wall; stop at first inward contact; no rotation or bounce.', (30,756),16,MUTED)

    def event(self, e):
        if e.type == pygame.QUIT:
            return False
        if e.type != pygame.KEYDOWN:
            return True
        k=e.key
        if k == pygame.K_ESCAPE:
            return False
        if pygame.K_1 <= k <= pygame.K_6:
            self.load(k - pygame.K_1)
        elif k == pygame.K_r:
            self.reset()
        elif k == pygame.K_SPACE:
            self.paused = not self.paused
        elif k == pygame.K_n:
            self.paused = True
            self.step()
        elif k == pygame.K_a:
            self.auto = not self.auto
        elif k in (pygame.K_UP, pygame.K_DOWN):
            self.params.speed = max(100,min(20000,self.params.speed*(1.25 if k == pygame.K_UP else 0.8)))
            self.reset()
        elif k in (pygame.K_RIGHT, pygame.K_LEFT):
            self.params.thickness = max(2,min(200,self.params.thickness+(2 if k == pygame.K_RIGHT else -2)))
            self.reset()
        elif k in (pygame.K_LEFTBRACKET, pygame.K_RIGHTBRACKET):
            self.params.dt = max(1/240,min(0.25,self.params.dt*(1.5 if k == pygame.K_RIGHTBRACKET else 1/1.5)))
            self.reset()
        return True


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--record', type=Path, help='Offline render actual Pygame frames to an AVI; requires Pillow')
    parser.add_argument('--screenshot', type=Path)
    parser.add_argument('--smoke', action='store_true')
    args=parser.parse_args()
    if args.record or args.screenshot or args.smoke:
        os.environ.setdefault('SDL_VIDEODRIVER','dummy')
    pygame.display.init(); pygame.font.init()
    surface=pygame.display.set_mode((WIDTH,HEIGHT))
    pygame.display.set_caption('Swept AABB | High-Speed Collision Detection')
    demo=Demo(surface)
    if args.smoke:
        for index in range(6):
            demo.load(index)
            for _ in range(100): demo.update(1/30)
            demo.draw()
            print(index+1, demo.states, demo.hit)
        pygame.quit(); return
    if args.screenshot:
        demo.step(); demo.draw()
        args.screenshot.parent.mkdir(parents=True,exist_ok=True)
        pygame.image.save(surface,str(args.screenshot))
        pygame.quit(); return
    if args.record:
        from record_avi import AviWriter
        with AviWriter(args.record, 960, 600, 12, source_size=(WIDTH, HEIGHT)) as writer:
            for scene in range(6):
                demo.load(scene)
                for frame in range(72):
                    demo.update(1/12)
                    demo.draw()
                    writer.add_rgb(pygame.image.tostring(surface,'RGB'))
        pygame.quit(); return
    clock=pygame.time.Clock(); running=True
    while running:
        for e in pygame.event.get():
            if not demo.event(e): running=False
        demo.update(min(clock.tick(60)/1000,0.1))
        demo.draw(); pygame.display.flip()
    pygame.quit()


if __name__ == '__main__':
    main()
