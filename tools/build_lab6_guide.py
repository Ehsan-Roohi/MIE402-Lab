"""Build the Lab 6 group assignments (CSV), laboratory guide (PDF) and bench checklist (PDF).

    python tools/build_lab6_guide.py

Writes site/docs/Lab6_Group_Assignments.csv, site/docs/MIE402_Lab6_Radiometer_Instructions_Fall2026.pdf and
site/docs/MIE402_Lab6_Bench_Checklist.pdf.  Requires reportlab.  Figures: tools/lab6_figures.py.

Each group records the common light run and the Stage B comparison on its session sheet. The tall-bulb
reversal team alone uses the turntable before Stage A: S0a/S0b on R1 and S0c/S0d on R2, at 45 and 33 1/3 rpm.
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
COMMON_A = ("Start with the common Stage A lamp run (pages 1-3). Measure ambient and lamp-on lux at the rotor centre. "
            "Record the rotor through lamp OFF and analyse the movie in the lab.")
PAIR_A = ("Start with the common Stage A lamp run using the assigned pair (page 5). Put R1 on the left and R2 on the "
          "right as viewed from the lamp. Measure lux at each rotor centre and keep both rotors in view.")
TALL_A = ("Before Stage A, run the lamp-off turntable test on each tall bulb at 45 and 33 1/3 rpm: S0a, S0b on R1; S0c, S0d on R2 (page 6). "
          "Then film Stage A with R1 left and R2 right at equal lamp distance. Measure lux at both rotor centres.")
TALL_B = ("Cool, then swap the two tall bulbs and repeat the light run with the witness vane and instructor's thermal "
          "images. Finish with the hair dryer on R1: COOL, then LOW WARM (pages 5 and 7).")
SWAP_B = ("Exchange R1 and R2 and repeat with the same lamp, power, heating time and cameras (page 5). "
          "Does the reversal follow the bulb or its side?")
PULSE_B = ("Use the same bulb and Stage A position at full power. Film a 5 s light pulse through rotor stop. "
           "Cool for at least 10 min and repeat with a 20 s pulse (page 6).")


def power_b(level):
    extra = " If the lamp has only two power levels, use the lower one." if level == "middle" else ""
    return (f"Use the {level} available lamp setting.{extra} Keep the same bulb, positions and {HEAT_S} s heating. "
            "Record the setting and lux. Compare steady speed and reversal with Stage A.")


def dist_b(cm):
    return (f"Set a {cm} cm gap from the emitting face of the lamp to the nearest bulb glass. Use the same bulb, "
            f"full power and {HEAT_S} s heating. Measure lux and compare steady speed and reversal with Stage A.")


PLAN = {
    "Tuesday PM":   {1: ("D", 1), 2: ("P", "lowest"), 3: ("D", 2), 4: ("U",), 5: ("T",), 6: ("W",)},
    "Wednesday AM": {1: ("P", "middle"), 2: ("D", 1), 3: ("U",), 4: ("T",), 5: ("W",), 6: ("D", 2)},
    "Wednesday PM": {1: ("D", 2), 2: ("U",), 3: ("T",), 4: ("W",), 5: ("D", 3), 6: ("P", "lowest")},
    "Thursday PM":  {1: ("U",), 2: ("T",), 3: ("W",), 4: ("D", 1), 5: ("P", "middle"), 6: ("D", 2)},
    "Friday AM":    {1: ("T",), 2: ("W",), 3: ("D", 2), 4: ("P", "lowest"), 5: ("D", 1), 6: ("U",)},
    "Friday PM":    {1: ("W",), 2: ("D", 3), 3: ("P", "middle"), 4: ("D", 2), 5: ("U",), 6: ("T",)},
}
NAMES = {"T": "tall-bulb reversal", "W": "two-bulb swap", "P": "lamp power", "D": "lamp distance",
         "U": "light-pulse test"}


def task_text(t):
    k = t[0]
    if k == "T": return TALL_A, TALL_B
    if k == "W": return PAIR_A, SWAP_B
    if k == "P": return COMMON_A, power_b(t[1])
    if k == "D": return COMMON_A, dist_b(t[1])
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
    story.append(P("<b>Start here.</b> Find your group on the session sheet (guide pages 8-13). Five groups start "
                   "the Stage A lamp run below. The <b>tall-bulb reversal team</b> starts with the four turntable "
                   "recordings on guide page 6, then joins Stage A.", NOTE))
    story.append(P("Film the rotor through lamp OFF, check whether it turns backward, and compare the result "
                   "with the Stage B task in your row.", B))
    story.append(FIG.bench_top())
    story.append(Spacer(1, 4))
    story.append(P("Set up", H2))
    story += steps([
        "Record the bulb ID (label on the base). Start upright, at rest and near room temperature (at least "
        f"{COOL_MIN} min since any lamp exposure). Keep the room lights fixed for the whole session: they are the only "
        "light after OFF.",
        "Face the rotor with the lamp at full power. Use the closest gap that leaves the panel clear of the "
        "glass. Mark the lamp and bulb positions with tape and measure the panel-to-glass gap.",
        "Lux: lift only the measured bulb by its base. Extech LT40: hold the power button, remove the sensor cap, "
        "select Lux, release HOLD. Sensor at the marked rotor centre facing the panel. Read lamp OFF (ambient) and "
        "lamp ON (total); apply ×10 or ×100 only if displayed. Lamp OFF, bulb back on its mark.",
        "Phone 1 on a tripod <b>above the rotor, looking down 30-90 degrees</b> (Figure 2; put the tripod on a box if "
        "needed), 60 fps, flash off. The hub and all four vanes must be visible. Lock exposure and focus (AE/AF lock) "
        "in room light and check vane visibility with the lamp ON. Keep the tripod fixed.",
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
       ["3", "off_start", f"Start Chronos about 2 s before the switch. Turn the lamp OFF at {HEAT_S} s on the stopwatch."],
       ["4", "off_event", "Save, re-arm and record the next 17 s clip as soon as Chronos is ready. Log its start "
                          "since OFF. Do not touch the bench."],
       ["5", "off_late", "About 60 s after OFF take another clip if any rotor still moves (spherical bulbs: always "
                         "one clip starting about 65 s after OFF)."],
       ["6", "end", "Keep Phone 1 running at least 150 s after OFF and until every rotor stops. Note the stop time."]]


def page_sequence(story, checklist=False):
    story.append(P("Recording sequence for a 240 s lamp run", H1))
    story.append(FIG.timeline(heat=HEAT_S))
    story.append(Spacer(1, 4))
    story.append(table(SEQ, [0.25 * inch, 0.85 * inch, W - 1.1 * inch]))
    story.append(P("Before Stage B", H2))
    story.append(P(f"Let the rotor stop and cool at least {COOL_MIN} min. Log the wait, make the change in your group "
                   "row and remeasure lux. Use this sequence for the next 240 s light run. Light-pulse groups use "
                   "the shorter timings on guide page 6.", BS))
    story.append(P("Photograph a vane face-on with a millimetre ruler at vane depth. For the tall-bulb team, "
                   "the instructor takes the thermal images.", BS))
    story.append(P("<b>Save and check:</b> use A_phone, A_on_start, A_on_late, A_off_start, A_off_event01 and "
                   "A_off_late as applicable. Use B_ for Stage B. Save Chronos clips in H.264 MP4 with the overlay off. "
                   "Check that the vanes, clock and switches are visible before leaving.", BS))
    if not checklist:
        story.append(P("Run log (one row per run)", H2))
        story.append(table([["run", "bulb ID", "lux OFF / ON", "gap or setting", "wall clock ON", "wall clock OFF",
                             "cool wait", "files"], ["A", "", "", "", "", "", "", ""], ["B", "", "", "", "", "", "", ""]],
                           [0.4 * inch, 0.6 * inch, 0.85 * inch, 0.95 * inch, 0.85 * inch, 0.85 * inch, 0.65 * inch,
                            W - 5.15 * inch], rowh=[None, 18, 18]))


# ----------------------------------------------------------------------------------------------- page 3: in-lab analysis
def page_analysis(story):
    story.append(P("In the lab: measure the reversal with Lab6_Rotor_Speed.py", H1))
    story.append(P("Track the vanes along the dashed ring in Figure 2. Positive speed is forward, negative speed is "
                   "backward. Check every detected change of direction against the movie.", B))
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
        "<b>Tall-bulb reversal team:</b> Include both turntable speed plots and the table on page 6. For each bulb, "
        "compare the two fits, check whether the 45 and 33 1/3 rpm runs give the same drag time and pivot parameter, "
        "and compare the turntable drag time with the lamp-off decay time.",
        "<b>Light-pulse team:</b> For each pulse, give the peak rpm, time to peak and whether the rotor reversed.",
        "Upload the group folder (all Phone 1 movies, every _speed.csv and _summary.txt, Lab6_class_results.csv and "
        "the run log) to the Lab 6 data folder announced on Canvas.",
    ], B)
    story.append(P("Keep the bulb ID with every run so the class can match light, rpm and thermal records.", NOTE))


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
    story.append(P("Tall-bulb reversal team only | witness vane and thermal images", H2))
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
    story.append(P("Turntable and light-pulse procedures", H1))
    story.append(P("Tall-bulb reversal team only | Turntable before Stage A", H2))
    story.append(P("With the lamp off, measure how long each cool rotor keeps turning once the glass stops. "
                   "Run each tall bulb at 45 rpm and again at 33 1/3 rpm.", B))
    story.append(FIG.spin_test())
    story += steps([
        "Set the test lamp aside and leave it OFF. Label the tall bulbs R1 and R2. Secure the base of R1 at the "
        "centre of the platter with putty or double-sided tape. Lock the tone arm. Keep the glass clear.",
        "Start Phone 1 on a separate tripod above the rotor. Include the clock, hub and vanes. Film 10 s at rest, "
        "then turn the platter at <b>45 rpm</b> for 60 s.",
        "Switch off the turntable and hold the platter rim still. Record the time the <b>platter stops</b>. Keep "
        "filming until the vanes stop relative to the glass. Save as <b>S0a_phone</b> and record R1's bulb ID.",
        "Keep R1 in place. Repeat steps 2-3 at <b>33 1/3 rpm</b> and save as <b>S0b_phone</b>.",
        "Repeat steps 1-4 with R2: <b>S0c_phone</b> (45 rpm) and <b>S0d_phone</b> (33 1/3 rpm), with R2's bulb "
        "ID. Move both bulbs to their Stage A marks and begin the lamp run.",
    ])
    story.append(P("Analyse each movie using its own ellipse, bulb ID and platter-stop file time. Example for "
                   "Tuesday PM group 5; substitute your own values (use --platter-rpm 33.33 for S0b and S0d):", BS))
    story.append(P("python Lab6_Rotor_Speed.py S0a_phone.mov --ellipse 812 1305 140 60 0 --off 71.4 --spin "
                   "--platter-rpm 45 --session \"Tue PM\" --group 5 --bulb 7 --run S0a", CODE))
    story.append(P("Use the summary to compare drag alone with drag plus approximately constant pivot friction. "
                   "The fitted <i>w</i><sub>c</sub> is the speed at which the two resisting torques are equal in that model.", BS))
    story.append(table([["run / bulb ID", "platter rpm", "start rpm", "drag time (s)", "pivot parameter "
                         "<i>w</i><sub>c</sub> (rpm)", "drag-only time (s)", "preferred model", "stop after platter (s)"],
                        ["S0a / R1:", "45", "", "", "", "", "", ""], ["S0b / R1:", "33 1/3", "", "", "", "", "", ""],
                        ["S0c / R2:", "45", "", "", "", "", "", ""], ["S0d / R2:", "33 1/3", "", "", "", "", "", ""]],
                       [0.75 * inch, 0.6 * inch, 0.6 * inch, 0.8 * inch, 0.95 * inch, 0.95 * inch, 1.05 * inch,
                        W - 5.7 * inch], rowh=[None] + [17] * 4))
    story.append(P("Light-pulse team only | Stage B", H2))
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
    tall = next(g for g, t in groups.items() if t[0] == "T")
    story.append(P(f"<b>Start:</b> Group {tall} takes the four turntable recordings on page 6 before Stage A. "
                   "The other five groups begin Stage A immediately (pages 1-3). After Stage A, cool for at least "
                   "10 min and follow your row.", B))
    rows = [["Group", "Task", "Your assigned comparison"]]
    for g in range(1, 7):
        t = groups[g]
        instructions = task_text(t)[1]
        if t[0] == "T":
            instructions = "<b>Before A:</b> 45 and 33 1/3 rpm on R1, then R2 (S0a-S0d). <b>Stage B:</b> " + instructions
        rows.append([f"Group {g}", NAMES[t[0]], instructions])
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
    story.append(P("For each 240 s light run, keep the clock in the phone movie and log wall-clock ON/OFF. "
                   "Label every movie and speed result with session, group and bulb ID.", BS))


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
