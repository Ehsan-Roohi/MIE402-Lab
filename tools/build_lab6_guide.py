"""Build the Lab 6 group assignments (CSV), laboratory guide (PDF) and bench checklist (PDF).

    python tools/build_lab6_guide.py

Writes site/docs/Lab6_Group_Assignments.csv, site/docs/MIE402_Lab6_Radiometer_Instructions_Fall2026.pdf and
site/docs/MIE402_Lab6_Bench_Checklist.pdf.  Requires reportlab.  Figures: tools/lab6_figures.py.

Design (Fall 2026, revised Nov 22): the goal of the lab is the REVERSE ROTATION after lamp-off. Every group records the
full speed history of one bulb from before lamp ON until the rotor stops after OFF (fixed camera above the rotor,
fixed 240 s heating) and analyses it in the lab with Lab6_Rotor_Speed.py (signed speed, reversal time, reverse
speed and turns). Stage B tasks change one thing that may control the reversal: lamp power, lamp distance, pulse
length, bulb position (swap), or measure the gas-drag time alone (dark spin test).
Revised Nov 23: every group starts with a short dark spin test S0 (two runs, lamp OFF, cool bulb) analysed with
Lab6_Rotor_Speed.py --spin, which fits gas drag alone and gas drag + pivot (Coulomb) friction. With labels
(--session --group --bulb --run) every analysis appends to Lab6_class_results.csv; groups submit it with the movies.
"""
import csv
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab6_figures as FIG  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "site", "docs")
HEADER = "MIE 402 | Lab 6 | Fall 2026 | Prof. Ehsan Roohi"
HEAT_S = 240
COOL_MIN = 10
COLAB = ("https://colab.research.google.com/github/Ehsan-Roohi/MIE402-Lab/blob/main/site/docs/"
         "Lab6_Rotor_Speed_Colab.ipynb")

# ----------------------------------------------------------------------------------------------- assignments
S0_TXT = ("First, before any lamp: dark spin test S0 on your bulb (page 6, two runs, about 6 min). ")
COMMON_A = (S0_TXT + "Then complete the common Stage A (pages 1-3): one lamp-off reversal run on your bulb, analysed "
            "in the lab. Measure lamp-off and lamp-on lux at each bulb position in both stages.")
PAIR_A = (S0_TXT.replace("on your bulb (page 6, two runs", "on R1 and on R2 (page 6, one run each") +
          "Use the other assigned pair, R1 left and R2 right (page 5). Complete the common Stage A run (pages 1-3) "
          "with both rotors in view. Measure lux at each bulb position in both stages.")
TALL_A = (S0_TXT.replace("on your bulb (page 6, two runs", "on R1 and on R2 (page 6, one run each") +
          "Use the two tall bulbs, R1 left and R2 right, at equal lamp distance (page 5). Complete the common Stage A "
          "run (pages 1-3) with both rotors in view. Measure lux at each bulb position in both stages.")
TALL_B = ("Reverse-rotation team - two tall bulbs, with the witness vane and the instructor's thermal images (pages 5 "
          "and 7). B: exchange positions after cooling and repeat. Then test the same tall R1 with the hair dryer (COOL, "
          "then LOW WARM), test lamp off. Fill the four-row table below.")
SWAP_B = ("Two bulbs - swap: after cooling, exchange the two bulbs and repeat with the same lamp, power, heating time "
          "and cameras (page 5). Does the reversal follow the bulb or its side?")
SPIN_B = ("Full dark spin test (page 6): after cooling, lamp away and OFF, bulb on the turntable. Runs S1-S4: 33 1/3 "
          "rpm twice and 45 rpm twice, 90 s each; then S5: 45 rpm for only 20 s. After each run stop the platter and "
          "film until the rotor stops. Analyse every run with --spin: gas-drag time, pivot friction, preferred model.")
PULSE_B = ("Light-pulse test (page 6): same bulb, Stage A position, full power. From rest and cool, lamp ON for 5 s, "
           "then OFF; film until the rotor stops. Cool at least 10 min, then repeat with a 20 s pulse. Does a short "
           "pulse also give a reversal?")


