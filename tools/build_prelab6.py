"""Build site/docs/MIE402_PreLab6_Fall2026.pdf (assignment sheet for the Pre-Lab 6 notebook).

    python tools/build_prelab6.py

Revised Dec 1: Q3b and Q5 match the two-bulb, recording-only laboratory guide.
The Q1-Q2 numerical teaching example is unchanged. Five required figures.
"""
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
import matplotlib

# DejaVu Sans (shipped with matplotlib) has the Greek letters used in the equations
_fd = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
pdfmetrics.registerFont(TTFont("DejaVu", os.path.join(_fd, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", os.path.join(_fd, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Oblique", os.path.join(_fd, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-BoldOblique", os.path.join(_fd, "DejaVuSans-BoldOblique.ttf")))
addMapping("DejaVu", 0, 0, "DejaVu"); addMapping("DejaVu", 1, 0, "DejaVu-Bold")
addMapping("DejaVu", 0, 1, "DejaVu-Oblique"); addMapping("DejaVu", 1, 1, "DejaVu-BoldOblique")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "docs", "MIE402_PreLab6_Fall2026.pdf")
HEADER = "MIE 402 | Prof. Ehsan Roohi | Fall 2026"
PAPER = "https://arxiv.org/abs/1512.02590v2"
PDF = "https://arxiv.org/pdf/1512.02590v2"

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="DejaVu-Bold", fontSize=15, leading=18, spaceAfter=4,
                    textColor=colors.HexColor("#881c1c"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="DejaVu-Bold", fontSize=11, leading=13.5, spaceBefore=6,
                    spaceAfter=2, textColor=colors.HexColor("#333333"))
B = ParagraphStyle("B", parent=ss["BodyText"], fontName="DejaVu", fontSize=8.8, leading=11.6, spaceAfter=3)
NOTE = ParagraphStyle("NOTE", parent=B, backColor=colors.HexColor("#f3f0e8"), borderPadding=4, spaceBefore=2,
                      spaceAfter=5)


def P(t, st=B): return Paragraph(t, st)


def on_page(c, doc):
    c.saveState(); c.setFont("DejaVu", 8); c.setFillColor(colors.HexColor("#555555"))
    c.drawString(0.65 * inch, letter[1] - 0.45 * inch, HEADER)
    c.drawRightString(letter[0] - 0.65 * inch, letter[1] - 0.45 * inch, str(doc.page)); c.restoreState()


story = [
    P("Pre-Lab 6: Radiometer", H1),
    P("Submit one Word or PDF on Canvas before your own Lab 6 section. Include your name, section, answers Q1-Q6 and "
      "<b>five figures</b>. Open the supplied notebook, run all cells and use its final download cell. Keep the required "
      "numerical settings unchanged; no code edits are needed. The numerical examples are not measurements of our bulb."),
    P("<b>Updated December 1:</b> use the current two-page guide: different bulbs in Runs 1 and 2; "
      "3 min ON + 3 min OFF; Chronos at 250 fps for the first 2 min. Q1-Q2 retain their 1000 fps "
      "teaching example; do not substitute the laboratory camera setting.", NOTE),
    P("Q1. From frames to rotation speed", H2),
    P("Passages occur at frames 0, 250, 500, ..., 2000. Capture rate = 1000 fps; four selected events correspond to one "
      "full revolution. Calculate elapsed seconds, completed turns, mean rpm and angular speed [rad/s]. Show "
      "substitutions and units. Nine event marks give eight intervals. <b>Figure 1:</b> PreLab6_Passages.png. Explain "
      "the slope of cumulative revolutions versus time."),
    P("Q2. Two measurement mistakes", H2),
    P("Make a three-row rpm table: correct values; 60 fps used instead of 1000 fps; one event per turn used instead of "
      "four. Treat the mistakes separately. State the direction and factor of each error. Explain how to check capture "
      "rate and verify the event count from one full turn."),
    P("Q3a. A simple rotational response", H2),
    P("Run the response cell for time constants 1, 3 and 6 s, all approaching 90 rpm from rest. Include <b>Figure 2:</b> "
      "PreLab6_Response.png and identify the slowest response. For constant driving torque and linear loss, start from "
      "I dω/dt = τ0 - bω, with ω(0) = 0. Derive the exponential solution: show the steady value and integration step. "
      "Define T = I/b and calculate the fraction of final speed reached at t = T. Explain why heating can violate the "
      "constant-torque assumption."),
    P("Q3b. Why can the rotor turn backward after lamp-off? (required)", H2),
    P("Run Cell 2b. After OFF (t = 0) it solves I dω/dt = τ(t) - bω from the steady speed ω0 = τ0/b for three torque "
      "histories: A, τ = 0 (drag only); B, τ = τ0 e<super>-t/Tth</super> (the vanes cool); C, τ = τ0[(1+β) "
      "e<super>-t/Tth</super> - β e<super>-t/Tslow</super>] (the vanes cool and a small opposite torque remains while the "
      "glass cools). Supplied values: T = I/b = 10 s, Tth = 4 s, β = 0.15, Tslow = 60 s, ω0 = 90 rpm."),
    P("Include <b>Figure 3:</b> PreLab6_Reversal.png. (1) Which case turns backward? (2) Solve case A and show that ω "
      "cannot change sign: why can inertia and drag alone not produce a reversal? (3) From the printed output of case C "
      "give the reversal time, the fastest reverse speed and the reverse turns; which sign must the torque have for "
      "backward rotation? (4) Run 2 uses a different bulb at the same lamp power and measured gap. Choose one model parameter "
      "(I, b, beta or Tslow) that could differ, state an assumption and predict its possible effect on reversal. "
      "No video analysis is required. Steady speed at OFF is a teaching-model assumption; 3 min of heating "
      "does not guarantee it in the experiment."),
    P("Symbols: I = rotor inertia [kg m²]; ω = angular speed [rad/s]; t = time [s]; τ0 = driving torque before OFF and "
      "τ(t) = driving torque [N m]; b = linear loss coefficient [N m s]; T = I/b [s]; Tth, Tslow = cooling times of the "
      "vanes and of the glass [s]; β = relative size of the opposite torque."),

    P("Q4. Read a short research example", H2),
    P(f'Wolfe, Larraza and Garcia (2016), <i>A Horizontal Vane Radiometer: Experiment, Theory, and Simulation</i>. '
      f'<a href="{PAPER}" color="blue">Article</a> | <a href="{PDF}" color="blue">Open PDF</a>. Read only the abstract '
      "(PDF p. 1), Figure 1 and its introduction (p. 2), and Figure 4 with the opening paragraph of Section III (p. 5). "
      "Write three answers, 2-3 sentences each; cite the paper once."),
    P("1. Using Figure 1, identify thermal-creep shear and the edge-related pressure force (Einstein effect). Where do "
      "they act, and why is residual gas needed? 2. Is Figure 4 monotonic? Explain why speed alone cannot determine our "
      "bulb pressure or Kn = λ/L, considering driving torque and drag (λ: mean free path; L: a chosen characteristic "
      "length). The paper uses horizontal vanes; do not calibrate our vertical-vane bulb with its curve. 3. Name two "
      "real radiometer effects absent from our independent-collision wall model. Can more samples add those effects or "
      "turn the pressure difference into an rpm prediction? No full-paper summary, copied figure or extra derivation "
      "is required."),

    PageBreak(),
    P("Q5. Plan two bulb recordings and the cameras", H2),
    P('Read the <a href="https://ehsan-roohi.github.io/MIE402-Lab/docs/MIE402_Lab6_Radiometer_Instructions_Fall2026.pdf" color="blue">current two-page guide</a>. '
      "For this pre-lab, plan the standard lamp test with different assigned bulbs for Runs 1 and 2. No group-row or stage assignment is needed. "
      "Make one <b>hold fixed / vary / record</b> table. Include lamp power, measured panel-to-nearest-glass gap, "
      "room light, heating/recording durations, camera settings, bulb IDs, cooling wait and file/timing notes. "
      "Use <b>3 min ON + 3 min OFF</b>. Both bulbs start stopped, at least 10 min after previous heating; "
      "record the actual wait. Recheck the gap and camera framing after swapping bulbs."),
    P("In two sentences, use Q3b to predict conditionally how changing bulbs could affect rotation during heating "
      "and the timing or size of reversal. State your assumption; neither steady speed after 3 min nor reversal "
      "of a larger bulb is guaranteed."),
    P("Answer briefly: (1) Why fix the phone slightly above the hub, showing all four vanes without glare? Why "
      "can low-frame-rate video give an ambiguous direction at high speed? (2) Why hold lamp power, measured "
      "gap and heating duration fixed and record each cooling wait? (3) Chronos uses <b>250 fps for the first "
      "120 s</b> (or less if the verified buffer is shorter); the lamp turns OFF at 180 s. Why must the phone "
      "record the whole test, including 180 s after OFF? Which recording contains OFF and later reversal?"),
    P("No measurements or extra figures are required. In the lab, the assigned hair-dryer group follows the "
      "guide's HOT/COOL procedure instead of the lamp tests. Turntable and thermocouple tests also remain "
      "instructor-assigned. No additional pre-lab plan is required for these tests."),

    P("Q6. Required molecular Monte Carlo", H2),
    P("Run the required cells. They sample molecular wall-crossing speeds, calculate collision impulses and average the "
      "two face pressures. The normalized pressure difference is compared with the analytical wall-model expectation. "
      "The fixed seeds reproduce the sampled results."),
    P("<b>Q6a:</b> Figure 4, PreLab6_MC_Velocities.png (a = 1). Explain the hotter-wall speed distribution and why "
      "wall-crossing samples are flux-weighted rather than ordinary bulk Gaussian samples."),
    P("<b>Q6b:</b> Figure 5, PreLab6_MC_Force.png. Copy the nine-row table for a = 1, 0.5, 0 and equal/hot-cold/reversed "
      "temperatures, with sampled and analytical ΔP/Pgas. Explain the zero expectation at equal temperatures, the sign "
      "reversal and the effect of a. Here a is the diffuse molecular-reflection fraction, not optical absorptivity."),
    P("<b>Q6c:</b> Run and inspect the convergence plot; you need not insert it. Explain the change in scatter with N, why "
      "halving sampling error typically requires four times as many samples, and why more samples cannot fix missing "
      "physics."),
    P("<b>Q6d:</b> Copy the sampled and analytical results for the four supplied states into a four-row table. The first "
      "two have a = 1 on both faces; explain how both faces can warm while their contrast decreases, why longer "
      "illumination need not keep increasing speed, and the role of losses. The last two are a thin aluminium vane "
      "(both faces at one temperature) with a_black = 1 and a_shiny = 0.85: explain how an isothermal vane can still be "
      "pushed, and what happens to the sign when the vane is cooler than the gas. Connect this to Q3b case C."),
    P("Model boundary and laboratory deliverables", H2),
    P("The model has independent molecular collisions, prescribed temperatures and reflection rules. It omits gas-gas "
      "collisions, vane edges, enclosure, heat balance and rotor motion. It is not a full DSMC model of our bulb, and "
      "its pressure difference is not a calibrated torque or rpm prediction. Connect this boundary to your Q4 reading. "
      "For the laboratory, upload original recordings, setup photos, settings and brief conditions/timing notes, "
      "plus assigned instrument recordings. No student video analysis, measured-speed plots or formal laboratory "
      "report are required. Pre-lab calculations and five figures remain required."),
    P("Final check", H2),
    P("One document; answers Q1-Q6 (with Q3a and Q3b); five readable figures with captions; Q2 three-row table; Q5 plan "
      "table; Q6b nine-row table; Q6d four-row table. Optional notebook sections are not graded. Running the notebook "
      "alone is not a submission."),
]

doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.65 * inch, rightMargin=0.65 * inch, topMargin=0.65 * inch,
                        bottomMargin=0.6 * inch, title="MIE 402 Pre-Lab 6 Radiometer", author="Ehsan Roohi")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(OUT)
