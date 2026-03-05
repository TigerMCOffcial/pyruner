"""
╔══════════════════════════════════════════╗
║         SHADOW REALM  — Alpha 1.0        ║
║         A Top-Down RPG Adventure         ║
╚══════════════════════════════════════════╝
Controls:
  WASD / Arrow Keys  — Move
  SPACE              — Attack
  E                  — Interact / Pick up
  ESC                — Pause / Quit
"""

import pygame
import sys
import math
import random

# ─── Constants ────────────────────────────────────────────────────────────────
TITLE        = "Shadow Realm — Alpha 1.0"
SCREEN_W     = 1280
SCREEN_H     = 720
FPS          = 60
TILE_SIZE    = 48

# Palette
C_BG         = (10,  12,  20)
C_DARK       = (20,  25,  40)
C_TILE_A     = (30,  38,  55)
C_TILE_B     = (25,  32,  48)
C_WALL       = (15,  18,  30)
C_WALL_TOP   = (40,  50,  75)
C_PLAYER     = (100, 200, 255)
C_PLAYER_SH  = (50,  100, 180)
C_SWORD      = (220, 220, 255)
C_ENEMY      = (220,  80,  80)
C_ENEMY_SH   = (140,  40,  40)
C_HEALTH     = (80,  200,  80)
C_HEALTH_LOW = (220,  80,  80)
C_GOLD       = (255, 210,  60)
C_WHITE      = (255, 255, 255)
C_GRAY       = (120, 130, 150)
C_UI_BG      = (10,  14,  22, 200)
C_ATTACK     = (180, 220, 255, 160)
C_HIT        = (255, 100,  60, 200)

# Map: 0=floor, 1=wall, 2=chest
MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,1,1,0,0,0,0,1,1,0,0,0,0,0,0,1,1,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,2,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,2,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,0,0,0,0,1,0,0,0,0,1,1,1,0,0,0,0,0,0,0,1],
    [1,0,0,1,1,0,0,0,0,1,1,0,0,0,0,1,0,1,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,1,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1],
    [1,0,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,1,1,1,1,0,0,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,1,0,0,1,0,0,1,0,0,1,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]
MAP_H = len(MAP)
MAP_W = len(MAP[0])


# ─── Utility ──────────────────────────────────────────────────────────────────
def draw_rounded_rect(surf, color, rect, radius=8, alpha=None):
    if alpha is not None:
        s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        pygame.draw.rect(s, (*color[:3], alpha), (0, 0, rect[2], rect[3]), border_radius=radius)
        surf.blit(s, (rect[0], rect[1]))
    else:
        pygame.draw.rect(surf, color, rect, border_radius=radius)


def lerp(a, b, t):
    return a + (b - a) * t


# ─── Particle ─────────────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color, vel, life=30, size=4):
        self.x, self.y = x, y
        self.color = color
        self.vx, self.vy = vel
        self.life = life
        self.max_life = life
        self.size = size

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15
        self.vx *= 0.95
        self.life -= 1

    def draw(self, surf, cam_x, cam_y):
        alpha = int(255 * self.life / self.max_life)
        r = max(1, int(self.size * self.life / self.max_life))
        s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (r, r), r)
        surf.blit(s, (self.x - cam_x - r, self.y - cam_y - r))


