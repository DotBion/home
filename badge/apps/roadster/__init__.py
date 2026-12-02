"""Drive the Roadster up The Ramp and stick the landing."""

import math
import os
import sys

from badgeware import State


APP_DIR = "/system/apps/roadster"
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)
badge.mode(HIRES | VSYNC)
screen.font = font.nope

WIDTH = screen.width
HEIGHT = screen.height
GROUND_Y = int(HEIGHT * 0.78)
SCALE = 1.15
CAR_X = int(WIDTH * 0.39)
ROAD_THICKNESS = 7
G = 9.81
AIR_MAX = 250.0
MAX_FRAME = 50

FLAT = 64.0
RAMP_RADIUS = 27.0
VERTICAL = 30.0
TOP_RADIUS = 34.0
RAMP_END = FLAT + RAMP_RADIUS * math.pi / 2 + VERTICAL + TOP_RADIUS * math.pi / 2
RAMP_TOP_Y = RAMP_RADIUS + VERTICAL + TOP_RADIUS

SKY = color.rgb(8, 14, 26)
SKY_LINE = color.rgb(23, 36, 54)
GROUND = color.rgb(16, 23, 31)
ROAD = color.rgb(47, 57, 68)
ROAD_EDGE = color.rgb(255, 64, 82)
WHITE = color.rgb(238, 244, 249)
DIM = color.rgb(142, 158, 174)
CYAN = color.rgb(70, 216, 255)
GOLD = color.rgb(255, 201, 72)
RED = color.rgb(255, 76, 91)
GREEN = color.rgb(92, 238, 153)
CAR_BODY = color.rgb(231, 236, 241)
CAR_DARK = color.rgb(28, 37, 49)
WINDOW = color.rgb(16, 27, 40)

record = {"best_score": 0, "clean_landings": 0}
State.load("roadster", record)
if type(record.get("best_score")) is not int or record["best_score"] < 0:
    record["best_score"] = 0
if type(record.get("clean_landings")) is not int or record["clean_landings"] < 0:
    record["clean_landings"] = 0


def clamp(value, low, high):
    return max(low, min(high, value))


def wrap_angle(value):
    while value > math.pi:
        value -= math.pi * 2
    while value < -math.pi:
        value += math.pi * 2
    return value


def track_at(distance):
    s = clamp(distance, 0, RAMP_END)
    if s <= FLAT:
        return s, 0.0, 0.0, 0.0

    s -= FLAT
    first_arc = RAMP_RADIUS * math.pi / 2
    if s <= first_arc:
        theta = s / RAMP_RADIUS
        return (
            FLAT + RAMP_RADIUS * math.sin(theta),
            RAMP_RADIUS * (1 - math.cos(theta)),
            theta,
            RAMP_RADIUS,
        )

    s -= first_arc
    if s <= VERTICAL:
        return FLAT + RAMP_RADIUS, RAMP_RADIUS + s, math.pi / 2, 0.0

    s -= VERTICAL
    theta = math.pi / 2 + s / TOP_RADIUS
    return (
        FLAT + RAMP_RADIUS + TOP_RADIUS * (math.sin(theta) - 1),
        RAMP_RADIUS + VERTICAL - TOP_RADIUS * math.cos(theta),
        theta,
        TOP_RADIUS,
    )


