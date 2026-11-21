"""Build the Lab 6 group assignments (CSV), laboratory guide (PDF) and bench checklist (PDF).

    python tools/build_lab6_guide.py

Writes site/docs/Lab6_Group_Assignments.csv, site/docs/MIE402_Lab6_Radiometer_Instructions_Fall2026.pdf and
site/docs/MIE402_Lab6_Bench_Checklist.pdf.  Requires reportlab.

Design (Fall 2026, revised Nov 21): every group records the full speed history of the same bulb from before lamp ON
until the rotor stops after OFF, with a fixed camera and a fixed heating time.  The speed history contains two time
scales (gas drag on the rotor, and heating/cooling of the vanes).  Two new Stage B tasks separate them: a dark
spin test (drag only, no light) and a light-pulse test.  Angle, sideways-shift and rear-row tasks are replaced.
"""
import csv
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "site", "docs")
HEADER = "MIE 402 | Lab 6 | Fall 2026 | Prof. Ehsan Roohi"
HEAT_S = 240                     # fixed lamp-on time for every light run
COOL_MIN = 10                    # minimum cooling between runs on one bulb

# ----------------------------------------------------------------------------------------------- assignments
COMMON_A = ("Complete the common Stage A on page 1. Measure lamp-off and lamp-on lux at each bulb position in both "
            "stages (page 1).")
PAIR_A = ("Use the other assigned pair, R1 left and R2 right. Follow pages 1 and 3. Measure lamp-off and lamp-on lux "
          "at each bulb position in both stages (page 1).")
TALL_A = ("Use the two tall bulbs. R1 left, R2 right, at equal lamp distance. Follow pages 1 and 3. Measure lamp-off "
          "and lamp-on lux at each bulb position in both stages (page 1).")
TALL_B = ("Reverse-rotation team - two tall bulbs. A: R1 left, R2 right. B: exchange positions after cooling. Film both "
          "continuously from 5 s before lamp ON until both rotors stop after OFF (at least 150 s after OFF). Follow "
          "page 3 for timing and the four report rows. After B, test the same tall R1 with the hair dryer (COOL, then "
          "LOW WARM) with the test lamp off (page 3). The instructor takes the thermal images.")
SWAP_B = ("Two bulbs - swap comparison: use the other assigned pair. A: R1 left, R2 right, side by side. B: swap their "
          "positions. Keep lamp, height, power, heating time and cameras fixed. Record both bulbs in each movie. "
          "Follow page 3.")
SPIN_B = ("Dark spin test (page 4): after Stage A and at least 10 min of cooling, put the same bulb on the turntable "
          "with the test lamp off. Run 33 1/3 rpm twice and 45 rpm twice, 90 s each; after each run stop the platter "
          "and film the rotor until it stops.")
PULSE_B = ("Light-pulse test (page 4): same bulb, Stage A position and full power. From rest and cool, switch the lamp "
           "ON for 5 s, then OFF; film until the rotor stops. Cool at least 10 min, then repeat with a 20 s pulse.")


def power_b(level):
    extra = " If the lamp has only two power levels, use the lower one." if level == "middle" else ""
    return (f"Change lamp power: select the {level} available power setting. Keep exactly the Stage A lamp/bulb "
            f"positions, the same bulb and the same {HEAT_S} s heating time.{extra} Record the setting and measured "
            "lux; do not assume a percentage.")


def dist_b(cm):
    return (f"Change distance: move the lamp back until the emitting-face-to-glass gap is {cm} cm. Keep the same "
            f"bulb, full lamp power, panel height, direction and the same {HEAT_S} s heating time.")


