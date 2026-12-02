"""Show scannable social profiles in MyConnect."""

import os
import sys


APP_DIR = "/system/apps/myconnect"
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)
badge.mode(HIRES | VSYNC)

WIDTH = screen.width
HEIGHT = screen.height
QR_SIZE = min(WIDTH - 56, HEIGHT - 130)
QR_PAD = 12
CONTACT_NAME = "Nobo"

BACKGROUND = color.rgb(175, 145, 239)
PANEL = color.rgb(47, 31, 91)
SURFACE = color.rgb(235, 225, 255)
INK = color.rgb(34, 24, 67)
WHITE = color.rgb(255, 255, 255)
DIM = color.rgb(99, 82, 139)
ACCENT = color.rgb(56, 238, 255)
LIME = color.rgb(205, 255, 58)
ERROR = color.rgb(255, 104, 115)
CARD_BACKGROUND = color.rgb(243, 235, 213)
CARD_INK = color.rgb(31, 32, 29)
CARD_RED = color.rgb(194, 54, 45)
CARD_BLUE = color.rgb(48, 111, 168)
CARD_GOLD = color.rgb(232, 183, 54)
CONTACT_BACKGROUND = color.rgb(232, 235, 226)
CONTACT_SURFACE = color.rgb(250, 250, 245)
CONTACT_INK = color.rgb(35, 39, 38)

PROFILES = (
    ("LinkedIn", "https://www.linkedin.com/in/nobo"),
    ("X", "https://x.com/cnobodit"),
    ("Instagram", "https://www.instagram.com/01.noch/"),
)

profile_index = 0
theme_index = 2
qr_image = None
qr_url = None
qr_error = ""


def build_qr():
    global qr_image, qr_url, qr_error

    _name, url = PROFILES[profile_index]
    qr_image = None
    qr_url = url
    qr_error = ""
    if not url:
        return
    if not url.startswith("https://"):
        qr_error = "Profile URL must start with https://"
        return

    try:
        qr_image = image.qr(url, image.QR_LOW, 2)
    except ValueError:
        qr_error = "URL is too long for a QR code"


