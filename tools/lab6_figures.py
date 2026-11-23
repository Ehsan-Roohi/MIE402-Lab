"""Schematic figures for the Lab 6 guide (reportlab Drawings, drawn to explain what to do, not to scale)."""
import math

from reportlab.graphics.shapes import (Circle, Drawing, Ellipse, Group, Line, Polygon, PolyLine, Rect, String,
                                       Wedge)
from reportlab.lib import colors

INK = colors.HexColor("#222222")
RED = colors.HexColor("#881c1c")
BLUE = colors.HexColor("#1f5aa6")
GREEN = colors.HexColor("#2c7a3a")
GREY = colors.HexColor("#9a9a9a")
LIGHT = colors.HexColor("#efe9dc")
LAMP = colors.HexColor("#f3d23c")
GLASS = colors.HexColor("#dfeaf3")


def txt(d, x, y, s, size=7.5, color=INK, anchor="start", bold=False):
    d.add(String(x, y, s, fontSize=size, fillColor=color, textAnchor=anchor,
                 fontName="Helvetica-Bold" if bold else "Helvetica"))


def arrow(d, x0, y0, x1, y1, color=INK, w=1.0, head=5):
    d.add(Line(x0, y0, x1, y1, strokeColor=color, strokeWidth=w))
    a = math.atan2(y1 - y0, x1 - x0)
    p = [x1, y1, x1 - head * math.cos(a - 0.4), y1 - head * math.sin(a - 0.4),
         x1 - head * math.cos(a + 0.4), y1 - head * math.sin(a + 0.4)]
    d.add(Polygon(p, fillColor=color, strokeColor=color, strokeWidth=0.5))


def curved_arrow(d, cx, cy, r, a0, a1, color=INK, w=1.2, ry=None):
    ry = ry or r
    n = 24
    pts = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        pts += [cx + r * math.cos(a), cy + ry * math.sin(a)]
    d.add(PolyLine(pts, strokeColor=color, strokeWidth=w))
    a = math.radians(a1); da = math.radians(4 if a1 > a0 else -4)
    x1, y1 = cx + r * math.cos(a), cy + ry * math.sin(a)
    x0, y0 = cx + r * math.cos(a - da), cy + ry * math.sin(a - da)
    arrow(d, x0, y0, x1, y1, color, w, 5)


def rotor_top(d, cx, cy, r, ang=20, ry=None, labels=False):
    """four vanes seen from above: black face (thick) and shiny face."""
    ry = ry or r
    d.add(Circle(cx, cy, 2.2, fillColor=INK, strokeColor=INK))
    for k in range(4):
        a = math.radians(ang + 90 * k)
        x0, y0 = cx + 0.3 * r * math.cos(a), cy + 0.3 * ry * math.sin(a)
        x1, y1 = cx + r * math.cos(a), cy + ry * math.sin(a)
        d.add(Line(cx, cy, x0, y0, strokeColor=GREY, strokeWidth=0.6))
        d.add(Line(x0, y0, x1, y1, strokeColor=colors.HexColor("#c9c9c9"), strokeWidth=3.2))
        nx, ny = -math.sin(a), math.cos(a)
        d.add(Line(x0 + 1.2 * nx, y0 + 1.2 * ny * (ry / r), x1 + 1.2 * nx, y1 + 1.2 * ny * (ry / r),
                   strokeColor=INK, strokeWidth=1.6))