def power_b(level):
    extra = " If the lamp has only two power levels, use the lower one." if level == "middle" else ""
    return (f"Lamp power: repeat the Stage A run on the same bulb at the {level} available power setting, same "
            f"positions and the same {HEAT_S} s heating.{extra} Record the setting and the measured lux. How do "
            "the steady speed and the reversal change?")


def dist_b(cm):
    return (f"Lamp distance: move the lamp back until the emitting-face-to-glass gap is {cm} cm and repeat the Stage A "
            f"run on the same bulb at full power, same {HEAT_S} s heating. How do the steady speed and the reversal "
            "change?")


PLAN = {
    "Tuesday PM":   {1: ("D", 1), 2: ("P", "lowest"), 3: ("S",), 4: ("U",), 5: ("T",), 6: ("W",)},
    "Wednesday AM": {1: ("P", "middle"), 2: ("S",), 3: ("U",), 4: ("T",), 5: ("W",), 6: ("D", 2)},
    "Wednesday PM": {1: ("S",), 2: ("U",), 3: ("T",), 4: ("W",), 5: ("D", 3), 6: ("P", "lowest")},
    "Thursday PM":  {1: ("U",), 2: ("T",), 3: ("W",), 4: ("D", 1), 5: ("P", "middle"), 6: ("S",)},
    "Friday AM":    {1: ("T",), 2: ("W",), 3: ("D", 2), 4: ("P", "lowest"), 5: ("S",), 6: ("U",)},
    "Friday PM":    {1: ("W",), 2: ("D", 3), 3: ("P", "middle"), 4: ("S",), 5: ("U",), 6: ("T",)},
}
NAMES = {"T": "tall-bulb reversal", "W": "two-bulb swap", "P": "lamp power", "D": "lamp distance",
         "S": "dark spin test", "U": "light-pulse test"}


def task_text(t):
    k = t[0]
    if k == "T": return TALL_A, TALL_B
    if k == "W": return PAIR_A, SWAP_B
    if k == "P": return COMMON_A, power_b(t[1])
    if k == "D": return COMMON_A, dist_b(t[1])
    if k == "S": return COMMON_A, SPIN_B
    if k == "U": return COMMON_A, PULSE_B
    raise ValueError(t)