# task per (session, group): tall team and pair team keep their previous group numbers
PLAN = {
    "Tuesday PM":   {1: ("D", 1), 2: ("P", "lowest"), 3: ("S",), 4: ("U",), 5: ("T",), 6: ("W",)},
    "Wednesday AM": {1: ("P", "middle"), 2: ("S",), 3: ("U",), 4: ("T",), 5: ("W",), 6: ("D", 2)},
    "Wednesday PM": {1: ("S",), 2: ("U",), 3: ("T",), 4: ("W",), 5: ("D", 3), 6: ("P", "lowest")},
    "Thursday PM":  {1: ("U",), 2: ("T",), 3: ("W",), 4: ("D", 1), 5: ("P", "middle"), 6: ("S",)},
    "Friday AM":    {1: ("T",), 2: ("W",), 3: ("D", 2), 4: ("P", "lowest"), 5: ("S",), 6: ("U",)},
    "Friday PM":    {1: ("W",), 2: ("D", 3), 3: ("P", "middle"), 4: ("S",), 5: ("U",), 6: ("T",)},
}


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
        names = {"T": "tall-bulb reversal", "W": "two-bulb swap", "P": "lamp power", "D": "lamp distance",
                 "S": "dark spin test", "U": "light-pulse test"}
        for s, groups in PLAN.items():
            for g in range(1, 7):
                a, b = task_text(groups[g])
                w.writerow([s, g, names[groups[g][0]], a, b])
    return path


# ----------------------------------------------------------------------------------------------- PDF helpers
ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=15, leading=18, spaceAfter=4,
                    textColor=colors.HexColor("#881c1c"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=14, spaceBefore=6,
                    spaceAfter=3, textColor=colors.HexColor("#333333"))
B = ParagraphStyle("B", parent=ss["BodyText"], fontName="Helvetica", fontSize=9, leading=11.4, spaceAfter=3,
                   alignment=TA_LEFT)
BS = ParagraphStyle("BS", parent=B, fontSize=8.4, leading=10.4)
NOTE = ParagraphStyle("NOTE", parent=B, backColor=colors.HexColor("#f3f0e8"), borderPadding=4, spaceBefore=3,
                      spaceAfter=6)
CELL = ParagraphStyle("CELL", parent=B, fontSize=8.4, leading=10.2, spaceAfter=0)


def P(t, st=B): return Paragraph(t, st)


def steps(items, st=B):
    return [P(f"{i}. {t}", st) for i, t in enumerate(items, 1)]