# ------------------------------------------------------------------------------------------------ figure 1
def bench_top(width=500, height=190):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=None, strokeColor=GREY, strokeWidth=0.4))
    txt(d, 6, height - 12, "Figure 1. Bench from above (not to scale)", 8, bold=True)
    # lamp
    d.add(Rect(40, 60, 16, 80, fillColor=LAMP, strokeColor=INK))
    txt(d, 48, 48, "LED lamp", 7.5, anchor="middle")
    for y in (75, 100, 125):
        arrow(d, 60, y, 92, y, colors.HexColor("#d4a300"), 0.8, 4)
    # bulb with rotor
    d.add(Circle(140, 100, 38, fillColor=GLASS, strokeColor=BLUE, strokeWidth=1))
    rotor_top(d, 140, 100, 28)
    curved_arrow(d, 140, 100, 46, 120, 60, RED, 1.3)
    txt(d, 140, 150, "forward under light", 7, RED, "middle")
    txt(d, 140, 52, "bulb (record its ID)", 7, anchor="middle")
    d.add(Line(56, 100, 102, 100, strokeColor=GREY, strokeWidth=0.4, strokeDashArray=[2, 2]))
    txt(d, 79, 104, "gap", 6.5, GREY, "middle")
    # lux meter position
    d.add(Rect(127, 20, 26, 12, fillColor=colors.white, strokeColor=INK))
    txt(d, 140, 23.5, "LT40", 6, anchor="middle")
    txt(d, 160, 23, "lux at rotor centre (bulb lifted)", 6.5, GREY)
    # phone on tripod, above and in front, looking down
    d.add(Rect(250, 120, 22, 38, fillColor=colors.HexColor("#444444"), strokeColor=INK))
    d.add(Circle(261, 128, 3.5, fillColor=colors.white, strokeColor=INK))
    arrow(d, 250, 128, 184, 108, BLUE, 1.0)
    txt(d, 278, 150, "Phone 1 on tripod, ABOVE the rotor,", 7, BLUE)
    txt(d, 278, 140, "looking down 30-90 deg. Lock exposure.", 7, BLUE)
    txt(d, 278, 130, "Films from before ON until the rotor stops.", 7, BLUE)
    # clock phone
    d.add(Rect(196, 150, 16, 26, fillColor=colors.white, strokeColor=INK))
    txt(d, 204, 160, "12:03", 4.5, anchor="middle")
    txt(d, 204, 180, "clock in view", 6.5, anchor="middle")
    # chronos
    d.add(Rect(250, 52, 34, 22, fillColor=colors.HexColor("#555555"), strokeColor=INK))
    d.add(Circle(250, 63, 6, fillColor=colors.HexColor("#222222"), strokeColor=INK))
    arrow(d, 244, 63, 184, 90, GREEN, 1.0)
    txt(d, 290, 66, "Chronos 1000 fps: 17 s clips", 7, GREEN)
    txt(d, 290, 56, "right after ON and right after OFF", 7, GREEN)
    # legend
    d.add(Line(400, 40, 420, 40, strokeColor=INK, strokeWidth=1.6)); txt(d, 424, 37.5, "black face", 6.5)
    d.add(Line(400, 28, 420, 28, strokeColor=colors.HexColor("#c9c9c9"), strokeWidth=3.2)); txt(d, 424, 25.5, "shiny face", 6.5)
    return d


# ------------------------------------------------------------------------------------------------ figure 2
def camera_side(width=500, height=150):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=None, strokeColor=GREY, strokeWidth=0.4))
    txt(d, 6, height - 12, "Figure 2. Camera angle (side view) and what the camera should see", 8, bold=True)
    # table and bulb
    d.add(Line(20, 20, 250, 20, strokeColor=INK, strokeWidth=1))
    d.add(Rect(78, 20, 24, 16, fillColor=colors.HexColor("#333333"), strokeColor=INK))
    d.add(Circle(90, 66, 30, fillColor=GLASS, strokeColor=BLUE))
    d.add(Line(90, 36, 90, 66, strokeColor=GREY))
    d.add(Rect(78, 60, 24, 12, fillColor=None, strokeColor=INK, strokeWidth=1.2))
    # tripod + phone
    d.add(Line(205, 20, 215, 90, strokeColor=INK)); d.add(Line(230, 20, 215, 90, strokeColor=INK))
    d.add(Polygon([208, 92, 224, 104, 216, 116, 200, 104], fillColor=colors.HexColor("#444444"), strokeColor=INK))
    arrow(d, 203, 104, 110, 70, BLUE, 1.0)
    txt(d, 165, 98, "30-90 deg", 7, BLUE, "middle")
    txt(d, 216, 124, "phone higher than the bulb top", 7, BLUE, "middle")
    txt(d, 22, 112, "a level side view cannot", 6.8, RED); txt(d, 22, 103, "show the direction", 6.8, RED)
    # what the camera sees
    cx, cy = 380, 70
    cy = 62
    d.add(Ellipse(cx, cy, 64, 38, fillColor=GLASS, strokeColor=BLUE))
    rotor_top(d, cx, cy, 52, ang=25, ry=24)
    d.add(Ellipse(cx, cy, 52, 24, fillColor=None, strokeColor=RED, strokeWidth=1, strokeDashArray=[3, 2]))
    txt(d, cx, 124, "dashed: ellipse traced by the vane tips", 6.8, RED, "middle")
    txt(d, cx, 115, "(the ring that Lab6_Rotor_Speed.py samples)", 6.8, RED, "middle")
    txt(d, cx, 12, "hub and all four vanes visible, no glare on them", 7, anchor="middle")
    return d


