# speed to high, stuck when lost and live = 0, glitchy,
import pygame
import sys
import math
import random
from dataclasses import dataclass

"""
Mario-like Platformer in Pygame - REFINED VERSION
-------------------------------------------------
- Walk/Run (hold SHIFT to run)
- Jump, gravity, friction
- Fall into the void => lose life
- Touch monster => lose a life (unless you stomp from above)
- 3 lives total; game over and restart prompt
- Collect coins; HUD coin counter
- Power-ups (randomized): SpeedBoost, JumpBoost, Star (invincibility)
- Time counter in HUD
- Simple particle effects
- Basic camera that follows the player
- Tilemap-based level with platforms, coins, enemies, powerups
- No external assets; everything drawn procedurally
- Menu system with high scores

Controls
--------
Left/Right: Arrow Keys or A/D
Jump: Space or W/Up
Run: Left Shift
Pause: Escape
Restart (after game over): R
Quit: Q

In Menu: 1/2/3 for options, or Arrow keys + Enter

Tested with Pygame 2.x
"""

# ------------------------- Config & Constants -------------------------
WIDTH, HEIGHT = 960, 540
FPS = 60
TILE = 48
GRAVITY = 0.60
MAX_FALL_SPEED = 16
FRICTION = 0.86
AIR_FRICTION = 0.98

debug_draw = False

# Colors
WHITE = (245, 245, 245)
BLACK = (18, 18, 18)
SKY = (135, 206, 235)
DARK_SKY = (100, 170, 210)
GREEN = (60, 170, 60)
GOLD = (255, 204, 0)
RED = (220, 60, 60)
ORANGE = (255, 140, 0)
BLUE = (60, 120, 220)
PURPLE = (150, 70, 200)
SILVER = (180, 180, 180)

# ------------------------- Helpers -------------------------

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

@dataclass
class Camera:
    x: float = 0.0
    y: float = 0.0
    def apply(self, rect: pygame.Rect) -> pygame.Rect:
        return rect.move(-self.x, -self.y)

# ------------------------- Particles -------------------------
class Particle:
    def __init__(self, pos, vel, radius, life, color):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.radius = radius
        self.life = life
        self.color = color
        self.age = 0
    def update(self, dt):
        self.age += dt
        self.pos += self.vel * dt
        self.vel.y += GRAVITY * 0.4 * dt
        self.radius *= 0.985
        return self.age < self.life and self.radius > 0.5
    def draw(self, surf, cam):
        if self.radius > 0.5:
            pygame.draw.circle(surf, self.color, (int(self.pos.x - cam.x), int(self.pos.y - cam.y)), int(self.radius))

