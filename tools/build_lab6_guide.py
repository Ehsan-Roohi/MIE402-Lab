"""Build the current two-page Lab 6 recording instructions and bench copy."""
from pathlib import Path
import shutil

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "site" / "docs"
FONT_DIR = Path("C:/Windows/Fonts")
for name, filename in [("LabTimes", "times.ttf"), ("LabTimes-Bold", "timesbd.ttf"),
                       ("LabTimes-Italic", "timesi.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily("LabTimes", normal="LabTimes", bold="LabTimes-Bold",
                             italic="LabTimes-Italic", boldItalic="LabTimes-Bold")

INK = colors.HexColor("#172b34")
RED = colors.HexColor("#881c1c")
PALE = colors.HexColor("#f1f5f5")
BODY = ParagraphStyle("Body", fontName="LabTimes", fontSize=11.5, leading=14.2,
                      spaceAfter=7, textColor=INK)
TITLE = ParagraphStyle("Title", parent=BODY, fontName="LabTimes-Bold", fontSize=19,
                       leading=22, spaceAfter=10, textColor=RED)
HEAD = ParagraphStyle("Head", parent=BODY, fontName="LabTimes-Bold", fontSize=13,
                      leading=16, spaceBefore=9, spaceAfter=6)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=10.2, leading=12.1, spaceAfter=0)
STEP = ParagraphStyle("Step", parent=BODY, leftIndent=19, firstLineIndent=-19)
STEP2 = ParagraphStyle("Step2", parent=STEP, fontSize=10.6, leading=12.6, spaceAfter=4)
LUXSTEP = ParagraphStyle("LuxStep", parent=STEP, fontSize=10.6, leading=12.8, spaceAfter=6,
                         textColor=colors.HexColor("#125a9c"), backColor=colors.HexColor("#e8f3ff"), borderPadding=4)
HEAD2 = ParagraphStyle("Head2", parent=HEAD, fontSize=12, leading=14, spaceBefore=5, spaceAfter=3)


def paragraph(text, style=BODY):
    return Paragraph(text, style)


def step(number, text, style=STEP):
    return paragraph(f"<b>{number}.</b>  {text}", style)


def step2(number, text):
    return step(number, text, STEP2)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("LabTimes", 8.7)
    canvas.setFillColor(INK)
    canvas.drawString(43, 768, "MIE 402  |  Lab 6  |  Recording instructions  |  December 1, 2026")
    canvas.drawRightString(569, 768, str(doc.page))
    canvas.drawString(43, 25, "Prof. Ehsan Roohi  |  University of Massachusetts Amherst")
    canvas.restoreState()