# ------------------------------------------------------------------------------------------------ figure 3
def timeline(width=500, height=135, heat=240):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=None, strokeColor=GREY, strokeWidth=0.4))
    txt(d, 6, height - 12, f"Figure 3. One light run (every stage): heating time {heat} s", 8, bold=True)
    x0, x1 = 40, 480
    T0, T1 = -20, heat + 200
    X = lambda t: x0 + (t - T0) / (T1 - T0) * (x1 - x0)
    # lamp row
    txt(d, 6, 92, "lamp", 7)
    d.add(Rect(X(0), 88, X(heat) - X(0), 10, fillColor=LAMP, strokeColor=INK, strokeWidth=0.5))
    txt(d, X(0), 101, "ON", 7, RED, "middle", True); txt(d, X(heat), 101, "OFF", 7, RED, "middle", True)
    # phone row
    txt(d, 6, 68, "phone", 7)
    d.add(Rect(X(-5), 64, X(heat + 190) - X(-5), 10, fillColor=colors.HexColor("#cfe0f2"), strokeColor=BLUE, strokeWidth=0.5))
    txt(d, X(heat + 192), 66, "until stop", 6.5, BLUE)
    # chronos row
    txt(d, 6, 44, "Chronos", 7)
    for k, (a, lab) in enumerate(((-1, "on_start"), (150, "on_late"), (heat - 2, "off_start"), (heat + 22, "off_event"),
                                  (heat + 63, "off_late"))):
        d.add(Rect(X(a), 40, X(a + 17) - X(a), 10, fillColor=colors.HexColor("#cde7d2"), strokeColor=GREEN, strokeWidth=0.5))
        txt(d, X(a) + 2, 31 if k % 2 == 0 else 53, lab, 6, GREEN)
    # axis
    d.add(Line(x0, 20, x1, 20, strokeColor=INK, strokeWidth=0.6))
    for t in (0, 60, 120, 180, heat, heat + 60, heat + 120, heat + 180):
        d.add(Line(X(t), 18, X(t), 22, strokeColor=INK, strokeWidth=0.6))
        txt(d, X(t), 9, f"{t}", 6.5, anchor="middle")
    txt(d, x1, 9, "s", 6.5)
    txt(d, X(heat + 100), 104, "most important: first 20 s after OFF", 6.8, RED, "middle")
    return d


# ------------------------------------------------------------------------------------------------ figure 4
def expected(width=500, height=165):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=None, strokeColor=GREY, strokeWidth=0.4))
    txt(d, 6, height - 12, "Figure 4. What the speed history looks like and what to report", 8, bold=True)
    x0, x1, yz = 50, 470, 55
    d.add(Line(x0, yz, x1, yz, strokeColor=INK, strokeWidth=0.6))
    d.add(Line(x0, 20, x0, 140, strokeColor=INK, strokeWidth=0.6))
    txt(d, 14, 130, "rpm", 7); txt(d, 28, yz - 3, "0", 7); txt(d, x1 - 10, yz - 12, "time", 7)
    ton, toff = 70, 250
    pts = []
    for k in range(0, 401):
        x = x0 + (x1 - x0) * k / 400
        if x < ton: y = 0
        elif x < toff:
            s = x - ton; y = 70 * (1 - (0.65 * math.exp(-s / 18) + 0.35 * math.exp(-s / 55)))
        else:
            s = x - toff; yoff = 70 * (1 - (0.65 * math.exp(-180 / 18) + 0.35 * math.exp(-180 / 55)))
            y = (yoff + 26) * math.exp(-s / 22) - 26 * math.exp(-s / 120)
        pts += [x, yz + y]
    d.add(PolyLine(pts, strokeColor=BLUE, strokeWidth=1.4))
    d.add(Line(ton, 20, ton, 140, strokeColor=GREEN, strokeDashArray=[2, 2], strokeWidth=0.6)); txt(d, ton, 142, "ON", 7, GREEN, "middle")
    d.add(Line(toff, 20, toff, 140, strokeColor=RED, strokeDashArray=[2, 2], strokeWidth=0.6)); txt(d, toff, 142, "OFF", 7, RED, "middle")
    txt(d, 120, 98, "1 steady rpm (last 30 s before OFF)", 6.8)
    arrow(d, 215, 103, 232, 121, INK, 0.6, 3)
    txt(d, 262, 112, "2 decay time after OFF", 6.8); arrow(d, 290, 109, 272, 92, INK, 0.6, 3)
    # reversal time
    xr = None
    for k in range(0, len(pts) - 2, 2):
        if pts[k] > toff and pts[k + 1] >= yz and pts[k + 3] < yz: xr = pts[k]; break
    if xr:
        d.add(Line(xr, yz - 6, xr, yz + 6, strokeColor=RED, strokeWidth=1.2))
        txt(d, xr + 6, yz + 8, "3 reversal time (after OFF)", 6.8, RED)
    txt(d, 370, 24, "4 fastest reverse rpm   5 reverse turns (shaded)", 6.8, RED, "middle")
    sh = [p for p in zip(pts[0::2], pts[1::2]) if p[0] > (xr or 1e9) and p[1] < yz]
    if sh:
        poly = [sh[0][0], yz] + [c for p in sh for c in p] + [sh[-1][0], yz]
        d.add(Polygon(poly, fillColor=colors.HexColor("#f2d0d0"), strokeColor=None))
    txt(d, 465, 70, "6 stop", 6.8, anchor="end")
    return d