class Roadster:
    TITLE = 0
    DRIVE = 1
    AIR = 2
    RESULT = 3

    def __init__(self):
        self.state = self.TITLE
        self.reset()

    def reset(self):
        self.state = self.DRIVE
        self.s = 0.0
        self.speed = 0.0
        self.x, self.y, self.angle, _ = track_at(self.s)
        self.vx = 0.0
        self.vy = 0.0
        self.angular_speed = 0.0
        self.roll_progress = 0.0
        self.air = AIR_MAX
        self.fans = True
        self.airtime = 0.0
        self.rolls = 0
        self.boost_used = False
        self.clean = False
        self.score = 0
        self.result_label = ""

    def launch(self):
        _, _, self.angle, _ = track_at(self.s)
        self.x, self.y, _, _ = track_at(self.s)
        self.vx = math.cos(self.angle) * self.speed
        self.vy = math.sin(self.angle) * self.speed
        self.angular_speed = 0.0
        self.roll_progress = 0.0
        self.airtime = 0.0
        self.state = self.AIR

    def finish(self, clean):
        self.clean = clean
        self.score = int(self.speed * 5 + self.airtime * 35 + self.rolls * 700)
        if clean:
            self.score += 1200
            record["clean_landings"] += 1
        if self.score > record["best_score"]:
            record["best_score"] = self.score
        State.save("roadster", record)
        self.result_label = "CLEAN LANDING!" if clean else "WIPEOUT!"
        self.state = self.RESULT

    def update(self):
        if badge.pressed(BUTTON_SELECT):
            if self.state in (self.TITLE, self.RESULT):
                self.reset()
                return
        if self.state == self.TITLE or self.state == self.RESULT:
            return

        dt = min(badge.ticks_delta, MAX_FRAME) / 1000
        if badge.pressed(BUTTON_MENU) and self.state == self.DRIVE:
            self.fans = not self.fans

        if self.state == self.DRIVE:
            self.step_drive(dt)
        else:
            self.step_air(dt)

    def step_drive(self, dt):
        x, y, angle, radius = track_at(self.s)
        throttle = 1.0 if badge.held(BUTTON_UP) else 0.0
        brake = 1.0 if badge.held(BUTTON_DOWN) else 0.0
        boosting = badge.held(BUTTON_SELECT) and self.air > 0.5
        lifting = badge.held(BUTTON_BACK) and self.air > 0.5
        if boosting:
            self.boost_used = True

        acceleration = 12.5 * throttle - 16.0 * brake
        if boosting:
            acceleration += 22.0
            self.air = max(0.0, self.air - 26.0 * dt)
        if radius:
            acceleration -= G * math.sin(angle)
        acceleration -= 0.35 + self.speed * self.speed * 0.00055
        if throttle == 0 and brake == 0 and not boosting:
            acceleration -= 0.6

        if lifting:
            self.air = max(0.0, self.air - 16.0 * dt)
            self.launch()
            self.vx += -math.sin(self.angle) * 11.0 * dt
            self.vy += math.cos(self.angle) * 11.0 * dt
            self.step_air(dt)
            return

        self.speed = clamp(self.speed + acceleration * dt, 0.0, 34.0)
        if not boosting:
            self.air = min(AIR_MAX, self.air + 9.0 * dt)

        if radius:
            normal_force = self.speed * self.speed / radius + G * math.cos(angle)
            if self.fans:
                normal_force += 2 * G
            if normal_force < 0.4:
                self.x, self.y, self.angle, _ = x, y, angle, radius
                self.launch()
                return

        self.s += self.speed * dt
        if self.s >= RAMP_END:
            self.s = RAMP_END
            self.launch()
            return
        self.x, self.y, self.angle, _ = track_at(self.s)

    def step_air(self, dt):
        throttle = 1.0 if badge.held(BUTTON_UP) else 0.0
        boosting = badge.held(BUTTON_SELECT) and self.air > 0.5
        lifting = badge.held(BUTTON_BACK) and self.air > 0.5
        turning = int(badge.held(BUTTON_RIGHT)) - int(badge.held(BUTTON_LEFT))

        if boosting:
            self.boost_used = True
            self.air = max(0.0, self.air - 26.0 * dt)
            self.vx += math.cos(self.angle) * 22.0 * dt
            self.vy += math.sin(self.angle) * 22.0 * dt
        if lifting:
            self.air = max(0.0, self.air - 16.0 * dt)
            self.vx += -math.sin(self.angle) * 18.0 * dt
            self.vy += math.cos(self.angle) * 18.0 * dt
        if throttle:
            self.vx += math.cos(self.angle) * 3.0 * dt
            self.vy += math.sin(self.angle) * 3.0 * dt
        if not boosting and not lifting:
            self.air = min(AIR_MAX, self.air + 2.0 * dt)

        self.angular_speed += turning * 7.5 * dt
        if not turning:
            self.angular_speed += clamp(-self.angle * 1.6, -3.0, 3.0) * dt
        self.angular_speed *= math.exp(-2.2 * dt if turning else -4.5 * dt)
        turn = self.angular_speed * dt
        self.roll_progress += abs(turn)
        while self.roll_progress >= math.pi * 2:
            self.roll_progress -= math.pi * 2
            self.rolls += 1
        self.angle = wrap_angle(self.angle + turn)
        self.vy -= G * dt
        self.vx *= 1.0 - 0.00045 * dt
        self.vy *= 1.0 - 0.00045 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.airtime += dt

        if self.y <= 0:
            upright = abs(wrap_angle(self.angle)) < 0.58
            soft = self.vy > -13.5
            self.finish(upright and soft)

    def draw(self):
        draw_scene(self)


