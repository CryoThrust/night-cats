from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageColor
import math, numpy as np, random
from math import sin, cos, pi
from pathlib import Path
import argparse

parser = argparse.ArgumentParser(
    description="Generate both scene backgrounds from the project directory."
)
parser.add_argument("font", help="Path to a local font supporting Chinese characters")
parser.add_argument(
    "--index", type=int, default=0, help="Face index in a font collection"
)
parser.add_argument("--latin", help="Optional Latin title font")
args = parser.parse_args()
cn, latin = args.font, args.latin or args.font
Path("art/scene").mkdir(parents=True, exist_ok=True)
W, H = 1080, 1800


def rgb(s):
    return np.array(ImageColor.getrgb("#" + s), float)


def fnt(sz, eng=False):
    return ImageFont.truetype(
        latin if eng else cn, sz, index=0 if eng and args.latin else args.index
    )


def txt(x, y, t, sz, c, sw=0, sc=None, eng=False):
    d.text(
        (x, y),
        t,
        font=fnt(sz, eng),
        anchor="mm",
        fill="#" + c,
        stroke_width=sw,
        stroke_fill="#" + (sc or c),
    )


def circ(x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), fill="#" + c)


def rr(box, r, c, stroke=None, w=1):
    d.rounded_rectangle(
        box, r, fill="#" + c, outline="#" + stroke if stroke else None, width=w
    )


def soft(box, r, c, blur, alpha=180):
    layer = Image.new("RGBA", (W, H))
    ImageDraw.Draw(layer).rounded_rectangle(
        box, r, fill=tuple(rgb(c).astype(int)) + (alpha,)
    )
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def glow(x, y, r, c, alpha):
    soft((x - r, y - r, x + r, y + r), r, c, r * 0.7, alpha)


def star(x, y, r, c, five=False, angle=0):
    n = 5 if five else 4
    pts = []
    for j in range(n * 2):
        a = j * pi / n - pi / 2 + angle
        v = r if j % 2 == 0 else r * (0.52 if five else 0.28)
        pts.append((x + v * cos(a) * (1 if five else 0.78), y + v * sin(a)))
    d.polygon(pts, "#" + c)


def arc(box, a, b, c, w):
    d.arc(box, a, b, fill="#" + c, width=w)


def bg(a, b, c):
    ar = np.zeros((H, W, 3))
    axis = np.linspace(0, 1, H)
    for i in range(3):
        ar[:, :, i] = np.interp(axis, [0, 0.53, 1], [rgb(j)[i] for j in (a, b, c)])[
            :, None
        ]
    return Image.fromarray(np.uint8(ar)).convert("RGBA")


def clouds(y, c, shift):
    for i in range(-1, 9):
        x = shift + i * 161
        r = int(140 + 50 * sin(1.6 * i))
        circ(x, y + int(40 * sin(i)), r, c)
    d.rectangle((0, min(H, y + 60), W, H), "#" + c)


def pill(x, y, w, h, b, c, shade, bd):
    for offset, hc in [(10, shade), (0, bd), (-4, c)]:
        rr((x - w / 2, y - h / 2 + offset, x + w / 2, y + h / 2 + offset), h / 2, hc)
    rr((x - w / 2 + 6, y - h / 2 + 2, x + w / 2 - 6, y + h / 2 - 10), h / 2 - 5, b)


def paw(x, y, r, c):
    for i, (a, b) in enumerate(
        [(-0.79, -0.25), (-0.28, -0.81), (0.28, -0.81), (0.79, -0.25)]
    ):
        circ(x + a * r, y + b * r, 0.23 * r, c)
    for a, b in [(-0.28, 0.35), (0.28, 0.35), (0, 0.07)]:
        circ(x + a * r, y + b * r, 0.38 * r, c)