# ------------------------------------------------------------------------------------------------ figure 5
def swap(width=500, height=120):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=None, strokeColor=GREY, strokeWidth=0.4))
    txt(d, 6, height - 12, "Figure 5. Two-bulb teams, view from above", 8, bold=True)
    for ox, title, l, r in ((30, "Stage A", "R1", "R2"), (270, "Stage B (swap)", "R2", "R1")):
        txt(d, ox + 100, 90, title, 7.5, anchor="middle", bold=True)
        d.add(Rect(ox + 60, 70, 80, 10, fillColor=LAMP, strokeColor=INK)); txt(d, ox + 100, 72, "lamp", 6.5, anchor="middle")
        for cx, lab in ((ox + 70, l), (ox + 130, r)):
            d.add(Circle(cx, 40, 18, fillColor=GLASS, strokeColor=BLUE)); rotor_top(d, cx, 40, 12)
            txt(d, cx, 14, lab, 7.5, RED, "middle", True)
    txt(d, 250, 40, "same lamp, power, heating", 6.5, anchor="middle"); txt(d, 250, 31, "time and cameras", 6.5, anchor="middle")
    return d


# ------------------------------------------------------------------------------------------------ figure 6
def spin_test(width=500, height=150):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=None, strokeColor=GREY, strokeWidth=0.4))
    txt(d, 6, height - 12, "Figure 6. Dark spin test: the platter turns, then stops; the rotor coasts, slowed by gas drag and pivot friction", 8, bold=True)
    # record player
    d.add(Rect(30, 20, 170, 30, fillColor=colors.HexColor("#8a5a3b"), strokeColor=INK))
    d.add(Ellipse(110, 50, 70, 12, fillColor=colors.HexColor("#333333"), strokeColor=INK))
    d.add(Rect(94, 50, 32, 10, fillColor=colors.HexColor("#666666"), strokeColor=INK))
    txt(d, 110, 40, "putty", 6, colors.white, "middle")
    d.add(Rect(98, 60, 24, 14, fillColor=colors.HexColor("#222222"), strokeColor=INK))
    d.add(Circle(110, 100, 26, fillColor=GLASS, strokeColor=BLUE))
    d.add(Line(110, 74, 110, 100, strokeColor=GREY)); d.add(Rect(100, 94, 20, 10, fillColor=None, strokeColor=INK))
    curved_arrow(d, 110, 50, 80, 200, 330, RED, 1.2, ry=16)
    txt(d, 30, 8, "turntable at 45 or 33 1/3 rpm, lamp OFF, tone arm locked", 6.8)
    d.add(Line(175, 50, 190, 64, strokeColor=INK, strokeWidth=1.5))
    # tripod
    d.add(Line(240, 20, 250, 95, strokeColor=INK)); d.add(Line(262, 20, 250, 95, strokeColor=INK))
    d.add(Polygon([243, 97, 259, 109, 251, 121, 235, 109], fillColor=colors.HexColor("#444444"), strokeColor=INK))
    arrow(d, 238, 110, 138, 102, BLUE, 1.0)
    txt(d, 268, 112, "phone on its own tripod (not on the platter)", 6.8, BLUE)
    # sequence boxes
    steps = ["10 s at rest", "platter ON 60-90 s", "stop platter, hold", "film until rotor stops"]
    for k, s in enumerate(steps):
        x = 285 + k * 52
        d.add(Rect(x, 48, 48, 30, fillColor=LIGHT, strokeColor=INK, strokeWidth=0.5))
        words = s.split(" ")
        txt(d, x + 24, 66, " ".join(words[:2]), 6.3, anchor="middle"); txt(d, x + 24, 56, " ".join(words[2:]), 6.3, anchor="middle")
        if k: arrow(d, x - 4, 63, x, 63, INK, 0.6, 3)
    txt(d, 285, 34, "S0 (all groups): 45 rpm, then 33 1/3 rpm.  Spin groups: S1-S5 (page 6).", 6.8)
    return d