def point_on_screen(x, y, camera_x):
    return (
        CAR_X + (x - camera_x) * SCALE,
        GROUND_Y - y * SCALE,
    )


def draw_poly(points, pen):
    screen.pen = pen
    screen.shape(shape.custom([vec2(x, y) for x, y in points]))


def draw_track(camera_x):
    sample_count = 64
    for index in range(sample_count):
        s0 = RAMP_END * index / sample_count
        s1 = RAMP_END * (index + 1) / sample_count
        x0, y0, a0, _ = track_at(s0)
        x1, y1, a1, _ = track_at(s1)
        nx0, ny0 = math.sin(a0), -math.cos(a0)
        nx1, ny1 = math.sin(a1), -math.cos(a1)
        p0 = point_on_screen(x0, y0, camera_x)
        p1 = point_on_screen(x1, y1, camera_x)
        b0 = point_on_screen(x0 + nx0 * ROAD_THICKNESS, y0 + ny0 * ROAD_THICKNESS, camera_x)
        b1 = point_on_screen(x1 + nx1 * ROAD_THICKNESS, y1 + ny1 * ROAD_THICKNESS, camera_x)
        draw_poly((p0, p1, b1, b0), ROAD)
        draw_poly((p0, p1, (p1[0], p1[1] + 2), (p0[0], p0[1] + 2)), ROAD_EDGE)


def draw_car(car, camera_x):
    px, py = point_on_screen(car.x, car.y + 2.8, camera_x)
    c = math.cos(car.angle)
    s = math.sin(car.angle)

    def local_points(points):
        out = []
        for lx, ly in points:
            wx = car.x + c * lx - s * ly
            wy = car.y + c * ly + s * lx
            out.append(point_on_screen(wx, wy, camera_x))
        return out

    if car.state == car.AIR and badge.held(BUTTON_SELECT) and car.air > 0:
        draw_poly(local_points(((-17, 0), (-31, 4), (-25, 0), (-31, -4))), CYAN)
    draw_poly(local_points(((-17, -4), (-14, 1), (-9, 6), (7, 6), (17, 1), (16, -4))), CAR_BODY)
    draw_poly(local_points(((-7, 5), (-2, 10), (7, 9), (12, 4))), WINDOW)
    draw_poly(local_points(((-13, -2), (14, -2), (14, -4), (-13, -4))), CAR_DARK)
    for wheel_x in (-10, 10):
        wx = car.x + c * wheel_x
        wy = car.y + s * wheel_x
        sx, sy = point_on_screen(wx, wy, camera_x)
        screen.pen = CAR_DARK
        screen.shape(shape.circle(sx, sy, 3.6))
        screen.pen = CYAN
        screen.shape(shape.circle(sx, sy, 1.3))
    screen.pen = GOLD
    screen.line(px + 11 * c, py - 11 * s, px + 15 * c, py - 15 * s)


def centered(text, y, pen=WHITE, typeface=None):
    if typeface is not None:
        screen.font = typeface
    screen.pen = pen
    width, _ = screen.measure_text(text)
    screen.text(text, (WIDTH - width) / 2, y)