def write_csv():
    path = os.path.join(DOCS, "Lab6_Group_Assignments.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["session", "group", "task", "stage_A", "stage_B"])
        for s, groups in PLAN.items():
            for g in range(1, 7):
                a, b = task_text(groups[g])
                w.writerow([s, g, NAMES[groups[g][0]], a, b])
    return path


# ----------------------------------------------------------------------------------------------- styles
ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=15, leading=18, spaceAfter=4,
                    textColor=colors.HexColor("#881c1c"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=14, spaceBefore=5,
                    spaceAfter=3, textColor=colors.HexColor("#333333"))
B = ParagraphStyle("B", parent=ss["BodyText"], fontName="Helvetica", fontSize=9, leading=11.4, spaceAfter=3,
                   alignment=TA_LEFT)
BS = ParagraphStyle("BS", parent=B, fontSize=8.4, leading=10.4, spaceAfter=2.5)
NOTE = ParagraphStyle("NOTE", parent=B, backColor=colors.HexColor("#f3f0e8"), borderPadding=4, spaceBefore=3,
                      spaceAfter=6)
CODE = ParagraphStyle("CODE", parent=BS, fontName="Courier", fontSize=7.8, leading=9.6, leftIndent=10,
                      backColor=colors.HexColor("#f4f4f4"), borderPadding=3, spaceBefore=2, spaceAfter=4)
CELL = ParagraphStyle("CELL", parent=B, fontSize=8.2, leading=10, spaceAfter=0)
W = letter[0] - 1.2 * inch


def P(t, st=B): return Paragraph(t, st)


def steps(items, st=BS, start=1):
    return [P(f"{i}. {t}", st) for i, t in enumerate(items, start)]


def table(rows, widths, header=True, rowh=None):
    data = [[P(c, CELL) if isinstance(c, str) else c for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, rowHeights=rowh)
    sty = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
           ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if header: sty.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e0d0")))
    t.setStyle(TableStyle(sty))
    return t


def on_page(c, doc):
    c.saveState()
    c.setFont("Helvetica", 8.5); c.setFillColor(colors.HexColor("#555555"))
    c.drawString(0.6 * inch, letter[1] - 0.45 * inch, HEADER)
    c.drawRightString(letter[0] - 0.6 * inch, letter[1] - 0.45 * inch, str(doc.page))
    c.restoreState()


# ----------------------------------------------------------------------------------------------- page 1: goal + setup
def page_setup(story, checklist=False):
    story.append(P("Lab 6 | Bench checklist" if checklist else "Lab 6: why does the rotor turn backward?", H1))
    story.append(P("<b>Goal.</b> Under the lamp the rotor turns forward. After the lamp goes OFF it slows down, and many "
                   "rotors then turn <b>backward</b> for a while. Your job: record one clean lamp-off run on your bulb, "
                   "measure the reversal in the lab with <i>Lab6_Rotor_Speed.py</i>, then change one thing (Stage B) "
                   "and see how the reversal changes. Before any lamp, every group also measures how the rotor coasts in the "
                   "dark (spin test S0, page 6): this separates gas drag from pivot friction for your bulb. All groups use "
                   "the same recording sequence so that every run in the class can be compared.", NOTE))
    story.append(FIG.bench_top())
    story.append(Spacer(1, 4))
    story.append(P("Set up", H2))
    story += steps([
        "Record the bulb ID (label on the base). Start upright, at rest and near room temperature (at least "
        f"{COOL_MIN} min since any lamp exposure). Keep the room lights fixed for the whole session: they are the only "
        "light after OFF.",
        "Centre the lamp panel at rotor height, facing the rotor, full power. Leave a small gap without touching the "
        "glass. Mark the lamp and bulb positions with tape and measure the panel-to-glass gap.",
        "Lux: lift only the measured bulb by its base. Extech LT40: hold the power button, remove the sensor cap, "
        "select Lux, release HOLD. Sensor at the marked rotor centre facing the panel. Read lamp OFF (ambient) and "
        "lamp ON (total); apply ×10 or ×100 only if displayed. Lamp OFF, bulb back on its mark.",
        "Phone 1 on a tripod <b>above the rotor, looking down 30-90 degrees</b> (Figure 2; put the tripod on a box if "
        "needed), 60 fps, flash off. The hub and all four vanes must be visible. Lock exposure and focus (AE/AF lock) "
        "in room light; check with the lamp ON that the vanes are still visible. Nothing may touch the tripod during "
        "a run.",
        "Phone 2 shows a stopwatch or clock with seconds inside Phone 1's view. Log the wall-clock time of every "
        "lamp ON and OFF.",
        "Chronos: 1280 × 1024 at 1000 frames/s, framed on the rotor. Record the actual frame rate and room "
        "temperature. Photograph the whole setup.",
    ])
    story.append(FIG.camera_side())


# ----------------------------------------------------------------------------------------------- page 2: sequence
SEQ = [["", "Clip / action", "What to do"],
       ["0", "phone_start", "Start Phone 1 at least 5 s before lamp ON. It runs without a break until every rotor has "
                            "stopped after OFF."],
       ["1", "on_start", "Start Chronos, then switch the lamp ON. Start the stopwatch at ON."],
       ["2", "on_late", "About 150 s after ON take a second Chronos clip. Log its start time since ON."],
       ["3", "off_start", f"At {HEAT_S} s after ON start Chronos, then switch the lamp OFF about 2 s into the clip."],
       ["4", "off_event", "Save, re-arm and record the next 17 s clip as soon as Chronos is ready. Log its start "
                          "since OFF. Do not touch the bench."],
       ["5", "off_late", "About 60 s after OFF take another clip if any rotor still moves (spherical bulbs: always "
                         "one clip starting about 65 s after OFF)."],
       ["6", "end", "Keep Phone 1 running at least 150 s after OFF and until every rotor stops. Note the stop time."]]


def page_sequence(story, checklist=False):
    story.append(P("Recording sequence (every light run)", H1))
    story.append(FIG.timeline(heat=HEAT_S))
    story.append(Spacer(1, 4))
    story.append(table(SEQ, [0.25 * inch, 0.85 * inch, W - 1.1 * inch]))
    story.append(P("<b>Start of the session (before any lamp): dark spin test S0 on page 6.</b> The bulb must be at "
                   "room temperature, so S0 comes first. If groups share a turntable, take turns in the order the TA "
                   "posts; the others set up Stage A meanwhile.", BS))
    story.append(P("Before Stage B", H2))
    story.append(P(f"Let the rotor stop and cool at least {COOL_MIN} min (log the wait). Set up your Stage B change, "
                   "repeat the lux readings and repeat the same sequence with the same heating time. Spin and pulse "
                   "groups follow page 6 for Stage B.", BS))
    story.append(P("<b>Thermal images:</b> the instructor takes the Fluke images during the session. Keep the clock in "
                   "view and log wall-clock ON/OFF times. Do not touch the bulb while an image is taken.", BS))
    story.append(P("<b>Once per group:</b> photograph a vane face-on beside a millimetre ruler at vane depth.", BS))
    story.append(P("<b>Files:</b> one folder per group: S0a_phone, S0b_phone, A_phone, A_on_start, A_off_start, A_off_event01, ... (B_ for "
                   "Stage B). Chronos: H.264 MP4, overlay off. <b>Before leaving:</b> play every file; check that the "
                   "vanes, the ON and OFF moments and the clock are visible for the whole run. Repeat any unusable run "
                   "while the setup is available.", BS))
    if not checklist:
        story.append(P("Run log (one row per run)", H2))
        story.append(table([["run", "bulb ID", "lux OFF / ON", "gap or setting", "wall clock ON", "wall clock OFF",
                             "cool wait", "files"], ["A", "", "", "", "", "", "", ""], ["B", "", "", "", "", "", "", ""]],
                           [0.4 * inch, 0.6 * inch, 0.85 * inch, 0.95 * inch, 0.85 * inch, 0.85 * inch, 0.65 * inch,
                            W - 5.15 * inch], rowh=[None, 18, 18]))


# ----------------------------------------------------------------------------------------------- page 3: in-lab analysis
def page_analysis(story):
    story.append(P("In the lab: measure the reversal with Lab6_Rotor_Speed.py", H1))
    story.append(P("The program follows the vanes along the dashed ring of Figure 2 in every frame of the Phone 1 movie "
                   "and gives the rotor speed <b>with its sign</b>: forward is positive, backward negative. It finds "
                   "the reversal automatically and plots a ring kymograph so you can see it.", B))
    story.append(P("Run it", H2))
    story += steps([
        f"Open the Colab notebook ({COLAB.split('/')[-1]}, link on the Lab 6 page) or use Python on a laptop "
        "(python -m pip install numpy scipy matplotlib opencv-python). Copy the Phone 1 movie of the run.",
        "Make a frame with a pixel grid and read the hub centre, the half-width and half-height of the ellipse "
        "traced by the vane tips (Figure 2) and its tilt (usually 0):",
    ])
    story.append(P("python Lab6_Rotor_Speed.py A_phone.mov --show-frame 10", CODE))
    story += steps([
        "Read the file times of lamp ON and OFF in the movie player. Run (example values):",
    ], start=3)
    story.append(P("python Lab6_Rotor_Speed.py A_phone.mov --ellipse 812 1305 140 60 0 --on 5.2 --off 245.3 "
                   "--session \"Tue PM\" --group 3 --bulb 7 --run A", CODE))
    story.append(P("Spin runs: --off is the file time when the platter stops, plus --spin and the platter speed:", BS))
    story.append(P("python Lab6_Rotor_Speed.py S0a_phone.mov --ellipse 812 1305 140 60 0 --off 71.4 --spin "
                   "--platter-rpm 45 --session \"Tue PM\" --group 3 --bulb 7 --run S0a", CODE))
    story.append(P("Always give --session, --group, --bulb and --run: every analysis then adds one row to "
                   "<b>Lab6_class_results.csv</b>, the file the class data are pooled from.", BS))
    story += steps([
        "If the camera moved slightly, add --anchor X Y W H: a fixed, textured patch such as the bulb base, read "
        "from the same grid frame. For a slow-motion file add --capture-fps with the real capture rate.",
        "Open A_phone_speed.png. The stripes in the kymograph slope one way while the rotor turns forward and the "
        "other way when it turns backward. <b>Confirm every reported reversal in the original frames</b> (Chronos "
        "clip if available) and note the frame numbers.",
    ], start=4)
    story.append(FIG.expected())
    story.append(P("Spin results (S0 runs; numbers from S0a_phone_summary.txt)", H2))
    story.append(table([["run / bulb", "platter rpm", "start rpm", "gas-drag time (s)", "pivot friction wc (rpm)",
                         "drag-only decay time (s)", "preferred model", "stop (s)"],
                        ["S0a /", "45", "", "", "", "", "", ""], ["S0b /", "33", "", "", "", "", "", ""]],
                       [0.75 * inch, 0.6 * inch, 0.6 * inch, 0.8 * inch, 0.95 * inch, 0.95 * inch, 1.05 * inch,
                        W - 5.7 * inch], rowh=[None, 17, 17]))
    story.append(P("Results table (fill in the lab, one row per run and bulb; numbers from A_phone_summary.txt)", H2))
    story.append(table([["run / bulb", "1 steady rpm", "2 decay time (s)", "3 reversal time after OFF (s)",
                         "4 fastest reverse rpm", "5 reverse turns", "6 stop (s after OFF)", "confirmed in frames?"],
                        ["A /", "", "", "", "", "", "", ""], ["B /", "", "", "", "", "", "", ""],
                        ["", "", "", "", "", "", "", ""]],
                       [0.75 * inch, 0.7 * inch, 0.75 * inch, 0.95 * inch, 0.8 * inch, 0.65 * inch, 0.75 * inch,
                        W - 5.35 * inch], rowh=[None, 17, 17, 17]))
    story.append(P("If the program reports \"none detected\", watch the movie: write <i>brief recoil</i>, <i>no reversal "
                   "until t = ...</i> or <i>unclear</i>. Speeds below about 2 rpm are not resolved. The MATLAB passage "
                   "tools in the Lab 6 bundle remain available as an independent check of the speed.", BS))


# ----------------------------------------------------------------------------------------------- page 4: report
def page_report(story):
    story.append(P("Report (due Thursday, December 10, 2026, 11:59 PM)", H1))
    story += steps([
        "Setup photos (with the camera angle visible), the vane-ruler photo and the run log (bulb IDs, lux, gap or "
        "setting, heating time, wall-clock ON/OFF, cooling waits).",
        "For each run: the speed plot from Lab6_Rotor_Speed.py (A and B on one figure if you can) and the results "
        "table. State clearly whether the reversal was confirmed in the original frames.",
        "Compare A and B: steady speed, decay time, reversal time, fastest reverse speed and reverse turns. Say which "
        "of them your Stage B change affected and by how much (B/A ratio only when A is nonzero).",
        "Explain the forward rotation and the reversal with gas-surface momentum transfer and the heating and "
        "cooling of the vanes (Pre-Lab 6 model, Lecture 07). Lux is not absorbed heating power; one A/B pair is not a "
        "full response curve.",
        "Dark spin test (all groups): the speed plot of each S0 run with both fitted curves. Which model describes the "
        "coast-down: gas drag alone (exponential) or gas drag + pivot friction (curve that reaches zero in a finite "
        "time)? Give the gas-drag time and wc, and compare the gas-drag time with the decay time after lamp OFF.",
        "Spin groups: the same for S1-S5, the mean and spread of the gas-drag time and wc, and whether they depend "
        "on the start speed. Pulse groups: peak speed, time of the peak, and reversal (or not) for both pulses.",
        "Upload the group folder (all Phone 1 movies, every _speed.csv and _summary.txt, Lab6_class_results.csv and "
        "the run log) to the Lab 6 data folder announced on Canvas.",
    ], B)
    story.append(P("What the class data will be used for", H2))
    story.append(P("The instructor pools all runs by bulb ID. The dark spin tests give each bulb's gas-drag time and "
                   "pivot friction; with the vane mass, the gas-drag time gives the gas pressure inside the bulb and so "
                   "its Knudsen number. The steady speed against lux, the decay after OFF and the reversal times are "
                   "then compared with molecular (DSMC) simulations of the same rotor at that Knudsen number. Careful, complete runs on identified bulbs are worth more "
                   "than many partial ones.", NOTE))


# ----------------------------------------------------------------------------------------------- page 5: two-bulb teams
def page_pairs(story):
    story.append(P("Two-bulb teams, the witness vane and the hair-dryer test", H1))
    story.append(FIG.swap())
    story.append(Spacer(1, 3))
    story += steps([
        "Record the ID of each bulb as R1 or R2 and keep the labels. The tall pair uses the same R1/R2 mapping in "
        "every section. From the lamp, R1 is left and R2 right, equal distance and rotor height, space between them.",
        "Centre the lamp on the pair. Measure lux at each rotor centre. Phone 1 above the pair sees both hubs and all "
        "vanes; run Lab6_Rotor_Speed.py once per bulb with its own ellipse.",
        f"Stage B: let both rotors stop and cool at least {COOL_MIN} min, exchange the bulbs (Figure 5) and repeat "
        "with the same power, heating time and cameras.",
    ])
    story.append(P("Reverse-rotation (tall-bulb) team only", H2))
    story += steps([
        "<b>Witness vane.</b> Hang the aluminium witness vane (16 × 16 mm, one face painted black) by a thin thread from "
        "a lab stand next to R1: black face toward the lamp, at rotor height and at the same distance from the lamp as "
        "R1's rotor centre, about 3-4 cm to the side so that neither shadows the other (Figure 8, page 7). It stays "
        "for both light stages. Put a piece of black tape on the bench out of the lamp light as a room-temperature "
        "reference.",
        "<b>Thermal images.</b> The instructor photographs R1, the witness vane and the reference tape with the Fluke "
        "camera during your light runs and the dryer runs (page 7). One student calls the stopwatch time aloud at "
        "ON, OFF and every 30 s; another logs the wall-clock time of every ON and OFF to the second.",
        "After off_start take three more 17 s Chronos clips as soon as Chronos is ready. Keep Phone 1 running until "
        "both rotors stop.",
    ], start=4)
    story.append(P("Hair-dryer test after Stage B (reverse-rotation team only)", H2))
    story += steps([
        "Same tall R1, stopped and cool. Test lamp and phone flash off. Move the witness vane out of the air stream. "
        "Phone 1 above the hub, clock in view. Nozzle aimed at the glass from 30 cm, at vane height.",
        "Film 10 s at rest. COOL on low fan for 150 s. Show dryer ON and OFF on camera and log their wall-clock times. "
        "Film at least 150 s after dryer OFF and until R1 stops. Cool, then repeat on LOW WARM at the same fan speed "
        "and distance. Stop if the base moves. Tell the instructor before you switch the dryer.",
        "Analyse each dryer film with Lab6_Rotor_Speed.py (use --on and --off for dryer ON and OFF; --forward cw or "
        "ccw as for the lamp runs). Report the direction during and after the air flow and any reversal time.",
    ])
    story.append(P("Fill the four-row table on your session page (A/R1, A/R2, B/R1, B/R2). Did the reversal follow "
                   "the bulb or its side? The instructor adds the glass and witness-vane temperatures.", NOTE))


# ----------------------------------------------------------------------------------------------- page 7: thermal
THERM = [["Run", "Take an image at (stopwatch time)"],
         ["Lamp run A and B", "before ON; 30, 60, 120, 180 s after ON; at OFF (240 s); 10, 20, 30, 45, 60, 90, 120, 180 s "
                              "after OFF; at the first sustained reversal if it is seen"],
         ["Dryer COOL and LOW WARM", "before dryer ON; 30, 60, 120 s after ON; at dryer OFF (150 s); 10, 20, 30, 60, 90, "
                                     "120, 180 s after dryer OFF; at a reversal"]]


def page_thermal(story):
    story.append(P("Thermal images (instructor, with the tall-bulb team)", H1))
    story.append(P("One Fluke Ti401 PRO is used per session, with the tall-bulb team only. The camera cannot record video "
                   "or capture at intervals, so take single radiometric images (.is2) at fixed times, holding the camera "
                   "by hand. Each .is2 file stores the temperature of every pixel, so the measurement points are placed "
                   "afterwards; the camera does not have to be aimed exactly.", NOTE))
    story.append(FIG.thermal_setup())
    story.append(P("Before the session", H2))
    story += steps([
        "Set the camera date and time to the phone clock, to the second (the image time stamp is the time base).",
        "Image format: <b>IS2</b> (radiometric), not JPEG only. Emissivity <b>0.93</b> (glass about 0.92, black paint "
        "about 0.95), reflected background temperature = room temperature, transmission 100 %. Palette and span do "
        "not matter for the stored data.",
        "Mark the camera position with tape: about 50 cm from R1, beside it on the side away from R2, roughly at right "
        "angles to the lamp axis and a little above vane height. From there the lamp-side and far-side edges of the "
        "glass (points 1 and 2) are both visible and the lamp is not reflected toward the camera. Use the laser "
        "distance on the screen to keep the same distance every time.",
    ])
    story.append(P("During each run", H2))
    story += steps([
        "Every image must contain points 1-4 of Figure 8: R1 glass on the lamp side and on the far side at vane height, "
        "the black face of the witness vane, and the reference tape. Include R2 if it fits.",
        "Brace the camera: elbows on the bench or the camera resting on a box at the marked spot. Let the autofocus "
        "settle, then capture.",
    ], start=4)
    story.append(table(THERM, [1.5 * inch, W - 1.5 * inch]))
    story.append(Spacer(1, 3))
    story += steps([
        "Log for every image: image number, stopwatch time and event (e.g. A, OFF+30). The team's wall-clock log of ON "
        "and OFF connects the images to the movies.",
        "After the session: import the .is2 files with Fluke Connect desktop, place spot or box markers on points 1-4 "
        "and export the temperatures with the image times to a CSV, one file per run.",
    ], start=6)
    story.append(P("What these data are for: the glass warming and cooling and the lamp-side/far-side difference, and the "
                   "witness-vane temperature rise and decay, are the inputs of the thermal model that predicts when the "
                   "rotor reverses. The witness vane is in room air, so its cooling is faster than inside the bulb; its "
                   "initial heating rate gives the absorbed light power.", BS))


# ----------------------------------------------------------------------------------------------- page 6: spin + pulse
def page_spin_pulse(story):
    story.append(P("Dark spin test (S0: every group) and light-pulse test", H1))
    story.append(P("<b>Why.</b> After lamp OFF the rotor slows for two reasons at once: gas drag, and the vanes cooling. "
                   "In the dark spin test the vanes stay at room temperature, so only the gas drag and the friction of "
                   "the pivot slow it. They leave different marks: gas drag alone gives an exponential decay that never "
                   "quite reaches zero; pivot friction makes the speed fall to zero in a finite time. The program fits "
                   "both and tells which one your data prefer. Pooled over all groups, these runs give each bulb's "
                   "drag time, its friction and its internal pressure.", NOTE))
    story.append(FIG.spin_test())
    story.append(P("S0 - every group, first thing, lamp OFF, bulb at room temperature", H2))
    story += steps([
        "Lamp away and OFF. Fix the bulb base at the centre of the turntable (record player or bearing turntable) with "
        "putty or double-sided tape; lock the tone arm in its rest. The glass must not touch anything.",
        "Phone 1 on its own tripod, above the rotor, hub and vanes in view, clock in view, exposure locked. Start "
        "filming; 10 s at rest; platter ON at 45 rpm for 60 s; switch it off and hold the platter rim still. Log the "
        "wall-clock time of the stop. Film until the rotor has stopped relative to the glass (at most 120 s).",
        "S0b: the same at 33 1/3 rpm. Two-bulb teams: one 45 rpm run on R1 and one on R2 instead.",
        "Analyse each run with --spin (page 3): --off = file time when the platter stops, --platter-rpm, and the "
        "labels. Fill the spin results table. Then put the bulb on its Stage A mark.",
    ])
    story.append(P("Spin groups (Stage B): runs S1-S5", H2))
    story += steps([
        f"After Stage A let the bulb cool at least {COOL_MIN} min, lamp away and OFF, bulb on the turntable as for S0.",
        "S1, S2 at 33 1/3 rpm and S3, S4 at 45 rpm, platter ON for 90 s each, 2 min apart; S5 at 45 rpm for only "
        "20 s (the rotor has not caught up with the platter). Film each until the rotor stops; log the stop times.",
        "Analyse every run with --spin. Report the gas-drag time and wc of each run, their mean and spread, and "
        "whether they change with the start speed.",
    ], start=5)
    story.append(Spacer(1, 4))
    story.append(FIG.pulse())
    story += steps([
        f"Same bulb and Stage A position, full power, rotor at rest and cool (at least {COOL_MIN} min).",
        "Phone 1 running from 5 s before ON. Chronos on_start, lamp ON for 5 s by the stopwatch, then OFF. Keep "
        "filming until the rotor stops. Cool, then repeat with a 20 s pulse.",
        "Analyse each pulse with Lab6_Rotor_Speed.py (--on, --off). Report peak rpm, time of the peak, reversal time "
        "and reverse turns.",
    ])


# ----------------------------------------------------------------------------------------------- session pages
def session_page(story, session, groups):
    story.append(P(f"{session} — your group's task", H1))
    story.append(P("Find your group. Everyone starts with the dark spin test S0 (page 6), then does the common Stage A "
                   "run (pages 1-3) and analyses both in the lab; then do the single Stage B task in your row.", B))
    rows = [["Group", "Task", "Stage B — after Stage A and at least 10 min of cooling"]]
    tall = None
    for g in range(1, 7):
        t = groups[g]
        rows.append([f"Group {g}", NAMES[t[0]], task_text(t)[1]])
        if t[0] == "T": tall = g
    story.append(table(rows, [0.6 * inch, 1.0 * inch, W - 1.6 * inch]))
    story.append(Spacer(1, 6))
    story.append(KeepTogether([
        P(f"Group {tall} only | tall-bulb reversal results", H2),
        P("Sustained reversal, brief recoil, no reversal until a stated time, or unclear. N/A when a value cannot be "
          "measured.", BS),
        table([["Stage / bulb", "Side", "Outcome", "Reversal time (s after OFF)", "Fastest reverse rpm",
                "Reverse turns"],
               ["A / R1", "Left", "", "", "", ""], ["A / R2", "Right", "", "", "", ""],
               ["B / R1", "Right", "", "", "", ""], ["B / R2", "Left", "", "", "", ""]],
              [0.85 * inch, 0.5 * inch, 1.7 * inch, 1.4 * inch, 1.15 * inch, W - 5.6 * inch], rowh=[None] + [16] * 4)]))
    story.append(Spacer(1, 6))
    story.append(P("Every light run: the same 240 s heating, Phone 1 above the rotor from before ON until the rotor "
                   "stops, clock in view, wall-clock ON/OFF logged. The instructor takes all thermal images. Keep the "
                   "original movies and the Lab6_Rotor_Speed outputs with session, group and bulb ID.", BS))


def build_pdf(path, pages):
    doc = SimpleDocTemplate(path, pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch,
                            topMargin=0.65 * inch, bottomMargin=0.55 * inch, title="MIE 402 Lab 6 Radiometer",
                            author="Ehsan Roohi")
    story = []
    for i, fn in enumerate(pages):
        if i: story.append(PageBreak())
        fn(story)
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)


if __name__ == "__main__":
    print(write_csv())
    pages = [page_setup, page_sequence, page_analysis, page_report, page_pairs, page_spin_pulse, page_thermal] + \
            [lambda st, s=s, g=g: session_page(st, s, g) for s, g in PLAN.items()]
    guide = os.path.join(DOCS, "MIE402_Lab6_Radiometer_Instructions_Fall2026.pdf")
    build_pdf(guide, pages); print(guide)
    check = os.path.join(DOCS, "MIE402_Lab6_Bench_Checklist.pdf")
    build_pdf(check, [lambda st: page_setup(st, checklist=True), lambda st: page_sequence(st, checklist=True)])
    print(check)