# ─── FloatingText ─────────────────────────────────────────────────────────────
class FloatingText:
    def __init__(self, x, y, text, color, size=18):
        self.x, self.y = x, y
        self.text = text
        self.color = color
        self.life = 60
        self.max_life = 60
        self.font = pygame.font.SysFont("consolas", size, bold=True)

    def update(self):
        self.y -= 1.2
        self.life -= 1

    def draw(self, surf, cam_x, cam_y):
        alpha = int(255 * self.life / self.max_life)
        img = self.font.render(self.text, True, self.color)
        img.set_alpha(alpha)
        surf.blit(img, (self.x - cam_x - img.get_width()//2, self.y - cam_y))


# ─── Enemy ────────────────────────────────────────────────────────────────────
class Enemy:
    def __init__(self, tx, ty):
        self.x = tx * TILE_SIZE + TILE_SIZE // 2
        self.y = ty * TILE_SIZE + TILE_SIZE // 2
        self.hp = 3
        self.max_hp = 3
        self.speed = 1.2
        self.aggro_range = 220
        self.attack_range = 30
        self.attack_cd = 0
        self.hit_flash = 0
        self.alive = True
        self.angle = 0
        self.bob = random.uniform(0, math.pi * 2)

    def update(self, px, py, walls, particles, floating_texts, player):
        if not self.alive:
            return
        self.bob += 0.07
        dx = px - self.x
        dy = py - self.y
        dist = math.hypot(dx, dy)

        if dist < self.aggro_range:
            self.angle = math.atan2(dy, dx)
            nx = self.x + math.cos(self.angle) * self.speed
            ny = self.y + math.sin(self.angle) * self.speed
            # Simple wall collision
            tr = 16
            if not self._wall_at(nx, self.y, tr, walls):
                self.x = nx
            if not self._wall_at(self.x, ny, tr, walls):
                self.y = ny

        if dist < self.attack_range and self.attack_cd <= 0:
            player.take_damage(1, particles, floating_texts)
            self.attack_cd = 90

        if self.attack_cd > 0:
            self.attack_cd -= 1
        if self.hit_flash > 0:
            self.hit_flash -= 1

    def _wall_at(self, x, y, r, walls):
        for wx, wy, wr, wh in walls:
            if x - r < wx + wr and x + r > wx and y - r < wy + wh and y + r > wy:
                return True
        return False

    def take_damage(self, dmg, particles, floating_texts):
        self.hp -= dmg
        self.hit_flash = 8
        for _ in range(10):
            angle = random.uniform(0, math.pi * 2)
            spd = random.uniform(1.5, 4)
            particles.append(Particle(self.x, self.y, C_ENEMY,
                                       (math.cos(angle)*spd, math.sin(angle)*spd), 25, 5))
        floating_texts.append(FloatingText(self.x, self.y - 20, f"-{dmg}", C_ENEMY, 20))
        if self.hp <= 0:
            self.alive = False

    def draw(self, surf, cam_x, cam_y):
        if not self.alive:
            return
        sx = self.x - cam_x
        sy = self.y - cam_y + math.sin(self.bob) * 2

        col = C_HIT[:3] if self.hit_flash > 0 else C_ENEMY

        # Shadow
        pygame.draw.ellipse(surf, (0, 0, 0, 80) if False else (15, 18, 30),
                             (sx - 14, sy + 16, 28, 10))
        # Body
        pygame.draw.circle(surf, C_ENEMY_SH, (int(sx), int(sy) + 2), 18)
        pygame.draw.circle(surf, col, (int(sx), int(sy)), 17)
        # Eyes
        eye_off = 5
        for ex in [-6, 6]:
            pygame.draw.circle(surf, (255, 220, 60), (int(sx + ex), int(sy - eye_off)), 4)
            pygame.draw.circle(surf, (30, 10, 10), (int(sx + ex), int(sy - eye_off)), 2)
        # HP bar
        bar_w = 36
        ratio = self.hp / self.max_hp
        pygame.draw.rect(surf, (60, 20, 20), (sx - bar_w//2, sy - 30, bar_w, 5), border_radius=2)
        pygame.draw.rect(surf, C_HEALTH, (sx - bar_w//2, sy - 30, int(bar_w * ratio), 5), border_radius=2)


# ─── Chest ────────────────────────────────────────────────────────────────────
class Chest:
    def __init__(self, tx, ty):
        self.x = tx * TILE_SIZE + TILE_SIZE // 2
        self.y = ty * TILE_SIZE + TILE_SIZE // 2
        self.opened = False
        self.gold = random.randint(5, 20)
        self.glow = 0

    def update(self):
        self.glow = (self.glow + 0.05) % (math.pi * 2)

    def draw(self, surf, cam_x, cam_y):
        sx = self.x - cam_x
        sy = self.y - cam_y
        if self.opened:
            # Empty chest
            pygame.draw.rect(surf, (80, 55, 20), (sx - 14, sy - 8, 28, 18), border_radius=3)
            pygame.draw.rect(surf, (60, 40, 10), (sx - 14, sy - 8, 28, 10), border_radius=3)
            return
        # Glow
        glow_r = int(22 + math.sin(self.glow) * 4)
        gs = pygame.Surface((glow_r*2, glow_r*2), pygame.SRCALPHA)
        pygame.draw.circle(gs, (255, 210, 60, 40), (glow_r, glow_r), glow_r)
        surf.blit(gs, (sx - glow_r, sy - glow_r))
        # Box
        pygame.draw.rect(surf, (140, 90, 20), (sx - 15, sy - 10, 30, 20), border_radius=4)
        pygame.draw.rect(surf, (200, 140, 40), (sx - 15, sy - 10, 30, 11), border_radius=4)
        pygame.draw.rect(surf, (240, 200, 80), (sx - 4, sy - 5, 8, 6), border_radius=2)

    def try_open(self, px, py):
        if self.opened:
            return 0
        dist = math.hypot(px - self.x, py - self.y)
        if dist < 40:
            self.opened = True
            return self.gold
        return 0


# ─── Player ───────────────────────────────────────────────────────────────────
class Player:
    def __init__(self):
        self.x = 2 * TILE_SIZE + TILE_SIZE // 2
        self.y = 2 * TILE_SIZE + TILE_SIZE // 2
        self.speed = 3.0
        self.hp = 10
        self.max_hp = 10
        self.gold = 0
        self.score = 0
        self.facing = 0.0          # radians
        self.attack_cd = 0
        self.attack_anim = 0       # frames of sword swing
        self.hit_flash = 0
        self.invincible = 0
        self.bob = 0.0

    def take_damage(self, dmg, particles, floating_texts):
        if self.invincible > 0:
            return
        self.hp -= dmg
        self.hit_flash = 10
        self.invincible = 45
        for _ in range(8):
            angle = random.uniform(0, math.pi * 2)
            spd = random.uniform(1, 3)
            particles.append(Particle(self.x, self.y, C_PLAYER,
                                       (math.cos(angle)*spd, math.sin(angle)*spd), 20, 4))
        floating_texts.append(FloatingText(self.x, self.y - 30, f"-{dmg}", C_HEALTH_LOW, 22))

    def update(self, keys, walls):
        dx, dy = 0, 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
        if dx or dy:
            length = math.hypot(dx, dy)
            dx /= length; dy /= length
            self.facing = math.atan2(dy, dx)
            self.bob += 0.18
            nx = self.x + dx * self.speed
            ny = self.y + dy * self.speed
            r = 14
            if not self._wall_at(nx, self.y, r, walls):
                self.x = nx
            if not self._wall_at(self.x, ny, r, walls):
                self.y = ny

        if self.attack_cd > 0:    self.attack_cd -= 1
        if self.attack_anim > 0:  self.attack_anim -= 1
        if self.hit_flash > 0:    self.hit_flash -= 1
        if self.invincible > 0:   self.invincible -= 1

    def _wall_at(self, x, y, r, walls):
        for wx, wy, wr, wh in walls:
            if x - r < wx + wr and x + r > wx and y - r < wy + wh and y + r > wy:
                return True
        return False

    def attack(self, enemies, particles, floating_texts):
        if self.attack_cd > 0:
            return
        self.attack_cd = 25
        self.attack_anim = 14
        reach = 55
        ax = self.x + math.cos(self.facing) * reach
        ay = self.y + math.sin(self.facing) * reach
        for e in enemies:
            if not e.alive:
                continue
            if math.hypot(e.x - ax, e.y - ay) < 38:
                e.take_damage(1, particles, floating_texts)
                self.score += 10

    def draw(self, surf, cam_x, cam_y):
        sx = int(self.x - cam_x)
        sy = int(self.y - cam_y + math.sin(self.bob) * 1.5)

        # Shadow
        pygame.draw.ellipse(surf, (8, 10, 18), (sx - 13, sy + 14, 26, 9))

        # Flicker when invincible
        if self.invincible > 0 and (self.invincible // 4) % 2 == 0:
            return

        col = C_HIT[:3] if self.hit_flash > 0 else C_PLAYER

        # Cloak / body
        cloak_pts = [
            (sx, sy - 18),
            (sx + 13, sy + 12),
            (sx, sy + 8),
            (sx - 13, sy + 12),
        ]
        pygame.draw.polygon(surf, C_PLAYER_SH, cloak_pts)

        # Head
        pygame.draw.circle(surf, col, (sx, sy - 4), 13)
        pygame.draw.circle(surf, (200, 235, 255), (sx, sy - 4), 9)
        # Visor glint
        pygame.draw.line(surf, C_WHITE, (sx - 5, sy - 7), (sx + 5, sy - 7), 2)

        # Sword
        sword_len = 28
        if self.attack_anim > 0:
            swing_angle = self.facing + math.pi / 3 * (self.attack_anim / 14)
        else:
            swing_angle = self.facing
        ex = sx + math.cos(swing_angle) * sword_len
        ey = sy + math.sin(swing_angle) * sword_len
        hx = sx + math.cos(swing_angle) * 14
        hy = sy + math.sin(swing_angle) * 14
        pygame.draw.line(surf, C_SWORD, (int(hx), int(hy)), (int(ex), int(ey)), 4)
        pygame.draw.circle(surf, C_GOLD, (int(ex), int(ey)), 3)

        # Attack arc
        if self.attack_anim > 0:
            a_surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            pygame.draw.circle(a_surf, (*C_ATTACK[:3], 40), (sx, sy), 55)
            surf.blit(a_surf, (0, 0))


# ─── Game ─────────────────────────────────────────────────────────────────────
class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font_lg = pygame.font.SysFont("consolas", 32, bold=True)
        self.font_md = pygame.font.SysFont("consolas", 20, bold=True)
        self.font_sm = pygame.font.SysFont("consolas", 15)

        self.build_map()
        self.player = Player()
        self.enemies = []
        self.chests = []
        self.particles = []
        self.floating_texts = []
        self.spawn_entities()

        self.cam_x = 0.0
        self.cam_y = 0.0
        self.state = "play"   # play | pause | dead | win
        self.kill_count = 0
        self.tick = 0

    def build_map(self):
        self.walls = []
        self.floor_tiles = []
        for row in range(MAP_H):
            for col in range(MAP_W):
                tx = col * TILE_SIZE
                ty = row * TILE_SIZE
                if MAP[row][col] == 1:
                    self.walls.append((tx, ty, TILE_SIZE, TILE_SIZE))
                else:
                    self.floor_tiles.append((col, row))

    def spawn_entities(self):
        enemy_tiles = [(5,5),(18,5),(7,10),(20,10),(10,7),(15,12),(3,13),(22,3)]
        for tx, ty in enemy_tiles:
            if 0 <= ty < MAP_H and 0 <= tx < MAP_W and MAP[ty][tx] == 0:
                self.enemies.append(Enemy(tx, ty))
        for row in range(MAP_H):
            for col in range(MAP_W):
                if MAP[row][col] == 2:
                    self.chests.append(Chest(col, row))

    def run(self):
        while True:
            dt = self.clock.tick(FPS)
            self.tick += 1
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == "play":
                            self.state = "pause"
                        elif self.state == "pause":
                            self.state = "play"
                        elif self.state in ("dead","win"):
                            self.__init__(self.screen)
                    if event.key == pygame.K_SPACE and self.state == "play":
                        self.player.attack(self.enemies, self.particles, self.floating_texts)
                    if event.key == pygame.K_e and self.state == "play":
                        for chest in self.chests:
                            gold = chest.try_open(self.player.x, self.player.y)
                            if gold:
                                self.player.gold += gold
                                self.floating_texts.append(
                                    FloatingText(chest.x, chest.y - 20, f"+{gold}g", C_GOLD, 20))
                    if event.key == pygame.K_r and self.state in ("dead","win"):
                        self.__init__(self.screen)

            if self.state == "play":
                self.update()
            self.draw()

    def update(self):
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.walls)

        alive = [e for e in self.enemies if e.alive]
        for e in self.enemies:
            e.update(self.player.x, self.player.y, self.walls,
                     self.particles, self.floating_texts, self.player)

        self.kill_count = sum(1 for e in self.enemies if not e.alive)

        for c in self.chests:
            c.update()
        self.particles = [p for p in self.particles if p.life > 0]
        for p in self.particles:
            p.update()
        self.floating_texts = [t for t in self.floating_texts if t.life > 0]
        for t in self.floating_texts:
            t.update()

        # Camera
        target_cx = self.player.x - SCREEN_W // 2
        target_cy = self.player.y - SCREEN_H // 2
        self.cam_x = lerp(self.cam_x, target_cx, 0.1)
        self.cam_y = lerp(self.cam_y, target_cy, 0.1)

        if self.player.hp <= 0:
            self.state = "dead"
        if all(not e.alive for e in self.enemies):
            self.state = "win"

    def draw(self):
        self.screen.fill(C_BG)
        cx, cy = self.cam_x, self.cam_y

        # Floor
        for col, row in self.floor_tiles:
            tx = col * TILE_SIZE - cx
            ty = row * TILE_SIZE - cy
            if -TILE_SIZE < tx < SCREEN_W + TILE_SIZE and -TILE_SIZE < ty < SCREEN_H + TILE_SIZE:
                color = C_TILE_A if (col + row) % 2 == 0 else C_TILE_B
                pygame.draw.rect(self.screen, color, (tx, ty, TILE_SIZE, TILE_SIZE))
                # Subtle grid
                pygame.draw.rect(self.screen, (color[0]-5, color[1]-5, color[2]-5),
                                 (tx, ty, TILE_SIZE, TILE_SIZE), 1)

        # Walls
        for wx, wy, ww, wh in self.walls:
            sx = wx - cx; sy = wy - cy
            if -TILE_SIZE < sx < SCREEN_W + TILE_SIZE and -TILE_SIZE < sy < SCREEN_H + TILE_SIZE:
                pygame.draw.rect(self.screen, C_WALL, (sx, sy, ww, wh))
                pygame.draw.rect(self.screen, C_WALL_TOP, (sx, sy, ww, 8))
                pygame.draw.rect(self.screen, (25,30,48), (sx, sy, ww, wh), 1)

        # Chests
        for c in self.chests:
            c.draw(self.screen, cx, cy)

        # Particles
        for p in self.particles:
            p.draw(self.screen, cx, cy)

        # Enemies
        for e in self.enemies:
            e.draw(self.screen, cx, cy)

        # Player
        self.player.draw(self.screen, cx, cy)

        # Floating texts
        for t in self.floating_texts:
            t.draw(self.screen, cx, cy)

        # ── HUD ──
        self.draw_hud()

        if self.state == "pause":
            self.draw_overlay("⏸  PAUSED", "Press ESC to resume  •  R to restart")
        elif self.state == "dead":
            self.draw_overlay("☠  YOU DIED", f"Score: {self.player.score}  •  Press R to restart")
        elif self.state == "win":
            self.draw_overlay("🏆  ALL ENEMIES DEFEATED!",
                              f"Score: {self.player.score}  Gold: {self.player.gold}  •  Press R to play again")

        pygame.display.flip()

    def draw_hud(self):
        p = self.player
        # HP bar
        bar_w, bar_h = 200, 18
        hx, hy = 20, 20
        draw_rounded_rect(self.screen, (40, 15, 15), (hx, hy, bar_w, bar_h), 6)
        hp_ratio = max(0, p.hp / p.max_hp)
        hp_col = C_HEALTH if hp_ratio > 0.4 else C_HEALTH_LOW
        draw_rounded_rect(self.screen, hp_col, (hx, hy, int(bar_w * hp_ratio), bar_h), 6)
        draw_rounded_rect(self.screen, C_WHITE, (hx, hy, bar_w, bar_h), 6, alpha=0)
        hp_txt = self.font_sm.render(f"HP  {p.hp}/{p.max_hp}", True, C_WHITE)
        self.screen.blit(hp_txt, (hx + 6, hy + 2))

        # Gold
        gold_txt = self.font_md.render(f"⚙ {p.gold} gold", True, C_GOLD)
        self.screen.blit(gold_txt, (20, 48))

        # Score
        sc_txt = self.font_md.render(f"Score: {p.score}", True, C_WHITE)
        self.screen.blit(sc_txt, (20, 74))

        # Kills
        alive_count = sum(1 for e in self.enemies if e.alive)
        kill_txt = self.font_sm.render(f"Enemies: {alive_count} remaining", True, C_GRAY)
        self.screen.blit(kill_txt, (20, 100))

        # Controls reminder (bottom)
        ctrl = self.font_sm.render("WASD: Move   SPACE: Attack   E: Open chest   ESC: Pause", True, C_GRAY)
        self.screen.blit(ctrl, (SCREEN_W//2 - ctrl.get_width()//2, SCREEN_H - 26))

        # Attack cooldown indicator
        if p.attack_cd > 0:
            ratio = 1 - p.attack_cd / 25
            pygame.draw.arc(self.screen, C_SWORD,
                            (SCREEN_W//2 - 22, SCREEN_H - 60, 44, 44),
                            math.pi/2, math.pi/2 + ratio * 2 * math.pi, 4)
        else:
            pygame.draw.circle(self.screen, C_SWORD, (SCREEN_W//2, SCREEN_H - 38), 8)

    def draw_overlay(self, title, subtitle):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((5, 8, 15, 180))
        self.screen.blit(overlay, (0, 0))
        t = self.font_lg.render(title, True, C_WHITE)
        s = self.font_md.render(subtitle, True, C_GRAY)
        self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, SCREEN_H//2 - 40))
        self.screen.blit(s, (SCREEN_W//2 - s.get_width()//2, SCREEN_H//2 + 10))


# ─── Entry ────────────────────────────────────────────────────────────────────
def main():
    pygame.init()
    pygame.display.set_caption(TITLE)
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    Game(screen).run()


if __name__ == "__main__":
    main()