def draw_sky():
    screen.pen = SKY
    screen.clear()
    screen.pen = SKY_LINE
    for y in range(24, GROUND_Y, 26):
        screen.rectangle(0, y, WIDTH, 1)
    for i in range(11):
        x = (i * 47 + 19) % WIDTH
        y = 18 + (i * 23) % 100
        screen.pen = DIM if i % 3 else CYAN
        screen.shape(shape.circle(x, y, 1))
    screen.pen = GROUND
    screen.rectangle(0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y)
    screen.pen = SKY_LINE
    for x in range(-20, WIDTH + 20, 32):
        screen.line(x, GROUND_Y, x - 18, HEIGHT)


def draw_hud(car):
    screen.pen = color.rgb(9, 15, 24, 220)
    screen.rectangle(0, 0, WIDTH, 35)
    screen.font = font.nope
    screen.pen = DIM
    screen.text("ROADSTER // THE RAMP", 10, 4)
    mph = int(car.speed * 2.237) if car.state == car.DRIVE else int(math.sqrt(car.vx * car.vx + car.vy * car.vy) * 2.237)
    screen.pen = WHITE
    screen.text("%03d MPH" % mph, 10, 18)
    screen.pen = DIM
    screen.text("AIR", 132, 7)
    screen.pen = color.rgb(39, 54, 69)
    screen.rectangle(160, 10, 84, 7)
    screen.pen = CYAN if car.air > 55 else RED
    screen.rectangle(160, 10, int(84 * car.air / AIR_MAX), 7)
    screen.pen = GOLD if car.fans else DIM
    screen.text("FAN ON" if car.fans else "FAN OFF", 255, 7)
    progress = int(100 * min(car.s, RAMP_END) / RAMP_END)
    screen.pen = DIM
    screen.text("RAMP %d%%" % progress, WIDTH - 82, 21)
    screen.pen = ROAD_EDGE if car.state == car.AIR else SKY_LINE
    screen.rectangle(0, HEIGHT - 4, WIDTH, 4)
    if car.state == car.DRIVE:
        screen.pen = CYAN
        screen.rectangle(0, HEIGHT - 4, int(WIDTH * min(car.s / RAMP_END, 1)), 4)
    elif car.state == car.AIR:
        screen.pen = GOLD
        screen.rectangle(0, HEIGHT - 4, int(WIDTH * min(car.airtime / 4.0, 1)), 4)


def draw_scene(car):
    draw_sky()
    camera_x = car.x - (CAR_X / SCALE)
    draw_track(camera_x)
    draw_car(car, camera_x)
    draw_hud(car)

    if car.state == car.TITLE:
        screen.pen = color.rgb(5, 10, 18, 220)
        screen.rectangle(24, 52, WIDTH - 48, 113)
        centered("ROADSTER", 60, CYAN, font.ark)
        centered("THE RAMP", 91, WHITE, font.sins)
        centered("Fan suction. Rocket boost. One clean landing.", 117, DIM)
        centered("UP DRIVE   DOWN BRAKE   SELECT BOOST", 137, GOLD)
        centered("BACK LIFT   LEFT / RIGHT ROLL   MENU FAN", 151, DIM)
        if int(badge.ticks / 500) % 2:
            centered("PRESS SELECT TO START", 177, WHITE)
        centered("BEST %06d   CLEAN %d" % (record["best_score"], record["clean_landings"]), 207, DIM)
    elif car.state == car.RESULT:
        screen.pen = color.rgb(5, 10, 18, 225)
        screen.rectangle(48, 57, WIDTH - 96, 116)
        centered(car.result_label, 68, GREEN if car.clean else RED, font.ark)
        centered("SCORE  %06d" % car.score, 108, WHITE, font.sins)
        centered("ROLLS %d   AIR %.1fs" % (car.rolls, car.airtime), 137, DIM)
        centered("BEST  %06d" % record["best_score"], 158, GOLD)
        centered("PRESS SELECT TO DRIVE AGAIN", 194, WHITE)


game = Roadster()
game.state = game.TITLE


def update():
    game.update()
    game.draw()


run(update)