for n, theme in enumerate(["night", "berry"]):
    N = not n
    rand = random.Random(44)
    im = bg(*(["242254", "6d67ad", "e59998"] if N else ["ffc3b9", "fff2e6", "ffb19a"]))
    d = ImageDraw.Draw(im)
    ink = "39274c" if N else "8e374a"
    cream = "fff1cf"
    dark = "322047" if N else "ac4754"
    wood = "96566a" if N else "ef8c82"
    frame = "e1a677" if N else "ffd4a9"
    pale = "fff9d9"
    gold = "ffcc76"
    hi = "fff2cc" if N else "fff6d9"
    glow(550, 282, 310, "9673d3" if N else "fff7cf", 72)
    for j in range(100):
        x = rand.randrange(W)
        y = rand.randrange(510)
        r = rand.randrange(2, 6)
        circ(
            x,
            y,
            r,
            rand.choice(
                ["9d8ec3", "eed3b3", "fff9df"] if N else ["ffefdb", "fff9ec", "fff7c1"]
            ),
        )
    for x, y, r in [
        (90, 80, 21),
        (1000, 180, 24),
        (125, 293, 17),
        (953, 335, 13),
        (255, 69, 9),
        (803, 64, 17),
        (888, 135, 9),
    ]:
        star(x, y, r, pale)
    for x, y in [(170, 167), (930, 86)]:
        d.line((x, 0, x, y - 6), fill="#ffe4aa", width=3)
        circ(x, y - 34, 6, "ffe090")
        glow(x, y, 23, "ffbc59", 125)
        star(x, y, 30, "ffc065", True, -0.13)
        star(x - 2, y - 3, 25, "ffffbd", True, -0.13)
    # title lettering
    txt(
        540,
        84,
        "N  I  G  H  T     C  A  T  S",
        26,
        "fff0c7" if N else "a94c50",
        eng=True,
    )
    for x in (327, 753):
        paw(x, 87, 14, "ffe6a8" if N else "ce6567")
    for j, ch in enumerate("晚安猫旅馆"):
        x = 540 + (j - 2) * 129
        y = 191 + int(5 * (j - 2) ** 2)
        for off, sw, c, sc in [
            (9, 11, "9b5060", ink),
            (5, 5, "d48858", "bd6160"),
            (0, 0, "fff4c9", "fff4c9"),
        ]:
            txt(x, y + off, ch, 116, c, sw, sc)
    for x in (134, 949):
        glow(x, 371, 87, "876cc3" if N else "fff7ce", 90)
    for y, c, k in [
        (620, "9e84b2" if N else "ffedce", 15),
        (708, "846798" if N else "f7c1a5", 115),
    ]:
        clouds(y, c, k)
    # side clouds and blue haze below the building
    clouds(1500, "655883" if N else "eb978c", 80)
    clouds(1650, "493e69" if N else "e38982", 0)
    clouds(1867, "302e57" if N else "ce626c", 130)
    # arched marquee, timer strip
    soft((56, 486, 1025, 1523), 78, "261038" if N else "8c323b", 32, 145)
    rr((50, 446, 1030, 1517), 78, ink)
    rr((57, 447, 1023, 1500), 73, wood)
    rr((65, 449, 1015, 1485), 64, frame)
    rr((81, 460, 999, 1475), 56, dark)
    rr((89, 471, 991, 1467), 50, "533452" if N else "d57372")
    for x in [88, 992]:
        rr((x - 9, 398, x + 9, 509), 8, wood)
        circ(x, 395, 21, ink)
        circ(x, 391, 18, frame)
        circ(x - 4, 386, 7, pale)
    # A night-shift sign
    pill(
        540,
        363,
        668,
        111,
        "49325e" if N else "fff2d8",
        "ffd390" if N else "fffbee",
        ink,
        wood,
    )
    for x in [258, 822]:
        star(x, 361, 18, "ffd374" if N else "f07c67")

    rr((35, 440, 1045, 510), 32, ink)
    rr((38, 435, 1042, 500), 30, wood)
    rr((38, 435, 1042, 450), 7, "ffd199" if N else "fff5d3")
    for i in range(19):
        x = 73 + 52 * i
        circ(x, 474, 14, dark)
        circ(x, 471, 12, "ffbd57")
        circ(x, 468, 9, "fff7bd")
    rr((35, 1446, 1045, 1518), 32, ink)
    rr((36, 1443, 1044, 1504), 27, wood)
    rr((45, 1445, 1035, 1465), 10, frame)
    for x in [81, 999]:
        circ(x, 1479, 9, "ffcb93")
    pill(
        540,
        1627,
        885,
        138,
        "37294b" if N else "fff1db",
        "81618d" if N else "fffacf",
        ink,
        wood,
    )
    label = "ffe8bb" if N else "853549"
    d.line((402, 1596, 402, 1652), fill="#a68680", width=3)
    arc((439, 1601, 485, 1647), 0, 360, label, 5)
    d.line([(462, 1611), (462, 1626), (473, 1631)], fill="#" + label, width=5)
    pill(
        818,
        1625,
        257,
        94,
        "ffcc77" if N else "f88478",
        "fff4b9" if N else "ffb09d",
        "8f4358",
        "cb765b",
    )
    for x in [87, 985]:
        star(x, 1735, 14, cream)
    im.convert("RGB").save("art/scene/" + theme + ".png")