# ------------------------------------------------------------------------------------------------ figure 7
def pulse(width=500, height=95):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=None, strokeColor=GREY, strokeWidth=0.4))
    txt(d, 6, height - 12, "Figure 7. Light-pulse test: from rest, lamp ON for 5 s (then, after cooling, 20 s)", 8, bold=True)
    x0 = 40
    d.add(Line(x0, 25, 470, 25, strokeColor=INK, strokeWidth=0.6))
    d.add(Rect(x0 + 40, 25, 10, 18, fillColor=LAMP, strokeColor=INK)); txt(d, x0 + 45, 46, "5 s", 6.8, anchor="middle")
    d.add(Rect(x0 + 250, 25, 40, 18, fillColor=LAMP, strokeColor=INK)); txt(d, x0 + 270, 46, "20 s", 6.8, anchor="middle")
    txt(d, x0 + 150, 32, "cool 10 min", 6.8, GREY, "middle")
    d.add(Rect(x0 + 30, 52, 200, 8, fillColor=colors.HexColor("#cfe0f2"), strokeColor=BLUE, strokeWidth=0.5))
    d.add(Rect(x0 + 240, 52, 190, 8, fillColor=colors.HexColor("#cfe0f2"), strokeColor=BLUE, strokeWidth=0.5))
    txt(d, x0 + 30, 63, "phone: 5 s before ON until the rotor stops (each pulse)", 6.5, BLUE)
    txt(d, 6, 12, "lamp", 6.5)
    return d


# ------------------------------------------------------------------------------------------------ figure 8
def thermal_setup(width=500, height=200):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=None, strokeColor=GREY, strokeWidth=0.4))
    txt(d, 6, height - 12, "Figure 8. Tall-bulb bench from above, with the witness vane and the thermal-camera position", 8,
        bold=True)
    # lamp
    d.add(Rect(30, 30, 16, 135, fillColor=LAMP, strokeColor=INK)); txt(d, 38, 19, "lamp", 7.5, anchor="middle")
    for y in (50, 85, 120, 152):
        arrow(d, 50, y, 78, y, colors.HexColor("#d4a300"), 0.8, 4)
    # R1 and R2
    for cy, lab in ((115, "R1"), (55, "R2")):
        d.add(Circle(120, cy, 26, fillColor=GLASS, strokeColor=BLUE)); rotor_top(d, 120, cy, 18)
        txt(d, 150, cy - 26, lab, 8, RED, bold=True)
    # witness vane (hung on a thread) beside R1, same distance from the lamp, not shadowed
    d.add(Line(120, 149, 120, 157, strokeColor=colors.HexColor("#c9c9c9"), strokeWidth=3.2))
    d.add(Line(118, 149, 118, 157, strokeColor=INK, strokeWidth=1.4))
    txt(d, 140, 176, "W: witness vane, black face to the lamp,", 6.8)
    txt(d, 140, 167, "same lamp distance as the rotor centre", 6.8)
    # reference tape
    d.add(Rect(176, 22, 14, 8, fillColor=INK, strokeColor=INK)); txt(d, 194, 23, "Ref: black tape at room temperature,", 6.8)
    txt(d, 194, 14, "out of the lamp light", 6.8)
    # points
    for (x, y, n) in ((95, 115, "1"), (146, 107, "2"), (108, 153, "3"), (183, 34, "4")):
        d.add(Circle(x, y, 5.5, fillColor=colors.white, strokeColor=RED, strokeWidth=1)); txt(d, x, y - 2.5, n, 6.5, RED, "middle", True)
    # camera
    d.add(Polygon([312, 150, 342, 164, 334, 180, 304, 166], fillColor=colors.HexColor("#444444"), strokeColor=INK))
    arrow(d, 304, 160, 150, 128, BLUE, 1.0)
    txt(d, 225, 132, "about 50 cm", 6.8, BLUE, "middle")
    txt(d, 350, 178, "Fluke Ti401 PRO by hand, beside R1", 6.8, BLUE)
    txt(d, 350, 169, "(away from R2), about at right angles", 6.8, BLUE)
    txt(d, 350, 160, "to the lamp axis, a little above the vanes:", 6.8, BLUE)
    txt(d, 350, 151, "glass edges 1 and 2 both visible", 6.8, BLUE)
    txt(d, 330, 70, "Points read later on every image:", 6.8, bold=True)
    txt(d, 330, 60, "1 glass of R1, lamp side, vane height", 6.8)
    txt(d, 330, 50, "2 glass of R1, far side, vane height", 6.8)
    txt(d, 330, 40, "3 witness vane, black face", 6.8)
    txt(d, 330, 30, "4 reference tape", 6.8)
    return d