def table(rows, widths, header=True):
    data = [[P(c, CELL) if isinstance(c, str) else c for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    sty = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
           ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if header:
        sty.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e0d0")))
    t.setStyle(TableStyle(sty))
    return t


def on_page(c, doc):
    c.saveState()
    c.setFont("Helvetica", 8.5); c.setFillColor(colors.HexColor("#555555"))
    c.drawString(0.6 * inch, letter[1] - 0.45 * inch, HEADER)
    c.drawRightString(letter[0] - 0.6 * inch, letter[1] - 0.45 * inch, str(doc.page))
    c.restoreState()


W = letter[0] - 1.2 * inch

# ----------------------------------------------------------------------------------------------- page 1
WHY = ("<b>Why this sequence.</b> After the lamp goes ON or OFF the rotor speed changes with two time scales: gas "
       "drag on the rotor, and heating or cooling of the vanes. A fixed camera that films the same bulb from before "
       f"ON until the rotor stops, a fixed {HEAT_S} s heating time and the first 15 s after OFF are what make the two "
       "separable. Do not skip any part of the phone recording.")

SETUP = [
    "Record bulb IDs (label on the base). The reverse-rotation team uses the two tall bulbs; the swap team uses its "
    f"assigned pair (page 3). Start upright, at rest and near room temperature (at least {COOL_MIN} min since any lamp "
    "exposure). Keep the room lighting fixed for the whole session: it is the only light after OFF.",
    "For A, centre the panel at rotor height and face it toward the rotor at full power. Leave a small gap without "
    "touching the glass. Mark positions and measure the actual panel-to-glass gap.",
    "Measure lux before A and B. Lift only the measured bulb by its base. On the Extech LT40, hold the power button to "
    "turn it on, remove the sensor cap and select Lux (LUX/FC). Release HOLD if active. Place the sensor at the marked "
    "rotor centre facing the panel. Keep your shadow out of the beam.",
    "Wait for a stable reading with the lamp OFF (ambient), then ON at the assigned setting (total). Record both in lux "
    "for each bulb position, applying ×10 or ×100 only if displayed. Switch the lamp OFF and return the bulb to its mark.",
    "Set Chronos to 1280 × 1024 at 1000 capture frames/s. Record the actual frame rate and room temperature. "
    "Photograph the setup.",
    "Phone: on a tripod or clamp, never hand-held, at 60 fps (120 fps if available) and flash off. Frame the hub, a "
    "vane corner, a fixed glass or base detail and the lamp. Lock exposure and focus (AE/AF lock) in room light with "
    "the lamp OFF; check with the lamp ON that the vanes are still visible (if not, lock with the lamp ON). The phone "
    "must not re-adjust during the run.",
    "Put a clock showing seconds (a second phone stopwatch) inside the phone camera view. Log the wall-clock time "
    "(to the second) of every lamp ON and OFF. The instructor's thermal images are matched to your runs by this clock.",
]

SEQ = [["", "Clip / action", "What to do"],
       ["0", "phone_start", "Start the phone at least 5 s before lamp ON. It runs continuously until every rotor has "
                            "stopped after OFF, including all Chronos save gaps."],
       ["1", "on_start", "Start Chronos, then switch the lamp ON. Note the switch frame. Start the stopwatch at ON."],
       ["2", "on_late", "About 150 s after ON, take a second Chronos clip. Log its actual start time since ON."],
       ["3", "off_start", f"At {HEAT_S} s after ON, start Chronos, then switch the lamp OFF about 2 s into the clip. "
                          "Note the switch frame and the actual heating time."],
       ["4", "off_event", "Save, re-arm and record the next 17 s clip as soon as Chronos is ready. Log its start since "
                          "OFF. These first clips after OFF are the most valuable data of the run."],
       ["5", "off_late", "At 60 s after OFF check every rotor; record a clip if any rotor moves. Spherical bulbs: save one "
                         "17 s clip starting about 65 s after OFF even if the rotor looks still (one bulb recoiled at "
                         "74-78 s)."],
       ["6", "end", "Keep the phone running at least 150 s after OFF and until every rotor stops. Log the stop time."]]


def page1(story, checklist=False):
    story.append(P("Lab 6: everyone completes Stage A first" if not checklist else "Lab 6 | Bench checklist", H1))
    story.append(P(WHY, NOTE))
    story.append(P("Set up (Stages A and B)", H2))
    story += steps(SETUP, BS)
    story.append(P(f"Recording sequence (every light run; heating time {HEAT_S} s)", H2))
    story.append(table(SEQ, [0.25 * inch, 0.85 * inch, W - 1.1 * inch]))
    story.append(Spacer(1, 4))
    story.append(P("Stage B - repeat with your assigned change", H2))
    story.append(P(f"Let the rotor stop and cool at least {COOL_MIN} min (log the wait). Set up B, repeat both lux "
                   "readings at each bulb, then repeat the same sequence with the same heating time. Spin and pulse "
                   "groups follow page 4 instead.", BS))
    story.append(P("<b>Thermal images:</b> the instructor takes the Fluke images during the session. Keep the clock in "
                   "view and log wall-clock ON/OFF times. Do not touch or move the bulb while an image is taken.", BS))
    story.append(P("<b>Once per group:</b> photograph a vane face-on beside a millimetre ruler at vane depth. Save the "
                   "original photo. At home, calibrate a 10 mm span in ImageJ and estimate dimensions. Curved glass "
                   "causes refraction error.", BS))
    story.append(P("<b>Files:</b> save the original A/B movies in your group folder with names like A_phone, "
                   "A_on_start, A_off_start and A_off_event01. Save Chronos as H.264 MP4 with overlay off. "
                   "<b>Before leaving:</b> play each saved file. Check sharp vane edges, the ON and OFF cues, the "
                   "clock, both bulbs if paired and the full duration. Repeat any unusable run while the setup is "
                   "available. Do the MATLAB analysis at home.", BS))


# ----------------------------------------------------------------------------------------------- page 2
def page2(story):
    story.append(P("At home | MATLAB analysis and report", H1))
    story.append(P("Mark vane passages", H2))
    story += steps([
        "Unzip Lab 6 MATLAB files (complete bundle). Run Mark_Lab6_Passage_Frames.m. Left/Right moves through frames, "
        "Up/Down changes the step, Space marks, Backspace undoes and Q saves.",
        "Choose a fixed line. Use p = 1 for one identifiable vane or p = 4 for four verified, equally spaced passages "
        "per turn. Mark at least three consecutive same-direction crossings, using single frames near each crossing. "
        "Split at reversals. Note clockwise/counterclockwise viewed from above. A partner checks p and crossings.",
        "<b>Event timing.</b> Use the phone file as the master clock: time since ON or OFF = phone time of the frame "
        "minus phone time at the switch. If only a Chronos clip resolves the motion, time since OFF = actual start "
        "delay + frame number / capture fps (first frame = 0).",
    ], BS)
    story.append(P("Speed history (all groups)", H2))
    story.append(P("From the continuous phone file give the rotor speed from ON until the rotor stops: one rpm value "
                   "for every window of at least three consecutive crossings, at least every 5 s while the rotor "
                   "moves. Use the Chronos clips for the first 17 s after ON and after OFF, where the phone may not "
                   "resolve fast vanes. Plot rpm against time since ON for each stage and bulb, with OFF marked. "
                   "Save the table as a CSV with session, group, bulb ID and stage.", BS))
    story.append(P("Compare A and B", H2))
    story += steps([
        "Fill the comparison log. Use recorded, stationary or insufficient. Note group, bulb and settings, the phone "
        "file, the observed pause/turn times and extra clip names with start delays.",
        "Run Compare_Lab6_Illumination_Runs.m on your log for lamp-on/off speed plots, late-on mean rpm versus "
        "measured lux, and summary/interval CSVs. Use A as the reference.",
        "Report the steady speed (mean rpm over the last 30 s before OFF), the B/A ratio of steady speeds (only if A "
        "is nonzero) and the lux of both stages.",
    ], BS)
    story.append(P("Decay time: estimate T = -1/slope only for a straight ln(rpm) trend within one continuous, "
                   "positive-speed, same-direction interval after OFF; give the interval used. Otherwise report "
                   "unavailable. A curved ln(rpm) at early times is expected (the vanes are still cooling) - report "
                   "where it becomes straight.", BS))
    story.append(P("Reversal and partial turns", H2))
    story.append(P("Watch the entire phone recording for each bulb. Take its lamp-on direction as forward. Check a "
                   "suspected turn in the original Chronos clip if it covers the event. Follow one vane corner around "
                   "the hub against a fixed glass or base detail. Report the time from OFF to the first backward "
                   "motion and how far the rotor turns (full turns, or projected degrees for a partial turn). If no "
                   "turn is visible, give the last observed time. Mark gaps or camera movement as unclear.", BS))
    story.append(P("Submit", H2))
    story += steps([
        "Setup photos, marked vane-dimension photo and a compact A/B settings table (bulb IDs, lux, gap, power "
        "setting, heating time, wall-clock ON/OFF).",
        "The speed-history plot and CSV, the steady speeds and the decay times with their intervals. For each stage "
        "and bulb, state the initial direction and observed pause/reversal times or the observation end time.",
        "Discuss heating and gas momentum transfer using your Pre-Lab 6 model. Lux is not absorbed heating power. "
        "Speed alone cannot determine pressure or Kn: the dark spin test (page 4) measures the gas-drag time that, "
        "with the vane mass, is needed for that.",
    ], BS)
    story.append(P("Report due: Thursday, December 10, 2026, 11:59 PM. Keep the original movies; repeated tests of "
                   "one bulb count as one device.", BS))


# ----------------------------------------------------------------------------------------------- page 3
def page3(story):
    story.append(P("Two-bulb teams | setup and report", H1))
    story.append(P("Read your session row first. The reverse-rotation team takes the two tall bulbs. The swap team "
                   "takes a different pair. Both follow the page 1 sequence; the phone films both rotors.", B))
    story.append(table([["Stage A | both teams", "Stage B | swap (both teams)"],
                        ["Lamp<br/><br/>R1 (left)  &nbsp;&nbsp;&nbsp;  R2 (right)",
                         "Lamp<br/><br/>R2 (left)  &nbsp;&nbsp;&nbsp;  R1 (right)"]], [W / 2, W / 2]))
    story.append(Spacer(1, 4))
    story += steps([
        "Record the actual ID of each bulb as R1 or R2 and keep these labels when moving the bulbs. Use the same R1/R2 "
        "mapping for the tall pair in every section. From the lamp looking toward the bulbs, R1 is left and R2 right, "
        "at equal distance and rotor height, with space between the bulbs.",
        "Centre the lamp on the pair. Measure OFF and ON lux at each marked rotor centre (page 1) and replace the bulb. "
        "Photograph the setup. Keep both rotors, bases, the lamp and the clock in the phone view. Frame both rotors "
        "on Chronos.",
        f"Stage B: let both rotors stop and cool at least {COOL_MIN} min. Put R2 on the left mark and R1 on the right. "
        f"Repeat the page 1 sequence with the same power, the same {HEAT_S} s heating time and fixed cameras.",
        "Reverse-rotation team, A and B: after off_start take three more 17 s Chronos clips as soon as Chronos is "
        "ready; log each start since OFF. Keep the phone running at least 150 s after OFF and until both rotors stop.",
    ], BS)
    story.append(P("Reverse-rotation team | reversal results", H2))
    story.append(P("For each bulb take its lamp-on direction as positive. Find the first frame of backward motion that "
                   "continues across several frames. Reversal time = phone time at this frame minus phone time at OFF. "
                   "Log a brief backward twitch as recoil; for no visible turn give the end time; for an obscured turn "
                   "write unclear. Mark at least three consecutive crossings in a confirmed backward run and give the "
                   "largest reverse rpm with a minus sign (N/A if too few crossings). Did the turn follow the bulb or "
                   "its side?", BS))
    story.append(P("Hair-dryer test after Stage B | reverse-rotation team only", H2))
    story += steps([
        "Use the same tall R1. Let it stop and cool. Keep the test lamp and phone flash off. Fix the phone above the "
        "hub with the clock in view. Aim the nozzle at the glass from 30 cm, at vane height.",
        "Film 10 s at rest. Run COOL on low fan for 150 s. Show dryer ON and OFF on camera and log their wall-clock "
        "times. Film at least 150 s after OFF and until R1 stops. Let R1 stop and cool. Repeat on LOW WARM at the "
        "same fan speed and distance. Log both waits. Stop if the base moves.",
        "The instructor photographs R1's glass with the Fluke before each run, at dryer OFF and at the first "
        "sustained reversal. Tell the instructor when you switch the dryer.",
        "Report for each setting: direction viewed from above, the speed history (rpm against time) and the first "
        "sustained reversal time relative to dryer OFF (or the last observed time).",
    ], BS)
    story.append(P("Report A/R1, A/R2, B/R1 and B/R2 in the table on your session page. Include bulb ID, run, event "
                   "and wall-clock time so the instructor's glass temperatures can be added.", NOTE))


# ----------------------------------------------------------------------------------------------- page 4
def page4(story):
    story.append(P("Dark spin test and light-pulse test", H1))
    story.append(P("<b>Why.</b> In the light runs the two time scales (gas drag and vane heating) are mixed. With the "
                   "lamp off and the bulb spun on a turntable, the vanes stay at room temperature: the rotor's motion "
                   "relative to the glass decays by gas drag and pivot friction only. A short light pulse gives the "
                   "response to a known heating input. Together with the page 1 runs these separate the two times.",
                   NOTE))
    story.append(P("Dark spin test (spin groups, Stage B)", H2))
    story += steps([
        f"Finish Stage A on the same bulb, then let it cool at least {COOL_MIN} min. Move the test lamp away and keep "
        "it OFF. Keep the room light fixed and the phone flash off.",
        "Centre the bulb on the turntable platter and fix its base with putty or double-sided tape. The glass must not "
        "touch anything. Check the platter is level.",
        "Fix the phone on a tripod above or beside the turntable (not on it) with the clock in view. Frame the hub, a "
        "vane corner and a mark on the base. Lock exposure and focus.",
        "Start the phone. Film 10 s at rest. Switch the platter ON at 33 1/3 rpm and let it run 90 s (the rotor is "
        "dragged up toward the platter speed).",
        "Stop the platter quickly: switch it off and hold the platter rim still by hand. Show the stop on camera. "
        "Start a Chronos clip at the stop. Keep filming until the rotor has stopped relative to the glass (at least "
        "90 s).",
        "Wait 2 min with the rotor at rest. Repeat once at 33 1/3 rpm, then twice at 45 rpm. Log the platter speed "
        "and the wall-clock stop time of each run.",
        "If no motor turntable is available, use the ball-bearing turntable by hand: turn it steadily about one turn "
        "every 2 s for 60 s, then stop and hold it. Label these runs hand-driven.",
    ], BS)
    story.append(P("<b>Analysis.</b> After the stop the glass is still, so mark passages against a fixed glass or base "
                   "detail as in page 2. Plot ln(rpm) against time after the stop; if straight, report the drag time "
                   "T_spin = -1/slope and its interval. Give T_spin for each run, the mean and the spread, the rpm just "
                   "after the stop, and compare T_spin with the decay time after lamp OFF in Stage A.", BS))
    story.append(P("Light-pulse test (pulse groups, Stage B)", H2))
    story += steps([
        f"Finish Stage A, then let the same bulb stop and cool at least {COOL_MIN} min. Keep the Stage A position and "
        "full power.",
        "Start the phone (clock in view) at least 5 s before ON. Start Chronos, switch the lamp ON for 5 s by the "
        "stopwatch, then OFF. Log the actual ON duration from the Chronos frames.",
        "Re-arm Chronos and record 17 s clips as soon as ready. Keep the phone running until the rotor stops.",
        f"Cool at least {COOL_MIN} min with the rotor at rest. Repeat with a 20 s pulse.",
    ], BS)
    story.append(P("<b>Analysis.</b> For each pulse plot rpm against time since ON. Report the peak rpm, the time of "
                   "the peak after ON, the time the rotor stops or reverses, and the total number of turns. Compare "
                   "the two pulses: is the response to the 20 s pulse four times larger, or not?", BS))


# ----------------------------------------------------------------------------------------------- session pages
def session_page(story, session, groups):
    story.append(P(f"{session} — your group's task", H1))
    story.append(P("Find your group below before choosing bulbs. Complete the common Stage A on page 1, then the "
                   "single Stage B task in your row. Two-bulb teams also use page 3; spin and pulse groups use page 4.",
                   B))
    rows = [["Group", "Stage B — do this after Stage A"]]
    tall = None
    for g in range(1, 7):
        t = groups[g]
        rows.append([f"Group {g}", task_text(t)[1]])
        if t[0] == "T": tall = g
    story.append(table(rows, [0.7 * inch, W - 0.7 * inch]))
    story.append(Spacer(1, 6))
    story.append(KeepTogether([
        P(f"Group {tall} only | tall-bulb results", H2),
        P("Use this table in your report. Record sustained reversal, brief recoil, no reversal through a stated time, "
          "or unclear. Enter N/A when an event time or speed cannot be measured.", BS),
        table([["Stage / bulb", "Side", "Observed outcome", "Reversal time (s after OFF)",
                 "Fastest measured reverse speed (signed rpm)"],
               ["A / R1", "Left", "", "", ""], ["A / R2", "Right", "", "", ""],
               ["B / R1", "Right", "", "", ""], ["B / R2", "Left", "", "", ""]],
              [0.9 * inch, 0.6 * inch, 1.9 * inch, 1.5 * inch, W - 4.9 * inch])]))
    story.append(Spacer(1, 6))
    story.append(P("Before recording B: photograph the changed setup and record its measured setting. Every light run "
                   f"uses the same {HEAT_S} s heating time and a phone that films from before ON until the rotor "
                   "stops. R1/R2 are labels on your pair, not model numbers (page 3).", BS))
    story.append(P("At home: save the passage CSVs, speed-history CSV, comparison log and plots with your original "
                   "movies. Include session, group and actual bulb IDs so repeated runs on the same device can be "
                   "identified.", BS))
    story.append(P("The instructor takes all thermal images. Log wall-clock ON/OFF (and dryer or platter) times so the "
                   "images can be matched to your runs.", BS))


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
    pages = [page1, page2, page3, page4] + [lambda st, s=s, g=g: session_page(st, s, g) for s, g in PLAN.items()]
    guide = os.path.join(DOCS, "MIE402_Lab6_Radiometer_Instructions_Fall2026.pdf")
    build_pdf(guide, pages); print(guide)
    check = os.path.join(DOCS, "MIE402_Lab6_Bench_Checklist.pdf")
    build_pdf(check, [lambda st: page1(st, checklist=True)]); print(check)