def center_text(text, y, pen, typeface):
    screen.font = typeface
    screen.pen = pen
    text_width, _ = screen.measure_text(text)
    screen.text(text, (WIDTH - text_width) // 2, y)


def draw_wrapped_text(text, x, y, max_width, pen, typeface, line_height):
    screen.font = typeface
    screen.pen = pen
    line = ""
    for character in text:
        candidate = line + character
        if line and screen.measure_text(candidate)[0] > max_width:
            screen.text(line, x, y)
            y += line_height
            line = character
        else:
            line = candidate
    if line:
        screen.text(line, x, y)


def draw_nav_arrow(x, direction, active):
    y = HEIGHT - 39
    screen.pen = PANEL if theme_index == 0 else CARD_INK
    screen.shape(shape.circle(x, y, 13))
    if theme_index == 0:
        screen.pen = LIME if active else ACCENT
    else:
        screen.pen = CARD_GOLD if active else CARD_BLUE
    if direction < 0:
        screen.line(x + 3, y - 5, x - 2, y)
        screen.line(x - 2, y, x + 3, y + 5)
    else:
        screen.line(x - 3, y - 5, x + 2, y)
        screen.line(x + 2, y, x - 3, y + 5)


def draw_pixel_club(x, y, pen):
    rows = (
        (3,),
        (2, 3, 4),
        (1, 2, 3, 4, 5),
        (2, 3, 4),
        (0, 1, 2, 4, 5, 6),
        (0, 1, 2, 3, 4, 5, 6),
        (1, 2, 3, 4, 5),
        (2, 3, 4),
        (3,),
        (3,),
    )
    pixel = 4
    screen.pen = pen
    for row, columns in enumerate(rows):
        for column in columns:
            screen.shape(
                shape.rectangle(x + column * pixel, y + row * pixel, pixel, pixel)
            )


def draw_backdrop():
    if theme_index == 0:
        screen.pen = BACKGROUND
        screen.clear()

        screen.pen = PANEL
        screen.shape(shape.rounded_rectangle(8, 8, WIDTH - 16, HEIGHT - 16, 13))
        screen.pen = ACCENT
        screen.shape(shape.rounded_rectangle(14, 14, WIDTH - 28, HEIGHT - 28, 12))
        screen.pen = LIME
        screen.shape(shape.rounded_rectangle(11, 11, WIDTH - 28, HEIGHT - 28, 12))
        screen.pen = SURFACE
        screen.shape(shape.rounded_rectangle(17, 15, WIDTH - 34, HEIGHT - 31, 10))
        return

    if theme_index == 1:
        screen.pen = CARD_BACKGROUND
        screen.clear()
        screen.pen = CARD_INK
        screen.shape(shape.rectangle(8, 8, WIDTH - 16, 3))
        screen.shape(shape.rectangle(8, 8, 4, HEIGHT - 16))
        screen.shape(shape.rectangle(WIDTH - 12, 8, 4, HEIGHT - 16))
        screen.shape(shape.rectangle(8, HEIGHT - 12, WIDTH - 16, 4))
        screen.font = font.sins
        screen.pen = CARD_RED
        screen.text("J", 32, 60)
        screen.pen = CARD_BLUE
        screen.text("J", WIDTH - 38, 60)
        draw_pixel_club(18, 72, CARD_RED)
        draw_pixel_club(WIDTH - 46, 72, CARD_BLUE)
        screen.pen = CARD_RED
        screen.shape(shape.rectangle(12, 8, 8, 4))
        screen.shape(shape.rectangle(WIDTH - 20, HEIGHT - 12, 8, 4))
        screen.pen = CARD_GOLD
        screen.shape(shape.rectangle(20, 8, 8, 4))
        screen.shape(shape.rectangle(WIDTH - 28, HEIGHT - 12, 8, 4))
        return

    screen.pen = CONTACT_BACKGROUND
    screen.clear()
    screen.pen = CONTACT_INK
    screen.shape(shape.rectangle(9, 9, WIDTH - 18, HEIGHT - 18))
    screen.pen = CONTACT_SURFACE
    screen.shape(shape.rectangle(12, 12, WIDTH - 24, HEIGHT - 24))


def draw_qr(url):
    if theme_index == 2:
        left = WIDTH - 20 - QR_SIZE - QR_PAD
        top = (HEIGHT - QR_SIZE) // 2
    else:
        left = (WIDTH - QR_SIZE) // 2
        top = 52
    if theme_index == 0:
        screen.pen = ACCENT
        screen.shape(
            shape.rounded_rectangle(
                left - QR_PAD - 3,
                top - QR_PAD - 3,
                QR_SIZE + (QR_PAD + 3) * 2,
                QR_SIZE + (QR_PAD + 3) * 2,
                7,
            )
        )
        screen.pen = WHITE
        screen.shape(
            shape.rounded_rectangle(
                left - QR_PAD,
                top - QR_PAD,
                QR_SIZE + QR_PAD * 2,
                QR_SIZE + QR_PAD * 2,
                5,
            )
        )
    elif theme_index == 1:
        screen.pen = CARD_INK
        screen.shape(
            shape.rectangle(
                left - QR_PAD - 3,
                top - QR_PAD - 3,
                QR_SIZE + (QR_PAD + 3) * 2,
                QR_SIZE + (QR_PAD + 3) * 2,
            )
        )
        screen.pen = CARD_RED
        screen.shape(
            shape.rectangle(
                left - QR_PAD - 1,
                top - QR_PAD - 1,
                QR_SIZE + (QR_PAD + 1) * 2,
                QR_SIZE + (QR_PAD + 1) * 2,
            )
        )
        screen.pen = WHITE
        screen.shape(
            shape.rectangle(
                left - QR_PAD,
                top - QR_PAD,
                QR_SIZE + QR_PAD * 2,
                QR_SIZE + QR_PAD * 2,
            )
        )
    else:
        screen.pen = WHITE
        screen.shape(
            shape.rectangle(
                left - QR_PAD,
                top - QR_PAD,
                QR_SIZE + QR_PAD * 2,
                QR_SIZE + QR_PAD * 2,
            )
        )
    screen.blit(
        qr_image,
        rect(0, 0, qr_image.width, qr_image.height),
        rect(left, top, QR_SIZE, QR_SIZE),
    )
    if theme_index != 2:
        shown_url = url.split("://", 1)[-1]
        while shown_url and screen.measure_text(shown_url)[0] > WIDTH - 32:
            shown_url = shown_url[:-1]
        center_text(shown_url, HEIGHT - 59, INK if theme_index == 0 else CARD_INK, font.nope)


def draw_contact_details(url):
    draw_wrapped_text(
        CONTACT_NAME.upper(),
        28,
        87,
        122,
        CONTACT_INK,
        font.sins,
        16,
    )
    draw_wrapped_text(
        url,
        28,
        119,
        122,
        CONTACT_INK,
        font.nope,
        10,
    )


def update():
    global profile_index, theme_index

    changed = False
    left = badge.pressed(BUTTON_LEFT)
    right = badge.pressed(BUTTON_RIGHT)
    up = badge.pressed(BUTTON_UP)
    down = badge.pressed(BUTTON_DOWN)
    if up:
        theme_index = (theme_index - 1) % 3
    elif down:
        theme_index = (theme_index + 1) % 3
    if right:
        profile_index = (profile_index + 1) % len(PROFILES)
        changed = True
    if left:
        profile_index = (profile_index - 1) % len(PROFILES)
        changed = True
    if changed:
        build_qr()

    draw_backdrop()

    title, url = PROFILES[profile_index]
    if theme_index == 2:
        draw_contact_details(url)
    else:
        ink = INK if theme_index == 0 else CARD_INK
        center_text("LET'S CONNECT ON", 12, ink, font.ark)
        screen.font = font.nope
        screen.pen = DIM if theme_index == 0 else CARD_RED
        screen.text("%02d / %02d" % (profile_index + 1, len(PROFILES)), 16, 17)
        center_text(title.upper(), 26, ink, font.nope)

    if qr_image is not None and qr_url == url:
        draw_qr(url)
    else:
        message = qr_error or "Add your exact profile URL"
        error_color = ERROR if theme_index == 0 else CARD_RED
        center_text(message, HEIGHT // 2 - 7, error_color if qr_error else ink, font.sins)
        if not qr_error:
            center_text("No placeholder QR is shown", HEIGHT // 2 + 13, ink, font.nope)

    if theme_index != 2:
        draw_nav_arrow(49, -1, badge.touched(BUTTON_LEFT))
        draw_nav_arrow(WIDTH - 49, 1, badge.touched(BUTTON_RIGHT))


build_qr()
run(update)