def make_story():
    return [
        paragraph("Lab 6 - Compare two radiometers", TITLE),
        paragraph("Record two lamp tests using <b>two different bulbs</b>. Upload original movies, setup photos "
                  "and brief notes. Staff performs the analysis; no code, plots or formal report are required."),
        paragraph("Set up Run 1", HEAD),
        step(1, "Record your section, group, date and first bulb ID. Its rotor must be stopped, with at least "
                "<b>10 min of cooling</b> since previous heating. Note the actual cooling time."),
        step(2, "Use the instructor-set lamp power and close gap, keeping the panel clear of the glass. "
                "Measure from the lamp's emitting face to the nearest glass, in cm. Keep this gap and power "
                "fixed throughout the run."),
        step("2a", "<b>LT40 lux meter - before each lamp run; skip for hair-dryer tests.</b> With the sensor capped, "
                   "hold Power to turn on; briefly press CAL/ZERO. When CAL clears, remove the cap and select LUX. "
                   "Use live readings: HOLD/MAX/AVG/MIN off.", LUXSTEP),
        step("2b", "Mark the bulb position and vane height, then move the bulb aside. Put the white sensor dome "
                   "at the rotor-centre position and height, facing the lamp. Keep the lamp fixed; do not shade the sensor.", LUXSTEP),
        step("2c", "Record stable <b>lamp-OFF and lamp-ON lux</b> at the planned power; photograph both displays. "
                   "Apply any x10/x100 multiplier. Switch the lamp OFF, remove the meter and restore the bulb and gap. "
                   "This is an external reference, not light measured inside the bulb.", LUXSTEP),
        step(3, "Clean the phone's <b>back-camera lens</b> and secure it in a stand. View the hub and all four "
                "vanes from slightly above. Adjust only the phone position, angle or framing to reduce glare "
                "and exclude the bright panel. Do not change the lamp gap or power, or block the light."),
        step(4, "Select normal <b>Video, 1080p, 60 fps</b>; turn Auto FPS off if available. Keep flash off and "
                "audio on. Lock focus and exposure; check vane edges are visible with the lamp ON and OFF. "
                "Keep room lighting fixed. Take a setup photo and settings screenshot. Set up "
                "Chronos before starting (page 2)."),
        paragraph("Run 1 - Three minutes ON, three minutes OFF", HEAD),
        step(5, "Start the phone <b>5 s before lamp ON</b>. Say your section, group, bulb ID and 'Run 1'. "
                "Keep the phone fixed and recording continuously."),
        step(6, "Switch the lamp ON, say <b>'light on'</b> and start a stopwatch. Leave it on for "
                "<b>180 s (3 min)</b>. Chronos stops at 120 s if used; <b>the lamp stays ON until 180 s</b>."),
        step(7, "At 180 s, switch the lamp OFF and say <b>'light off'</b>. Record for the full "
                "<b>180 s after OFF, even if the rotor stops</b>. A pause can precede reversal. "
                "Then finish and note if it is still moving. Each phone movie lasts about <b>6 min 5 s</b>."),
        paragraph("Run 2 - Use a different bulb", HEAD),
        step(8, "Replace the first bulb with a <b>different assigned bulb</b>, stopped and cooled for at least "
                "10 min since its previous heating. Record its ID and actual cooling time. Use the <b>same "
                "lamp power and measured panel-to-glass gap</b>; remeasure for the new bulb. <font color='#125a9c' backColor='#e8f3ff'>Repeat lux steps 2a-2c.</font> Reframe and "
                "refocus the phone if needed, take a new setup photo, then repeat steps 5-7 as 'Run 2'."),
        paragraph("Brief notes - One entry per run", HEAD),
        paragraph("Record the original filename, bulb ID, actual phone fps/resolution, lamp power, gap (cm), "
                  "cooling time (min), spoken ON/OFF marks or clock times, and any interrupted recording "
                  "or motion still present at the end. <font color='#125a9c' backColor='#e8f3ff'>Include OFF/ON lux "
                  "and meter photos for each lamp run.</font>"),
        PageBreak(),
        paragraph("Shared equipment and submission", TITLE),
        paragraph("Chronos - 250 fps", HEAD2),
        step2("C1", "Set the capture rate to <b>250 fps</b>. Check the actual real-time buffer capacity before starting. "
                   "Adjust camera focus/exposure while keeping room light, lamp gap and power unchanged."),
        step2("C2", "Start Chronos at lamp ON to record the initial motion. Use the stopwatch to <b>press "
                   "Stop at 120 s</b>; do not power off the camera. If the verified buffer is shorter, stop "
                   "before it fills and record the actual duration. <b>Do not wait for lamp OFF at 180 s.</b> "
                   "The phone continues during saving and records the later lamp-OFF interval and any reversal."),
        step2("C3", "Say 'Chronos start' and 'Chronos stop' aloud in the phone movie. Keep original files/frames "
                   "and record capture fps, resolution, frame count and start/end stopwatch times. At 250 fps, "
                   "250 captured frames represent 1 s of real motion; playback speed is not the capture rate."),
        paragraph("Turntable - Instructor-selected group only", HEAD2),
        step2("G1", "Keep the test lamp OFF and room light fixed. The instructor secures the assigned bulb's "
                   "base centrally with putty/tape and locks the tonearm. Put the phone on a separate fixed "
                   "stand showing the rotor and stopwatch."),
        step2("G2", "Record <b>10 s at rest</b>, then run the platter at <b>45 rpm for 60 s</b>. "
                   "Use the assigned bulb for both turntable tests."),
        step2("G3", "Switch OFF. With the instructor, stop the platter by its <b>rim, not the glass</b>. "
                   "Mark the actual platter-stop time aloud. Film for the full <b>180 s after that stop</b>, "
                   "even if the vanes stop. Note if they are still moving at the end. Save the original "
                   "movie and condition notes."),
        step2("G4", "Wait until the vanes stop. Repeat G2-G3 at <b>33 1/3 rpm</b> with the same bulb. "
                   "Save a separate movie; label the two files with their speed settings."),
        paragraph("Thermocouples - Instructor-selected group only", HEAD2),
        step2("T1", "Use instructor-prepared witness samples and connections. Check live individual T1 and T2 "
                   "readings in degrees C (HOLD off). Photograph and label which "
                   "sample and surface each channel, <b>T1 and T2</b>, measures. These are witness-sample "
                   "readings, not the two faces of a vane inside the sealed bulb."),
        step2("T2", "During the same <b>3 min ON / 3 min OFF</b> lamp test, use a second phone to record "
                   "both meter channels and the stopwatch. Say ON/OFF at the switches and keep the probes "
                   "fixed. Submit the original meter movie and the channel-to-surface photo."),
        paragraph("Hair dryer - Instructor-selected group only (replaces the lamp in Runs 1 and 2)", HEAD2),
        step2("H1", "Keep the lamp OFF. Set up the bulb and phone as in steps 1-4. Fix the dryer in a clamp at the "
                   "instructor-set distance, aimed at <b>one side of the glass at vane height</b>, not at the base. "
                   "Measure the nozzle-to-glass gap (cm) and keep the dryer, setting and gap fixed."),
        step2("H2", "Start the phone 5 s early and say 'Dryer Run 1'. Switch to <b>HOT for 180 s</b> (say 'hot on'), "
                   "then switch directly to <b>COOL for 180 s</b> (say 'cool on'), then OFF (say 'off') and film "
                   "<b>60 s more</b>. Note if the rotor reverses and when."),
        step2("H3", "The air must not move or shake the bulb; keep hands out of the airflow and do not touch hot glass. "
                   "Repeat H2 as 'Dryer Run 2' with a different cooled bulb, same gap and side. "
                   "In the notes, add dryer model, HOT/COOL settings, gap and which side was blown."),
        paragraph("Save and upload - All groups", HEAD2),
        step2(9, "Before leaving, check the beginning, lamp-OFF moment and end of both phone movies. "
                "Report any failed or unclear recording to the instructor."),
        step2(10, "Upload the two original lamp-test movies, both setup photos, settings screenshot and notes "
                 "to the <b>Lab 6 data location announced in Canvas</b>. Include any assigned Chronos, "
                 "turntable, thermocouple or hair-dryer files and their conditions. Preserve resolution, frame rate "
                 "and audio. Verify uploads open; keep phone originals until confirmed."),
    ]


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    target = DOCS / "MIE402_Lab6_Radiometer_Instructions_Fall2026.pdf"
    doc = SimpleDocTemplate(str(target), pagesize=letter, leftMargin=43, rightMargin=43,
                            topMargin=42, bottomMargin=39, title="Lab 6 recording instructions",
                            author="Ehsan Roohi", pageCompression=1)
    doc.build(make_story(), onFirstPage=footer, onLaterPages=footer)
    pages = len(PdfReader(target).pages)
    if pages != 2:
        raise RuntimeError(f"Expected 2 pages, built {pages}; adjust layout before delivery")
    shutil.copyfile(target, DOCS / "MIE402_Lab6_Bench_Checklist.pdf")
    print(f"{target} | {pages} pages")


if __name__ == "__main__":
    main()