# ------------------------- Entities -------------------------
class Entity(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vel = pygame.Vector2(0, 0)
        self.on_ground = False

class Platform(Entity):
    def __init__(self, x, y, w=TILE, h=TILE):
        super().__init__(x, y, w, h)
        self.color = (90, 90, 90)
        # Draw a simple bevel block
        self.image.fill((0, 0, 0, 0))
        pygame.draw.rect(self.image, (70, 70, 70), (0, 0, w, h), border_radius=6)
        pygame.draw.rect(self.image, (100, 100, 100), (4, 4, w-8, h-8), border_radius=6)

class JumpPad(Platform):
    def __init__(self, x, y):
        super().__init__(x, y, TILE, TILE//2)
        self.base_color = (80, 200, 80)
        self.image.fill((0, 0, 0, 0))
        pygame.draw.rect(self.image, (50, 140, 50), (0, 0, self.rect.w, self.rect.h), border_radius=6)
        pygame.draw.rect(self.image, (80, 200, 80), (4, 4, self.rect.w-8, self.rect.h-8), border_radius=6)

class Coin(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, TILE//2, TILE//2)
        self.base_y = y
        self.t = random.random()*math.tau
        self.value = 1
        self.collected = False
        self.draw_coin()
    def draw_coin(self):
        self.image = pygame.Surface((TILE//2, TILE//2), pygame.SRCALPHA)
        r = self.image.get_rect()
        pygame.draw.ellipse(self.image, GOLD, r)
        pygame.draw.ellipse(self.image, (255, 230, 100), r.inflate(-8, -8))
        pygame.draw.line(self.image, (255,220,60), (r.w*0.5, 6), (r.w*0.5, r.h-6), 4)
        self.rect = self.image.get_rect(topleft=self.rect.topleft)
    def update(self, dt):
        self.t += dt
        float_y = self.base_y + math.sin(self.t*4)*6
        self.rect.y = int(float_y)

class PowerUp(Entity):
    TYPES = ("speed", "jump", "star")
    COLORS = {"speed": ORANGE, "jump": BLUE, "star": PURPLE}
    def __init__(self, x, y, kind=None):
        super().__init__(x, y, TILE//2, TILE//2)
        self.kind = kind or random.choice(PowerUp.TYPES)
        self.t = random.random()*math.tau
        self.draw()
    def draw(self):
        self.image = pygame.Surface((self.rect.w, self.rect.h), pygame.SRCALPHA)
        r = self.image.get_rect()
        col = PowerUp.COLORS[self.kind]
        pygame.draw.rect(self.image, col, (0, 0, r.w, r.h), border_radius=10)
        pygame.draw.rect(self.image, WHITE, (6, 6, r.w-12, r.h-12), 2, border_radius=8)
        if self.kind == "star":
            # star icon
            points = []
            cx, cy, R, r = r.w/2, r.h/2, r.w*0.45, r.w*0.2
            for i in range(10):
                ang = i*math.pi/5
                rad = R if i%2==0 else r
                points.append((cx+rad*math.cos(ang), cy+rad*math.sin(ang)))
            pygame.draw.polygon(self.image, SILVER, points)
        elif self.kind == "speed":
            pygame.draw.polygon(self.image, WHITE, [(12, r.h-12), (r.w-12, r.h/2), (12, 12)])
        elif self.kind == "jump":
            pygame.draw.arc(self.image, WHITE, (6, 6, r.w-12, r.h-12), math.pi, 2*math.pi, 3)
        self.rect = self.image.get_rect(topleft=self.rect.topleft)
    def update(self, dt):
        self.t += dt
        # bobbing
        off = math.sin(self.t*3)*2
        self.rect.y += int(off)
        self.rect.y -= int(off)

class Enemy(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, TILE-8, TILE-8)
        self.speed = 2.0
        self.direction = 1
        self.alive = True
        self.bounce = 0
        self.image_base()
    def image_base(self):
        self.image = pygame.Surface((self.rect.w, self.rect.h), pygame.SRCALPHA)
        r = self.image.get_rect()
        pygame.draw.rect(self.image, RED, (0, 0, r.w, r.h), border_radius=10)
        pygame.draw.rect(self.image, (255, 160, 160), (4, 4, r.w-8, r.h-8), border_radius=8)
        pygame.draw.circle(self.image, BLACK, (int(r.w*0.35), int(r.h*0.35)), 5)
        pygame.draw.circle(self.image, BLACK, (int(r.w*0.65), int(r.h*0.35)), 5)
        self.rect = self.image.get_rect(topleft=self.rect.topleft)
    def update(self, dt, platforms):
        if not self.alive:
            self.vel.y += GRAVITY
            self.vel.y = clamp(self.vel.y, -MAX_FALL_SPEED, MAX_FALL_SPEED)
            self.rect.y += int(self.vel.y)
            return
        self.vel.x = self.speed * self.direction
        # Horizontal move & edge/obstacle detection
        self.rect.x += int(self.vel.x)
        collided = [p for p in platforms if self.rect.colliderect(p.rect)]
        for p in collided:
            if self.direction > 0:
                self.rect.right = p.rect.left
            else:
                self.rect.left = p.rect.right
            self.direction *= -1
        # Edge detection: if no ground ahead, turn around
        ahead_rect = self.rect.move(self.direction*10, 1)
        ahead_rect.bottom += 1
        ahead_rect.h += 2
        on_edge = True
        for p in platforms:
            ground_probe = pygame.Rect(ahead_rect.centerx-2, self.rect.bottom, 4, 6)
            if ground_probe.colliderect(p.rect):
                on_edge = False
                break
        if on_edge:
            self.direction *= -1
        # Gravity
        self.vel.y += GRAVITY
        self.vel.y = clamp(self.vel.y, -MAX_FALL_SPEED, MAX_FALL_SPEED)
        self.rect.y += int(self.vel.y)
        # Vertical collision
        collided = [p for p in platforms if self.rect.colliderect(p.rect)]
        for p in collided:
            if self.vel.y > 0:
                self.rect.bottom = p.rect.top
                self.vel.y = 0
                self.on_ground = True
            elif self.vel.y < 0:
                self.rect.top = p.rect.bottom
                self.vel.y = 0

class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, TILE-10, TILE-8)
        self.spawn = pygame.Vector2(x, y)
        self.speed = 0.1
        self.run_multiplier = 1.6
        self.jump_power = 14  # Increased from 12 to 15 for higher jumps
        self.double_jump = False
        self.can_double = True
        self.lives = 3
        self.invincible = False
        self.invincible_timer = 0
        self.hurt_timer = 0
        self.facing = 1
        self.coins = 0
        self.power_timers = {"speed":0, "jump":0, "star":0}
        self.anim_t = 0
        self.trail_cooldown = 0
        self.image_idle()
    def image_idle(self):
        w, h = self.rect.size
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        r = self.image.get_rect()
        pygame.draw.rect(self.image, (60, 120, 250), (0, 0, r.w, r.h), border_radius=8)
        pygame.draw.rect(self.image, (160, 200, 255), (4, 4, r.w-8, r.h-8), border_radius=6)
        # eyes
        ex = int(r.w*0.35) if self.facing<0 else int(r.w*0.65)
        pygame.draw.circle(self.image, BLACK, (ex, int(r.h*0.35)), 4)
        self.rect = self.image.get_rect(topleft=self.rect.topleft)
    def draw_shadow(self, surf, cam):
        shadow_rect = pygame.Rect(self.rect.x-6, self.rect.y+6, self.rect.w, self.rect.h)
        pygame.draw.rect(surf, (0,0,0,60), shadow_rect.move(-cam.x, -cam.y), border_radius=10)
    def add_trail(self, particles):
        if self.trail_cooldown <= 0:
            for _ in range(2):
                vel = (random.uniform(-10, 10), random.uniform(-10, 0))
                particles.append(Particle((self.rect.centerx, self.rect.centery), vel, random.randint(2,4), 0.25, WHITE))
            self.trail_cooldown = 0.03
    def update(self, keys, dt, platforms, particles):
        self.anim_t += dt
        self.trail_cooldown -= dt
        # Current buffs
        speed_mul = 1.0 + (0.5 if self.power_timers["speed"]>0 else 0.0)
        jump_mul = 1.0 + (0.35 if self.power_timers["jump"]>0 else 0.0)
        # Input
        desired = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            desired -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            desired += 1
        if desired != 0:
            self.facing = desired
        running = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        target_speed = self.speed * (self.run_multiplier if running else 1.0) * speed_mul
        # Accelerate toward target horizontal velocity
        self.vel.x += desired * target_speed
        # Apply friction
        if desired == 0:
            self.vel.x *= FRICTION if self.on_ground else AIR_FRICTION
        self.vel.x = clamp(self.vel.x, -8*speed_mul*(1.4 if running else 1.0), 8*speed_mul*(1.4 if running else 1.0))
        # Jump
        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
        if jump_pressed and (self.on_ground or (self.can_double and self.double_jump)):
            self.vel.y = -self.jump_power * jump_mul if self.on_ground else -self.jump_power*0.8 * jump_mul
            if not self.on_ground:
                self.can_double = False
            self.on_ground = False
            # jump particles
            for _ in range(8):
                particles.append(Particle((self.rect.centerx, self.rect.bottom), (random.uniform(-80,80), random.uniform(-160,-60)), random.randint(2,4), 0.4, WHITE))
        if not jump_pressed and self.vel.y < -3:
            self.vel.y = -3  # variable jump height
        # Gravity
        self.vel.y += GRAVITY
        self.vel.y = clamp(self.vel.y, -MAX_FALL_SPEED, MAX_FALL_SPEED)
        # Move horizontally
        self.rect.x += int(self.vel.x)
        collided = [p for p in platforms if self.rect.colliderect(p.rect)]
        for p in collided:
            if self.vel.x > 0:
                self.rect.right = p.rect.left
            elif self.vel.x < 0:
                self.rect.left = p.rect.right
            self.vel.x = 0
        # Move vertically
        self.rect.y += int(self.vel.y)
        self.on_ground = False
        collided = [p for p in platforms if self.rect.colliderect(p.rect)]
        for p in collided:
            if self.vel.y > 0:
                self.rect.bottom = p.rect.top
                self.vel.y = 0
                self.on_ground = True
                self.double_jump = True
                self.can_double = True
            elif self.vel.y < 0:
                self.rect.top = p.rect.bottom
                self.vel.y = 0
        # Invincibility timer
        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False
        # Power timers decay
        for k in self.power_timers:
            if self.power_timers[k] > 0:
                self.power_timers[k] -= dt
        # Trail when star is active
        if self.power_timers["star"] > 0:
            self.add_trail(particles)
        # Animate sprite facing
        self.image_idle()
    def hurt(self):
        if self.invincible:
            return False
        self.lives -= 1
        self.invincible = True
        self.invincible_timer = 1.5
        self.hurt_timer = 0.35
        return True
    def apply_power(self, kind):
        if kind == "speed":
            self.power_timers["speed"] = 8.0
        elif kind == "jump":
            self.power_timers["jump"] = 8.0
        elif kind == "star":
            self.power_timers["star"] = 6.0
            self.invincible = True
            self.invincible_timer = max(self.invincible_timer, 6.0)

# ------------------------- Level -------------------------
LEVELS = [
    [
        "........................................................................................",
        "........................................................................................",
        "........................................................................................",
        ".........................C...............C...................C..........................",
        "...............C...................................E....................................",
        "..............XXX...............XXXX........................XXXXX.......................",
        "...........X................C...............................................C...........",
        "..........X..E.................XXXXXX.............C....................E.................",
        ".......S............C..............................................XXXXXXX..........F...",
        "XXXXXXXXXXXXXXXXXXXXXXXXX..XXXXXXX..XXXXXXXXX..XXXXXXXXXXX..XXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    ],
    [
        "........................................................................................",
        "........................................................................................",
        "........................................................................................",
        ".........................C...............C...................C..........................",
        "...............C...................................E....................................",
        "..............XXX.......X.......XXXX........................XXXXX.......................",
        ".......................X....C...............................................C...........",
        ".............E........X........XXXXXX.............C....................E.................",
        ".......S............C..............................................XXXXXXX..........F...",
        "XXXXXXXXXXXXXXXXXXXXXXXXX.....XXXX..XXXXXXXXX..XXXXXXXXXXX..XXXXXXXXXXXX..XXXXXXXXXXXXXX",
    ],
    [
        "........................................................................................",
        "........................................................................................",
        "........................................................................................",
        "................C...........E......................C.E..............E..................",
        "...............XXX..................................XXX..................................",
        "........C....................................................C..........................",
        ".............E...........................C..............E...........E....................",
        "..............XXXX.........XXXX........................XXXX..............................",
        ".......S....................C.............E.............E........................E....F.",
        "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX....XXXXXXXXXXXX...XXXXXXXXXXXXXX...XXXXXXXXXXXX..XXXXXXXX",
    ],
    [
        "........................................................................................",
        "........................................................................................",
        "........................................................................................",
        "............................E........................E.................................",
        "........................................................................................",
        "........................................................................................",
        ".............E...........................C..............E................................",
        ".................................................................E.......................",
        ".......S....................C.............E.............E.................ECECECE....F.",
        "XXXXXXXXXXXXXXXX...XXXXXXXX....XXXXXXXXX.....XXXXXXXXXXXXX......XXX......XXXXXXXXXXXXXXXXX",
    ]
]

# Legend:
# X - platform block
# C - coin
# E - enemy
# S - player spawn
# (power-ups randomly placed later)

class Level:
    def __init__(self, tilemap):
        self.tilemap = tilemap
        self.platforms = []
        self.enemies = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.powers = pygame.sprite.Group()
        self.jumppads = []
        self.flag = None
        self.width = len(tilemap[0]) * TILE
        self.height = len(tilemap) * TILE
        self.spawn = pygame.Vector2(64, 64)
        self.generate()
    def generate(self):
        for y, row in enumerate(self.tilemap):
            for x, ch in enumerate(row):
                world_x, world_y = x*TILE, y*TILE
                if ch == 'X':
                    if random.random() < 0.06 and y>0 and self.tilemap[y-1][x] != 'X':
                        jp = JumpPad(world_x, world_y + TILE//2)
                        self.platforms.append(jp)
                        self.jumppads.append(jp)
                    else:
                        self.platforms.append(Platform(world_x, world_y))
                elif ch == 'E':
                    self.enemies.add(Enemy(world_x+8, world_y+8))
                elif ch == 'C':
                    self.coins.add(Coin(world_x+12, world_y+12))
                elif ch == 'S':
                    self.spawn = pygame.Vector2(world_x, world_y-20)
                elif ch == 'F':
                    self.flag = Flag(world_x, world_y - TILE)
        # sprinkle power-ups at coin locations
        for coin in list(self.coins)[:]:
            if random.random() < 0.14:
                self.coins.remove(coin)
                self.powers.add(PowerUp(coin.rect.x, coin.rect.y))
    def draw_background(self, surf, cam):
        # Parallax sky gradient
        surf.fill(SKY)
        horizon = HEIGHT//2
        for i in range(6):
            shade = (SKY[0]-i*5, SKY[1]-i*6, SKY[2]-i*8)
            pygame.draw.rect(surf, shade, (0, horizon+i*20, WIDTH, 20))
        # distant hills
        for i in range(5):
            cx = -cam.x*0.3 + i*380
            pygame.draw.ellipse(surf, (70, 180, 120), (cx% (WIDTH+400) - 200, HEIGHT-180, 400, 140))
        # clouds
        random.seed(0)
        for i in range(8):
            cx = int(-cam.x*0.4 + i*240) % (WIDTH+250) - 100
            cy = 80 + (i%3)*30
            pygame.draw.circle(surf, WHITE, (cx, cy), 20)
            pygame.draw.circle(surf, WHITE, (cx+25, cy+10), 18)
            pygame.draw.circle(surf, WHITE, (cx-25, cy+10), 16)
    def draw_tiles(self, surf, cam):
        for p in self.platforms:
            surf.blit(p.image, (p.rect.x - cam.x, p.rect.y - cam.y))
        if self.flag:
            surf.blit(self.flag.image, (self.flag.rect.x - cam.x, self.flag.rect.y - cam.y))

class Flag(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, TILE, TILE*2)
        self.image = pygame.Surface((self.rect.w, self.rect.h), pygame.SRCALPHA)
        pole_color = (200, 200, 200)
        pygame.draw.rect(self.image, pole_color, (self.rect.w//2 - 3, 0, 6, self.rect.h))
        pygame.draw.polygon(self.image, (255, 0, 0), [(self.rect.w//2, 10), (self.rect.w//2 + 30, 25), (self.rect.w//2, 40)])
        self.rect = self.image.get_rect(topleft=self.rect.topleft)

# ------------------------- Game -------------------------
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Mario-Style Pygame Platformer")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 22)
        self.big_font = pygame.font.SysFont("consolas", 48, bold=True)
        self.level_index = 0
        self.level = None
        self.player = None
        self.camera = Camera(0, 0)
        self.particles = []
        self.elapsed = 0.0
        self.game_over = False
        self.paused = False
        self.state = "menu"  # "menu", "game", "victory", "times", "name_entry"
        self.victory = False
        self.victory_time = 0.0
        self.menu_selection = 0
        self.name_buffer = ""
        self.keys_pressed = set()
        self.last_key_time = {}

    def load_level(self, index):
        if index < len(LEVELS):
            self.level = Level(LEVELS[index])
            self.player = Player(self.level.spawn.x, self.level.spawn.y)
        
    def next_level(self):
        if self.level_index + 1 < len(LEVELS):
            self.level_index += 1
            self.load_level(self.level_index)
        else:
            # All levels completed
            self.victory_time = self.elapsed
            self.state = "victory"
            self.game_over = True
            self.victory = True
    
    def check_flag(self):
        if self.level.flag and self.player.rect.colliderect(self.level.flag.rect):
            # Brief pause effect
            pygame.time.delay(300)
            self.next_level()
    
    def reset(self):
        self.level_index = 0
        self.load_level(self.level_index)
        self.camera = Camera(0, 0)
        self.particles.clear()
        self.elapsed = 0.0
        self.game_over = False
        self.paused = False
        self.victory = False
        self.state = "game"
    
    def update_camera(self):
        if not self.player:
            return
        # Smooth follow
        target_x = self.player.rect.centerx - WIDTH//2
        target_y = self.player.rect.centery - HEIGHT//2
        self.camera.x += (target_x - self.camera.x) * 0.08
        self.camera.y += (target_y - self.camera.y) * 0.06
        # Clamp to level bounds
        self.camera.x = clamp(self.camera.x, 0, max(0, self.level.width - WIDTH))
        self.camera.y = clamp(self.camera.y, 0, max(0, self.level.height - HEIGHT))
    
    def spawn_sparkles(self, pos, color=GOLD):
        for _ in range(14):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(40, 200)
            vel = (math.cos(ang)*spd, math.sin(ang)*spd)
            self.particles.append(Particle(pos, vel, random.randint(2,4), 0.5, color))
    
    def check_enemy_collisions(self):
        for e in list(self.level.enemies):
            if not e.alive: continue
            if self.player.rect.colliderect(e.rect):
                # Stomp check
                if self.player.vel.y > 1 and self.player.rect.bottom - e.rect.top < 16:
                    e.alive = False
                    e.vel = pygame.Vector2(self.player.facing*2, -10)
                    self.player.vel.y = -8
                    self.spawn_sparkles(e.rect.center, RED)
                else:
                    # Player gets hurt
                    if self.player.hurt():
                        # knockback
                        self.player.vel.x = -self.player.facing * 6
                        self.player.vel.y = -8
                        self.spawn_sparkles(self.player.rect.center, ORANGE)
                        if self.player.lives <= 0:
                            self.game_over = True
                            self.state = "game_over"   # <--- add this

    
    def check_collectibles(self):
        # Coins
        for coin in list(self.level.coins):
            if self.player.rect.colliderect(coin.rect):
                self.player.coins += coin.value
                self.level.coins.remove(coin)
                self.spawn_sparkles(coin.rect.center, GOLD)
        # Power-ups
        for power in list(self.level.powers):
            if self.player.rect.colliderect(power.rect):
                self.player.apply_power(power.kind)
                self.level.powers.remove(power)
                col = PowerUp.COLORS.get(power.kind, WHITE)
                self.spawn_sparkles(power.rect.center, col)
    def check_void(self):
        if self.player.rect.top > self.level.height + 200:
            if self.player.hurt():
                self.player.rect.topleft = self.level.spawn
                self.player.vel.xy = (0, 0)
            if self.player.lives <= 0:
                self.game_over = True
    def update(self, dt):
        if self.game_over or self.paused:
            return
        self.elapsed += dt
        keys = pygame.key.get_pressed()
        # Update enemies
        for e in self.level.enemies:
            e.update(dt, self.level.platforms)
        # Update coins & powerups animation
        for c in self.level.coins:
            c.update(dt)
        for p in self.level.powers:
            p.update(dt)
        # Player
        self.player.update(keys, dt, self.level.platforms + self.level.jumppads, self.particles)
        # Jump pads bounce
        for jp in self.level.jumppads:
            if self.player.rect.colliderect(jp.rect) and self.player.vel.y>=0:
                self.player.vel.y = -self.player.jump_power*1.2
                self.spawn_sparkles((self.player.rect.centerx, jp.rect.top), GREEN)
        # Collisions
        self.check_enemy_collisions()
        self.check_collectibles()
        self.check_flag()
        self.check_void()
        # Camera
        self.update_camera()
        # Particles
        self.particles[:] = [p for p in self.particles if p.update(dt)]
    def draw_hud(self, surf):
        # HUD bar background
        pygame.draw.rect(surf, (0,0,0,100), (0,0,WIDTH,36))
        # Time
        time_txt = f"TIME  {self.elapsed:6.2f}s"
        coin_txt = f"COINS  {self.player.coins:03d}"
        life_txt = f"LIVES  {self.player.lives}"
        # Render
        txt1 = self.font.render(time_txt, True, WHITE)
        txt2 = self.font.render(coin_txt, True, GOLD)
        txt3 = self.font.render(life_txt, True, WHITE)
        surf.blit(txt1, (16, 8))
        surf.blit(txt2, (WIDTH//2 - txt2.get_width()//2, 8))
        surf.blit(txt3, (WIDTH - txt3.get_width() - 16, 8))
        # Power icons
        x = WIDTH//2 + 160
        for k, label in (("speed","SPD"),("jump","JMP"),("star","STAR")):
            t = self.player.power_timers[k]
            if t>0:
                bar_w = 80
                pygame.draw.rect(surf, WHITE, (x, 8, bar_w, 20), 2, border_radius=6)
                inner = int((t / (8.0 if k!="star" else 6.0)) * (bar_w-4))
                pygame.draw.rect(surf, PowerUp.COLORS[k], (x+2, 10, inner, 16), border_radius=4)
                label_txt = self.font.render(label, True, WHITE)
                surf.blit(label_txt, (x - label_txt.get_width()-8, 8))
                x += bar_w + 40
    def draw(self):
        self.level.draw_background(self.screen, self.camera)
        # Tiles
        self.level.draw_tiles(self.screen, self.camera)
        # Collectibles
        for c in self.level.coins:
            self.screen.blit(c.image, (c.rect.x - self.camera.x, c.rect.y - self.camera.y))
        for p in self.level.powers:
            self.screen.blit(p.image, (p.rect.x - self.camera.x, p.rect.y - self.camera.y))
        # Enemies
        for e in self.level.enemies:
            self.screen.blit(e.image, (e.rect.x - self.camera.x, e.rect.y - self.camera.y))
        # Player shadow & sprite (blink when invincible)
        self.player.draw_shadow(self.screen, self.camera)
        blink = (int(self.elapsed*20)%2==0) if self.player.invincible else False
        if not blink:
            self.screen.blit(self.player.image, (self.player.rect.x - self.camera.x, self.player.rect.y - self.camera.y))
        # Particles on top
        for p in self.particles:
            p.draw(self.screen, self.camera)
        # HUD
        self.draw_hud(self.screen)
        # Debug
        if debug_draw:
            pygame.draw.rect(self.screen, (255,0,0), self.player.rect.move(-self.camera.x, -self.camera.y), 1)
    def draw_victory(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,160))
        self.screen.blit(overlay, (0,0))
        txt = self.big_font.render("YOU WON!", True, GOLD)
        time_txt = self.font.render(f"Time: {self.victory_time:.2f} s", True, WHITE)
        sub = self.font.render("Press Enter to save score", True, WHITE)
        name_txt = self.font.render(f"Name: {self.name_buffer}", True, WHITE)
        self.screen.blit(name_txt, (WIDTH//2 - name_txt.get_width()//2, HEIGHT//2 + 70))

        self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 40))
        self.screen.blit(time_txt, (WIDTH//2 - time_txt.get_width()//2, HEIGHT//2 + 10))
        self.screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 40))


    def draw_menu(self):
        self.screen.fill((0, 0, 0))
        color1 = (255, 255, 0) if self.menu_selection == 0 else (255, 255, 255)
        color2 = (255, 255, 0) if self.menu_selection == 1 else (255, 255, 255)
        color3 = (255, 255, 0) if self.menu_selection == 2 else (255, 255, 255)

        start = self.font.render("Start Game", True, color1)
        times = self.font.render("Time Achievements", True, color2)
        quit_txt = self.font.render("Quit", True, color3)
        # self.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//3))
        self.screen.blit(start, (WIDTH//2 - start.get_width()//2, HEIGHT//3 + 40))
        self.screen.blit(times, (WIDTH//2 - times.get_width()//2, HEIGHT//3 + 80))
        self.screen.blit(quit_txt, (WIDTH//2 - quit_txt.get_width()//2, HEIGHT//3 + 120))
        pygame.display.flip()

    def draw_times(self):
        self.screen.fill((0, 0, 0))
        title = self.font.render("Time Achievements", True, (255, 255, 0))
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
        try:
            with open("times.txt", "r") as f:
                scores = [line.strip().split(",") for line in f]
                scores.sort(key=lambda x: float(x[1]))
            for i, (name, t) in enumerate(scores[:10]):
                entry = self.font.render(f"{i+1}. {name} - {t}s", True, (255, 255, 255))
                self.screen.blit(entry, (WIDTH//2 - entry.get_width()//2, 100 + i*30))
        except FileNotFoundError:
            msg = self.font.render("No times recorded yet", True, (255, 255, 255))
            self.screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))
        pygame.display.flip()

    def draw_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,160))
        self.screen.blit(overlay, (0,0))
        txt = self.big_font.render("GAME OVER", True, WHITE)
        sub = self.font.render("Press R to restart or Q to quit", True, WHITE)
        self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 40))
        self.screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 16))
    def handle_menu_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.menu_selection = (self.menu_selection - 1) % 3
            elif event.key == pygame.K_DOWN:
                self.menu_selection = (self.menu_selection + 1) % 3
            elif event.key == pygame.K_RETURN:
                if self.menu_selection == 0:
                    self.reset()
                    self.state = "game"
                elif self.menu_selection == 1:
                    self.state = "times"
                elif self.menu_selection == 2:
                    pygame.quit(); sys.exit()


    def handle_victory_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and self.name_buffer:
                with open("times.txt", "a") as f:
                    f.write(f"{self.name_buffer},{self.victory_time:.2f}\n")
                self.state = "menu"
                self.name_buffer = ""
            elif event.key == pygame.K_BACKSPACE:
                self.name_buffer = self.name_buffer[:-1]
            elif event.unicode.isprintable():
                self.name_buffer += event.unicode

    def handle_times_input(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.state = "menu"

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.paused = not self.paused
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.reset()
                    if event.key == pygame.K_q:
                        pygame.quit(); sys.exit()
    def run(self):
        while True:
            dt_ms = self.clock.tick(FPS)
            dt = dt_ms / 1000.0
            

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if self.state == "menu":
                    self.handle_menu_input(event)
                elif self.state == "victory":
                    self.handle_victory_input(event)
                    
                elif self.state == "times":
                    self.handle_times_input(event)
                elif self.state == "game_over":
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            self.reset()
                        elif event.key == pygame.K_q:
                            pygame.quit(); sys.exit()



            if self.state == "menu":
                self.draw_menu()
            elif self.state == "game":
                keys = pygame.key.get_pressed()
                self.player.update(keys, dt, self.level.platforms + self.level.jumppads, self.particles)
                self.check_flag()
                self.screen.fill(SKY)
                # self.level.draw(self.screen)
                self.screen.blit(self.player.image, self.player.rect)
                self.update(dt)
                self.draw()
                
                pygame.display.flip()
                
            elif self.state == "victory":
                self.draw_victory()
            elif self.state == "times":
                self.draw_times()
            


if __name__ == '__main__':
    Game().run()
