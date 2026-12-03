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
    canvas.drawString(43, 768, "MIE 402  |  Lab 6  |  Recording instructions  |  December 3, 2026")
    canvas.drawRightString(569, 768, str(doc.page))
    canvas.drawString(43, 25, "Prof. Ehsan Roohi  |  University of Massachusetts Amherst")
    canvas.restoreState()


def make_story():
    return [
        paragraph("Lab 6 - Compare two radiometers", TITLE),
        paragraph("Record two runs using <b>two different bulbs</b>. The assigned dryer group follows H1-H3 on page 2. Upload movies, setup photos "
                  "and brief notes. Staff performs the analysis; no code, plots or formal report are required."),
        paragraph("Set up Run 1", HEAD),
        step(1, "Record your section, group, date and first bulb ID. Its rotor must be <b>completely still</b> (if it drifts, wait), with at least "
                "<b>10 min of cooling</b> since previous heating. Note the actual cooling time."),
        step(2, "Set the lamp to <b>High (setting 2)</b> and the gap to <b>7.5 cm</b> from the emitting face to the nearest glass, "
                "unless the thermal appendix assigns otherwise. Measure and record the actual gap. "
                "Keep the lamp clear of the glass."),
        step("2a", "<b>LT40 lux meter - before each lamp run; skip for hair-dryer tests.</b> With the sensor capped, "
                   "hold Power to turn on; briefly press CAL/ZERO. When CAL clears, remove the cap and select LUX. "
                   "Use live readings: HOLD/MAX/AVG/MIN off.", LUXSTEP),
        step("2b", "Mark the bulb position and vane height, then move the bulb aside. Put the white sensor dome "
                   "at the rotor-centre position and height, facing the lamp. Keep the lamp fixed; do not shade the sensor.", LUXSTEP),
        step("2c", "Record stable <b>lamp-OFF and lamp-ON lux</b> at the planned power; photograph both displays. "
                   "Apply any x10/x100 multiplier. Switch the lamp OFF, remove the meter and restore the bulb and gap. "
                   "This is an external reference, not light measured inside the bulb.", LUXSTEP),
        step(3, "Clean the phone's back lens and secure the phone in its stand. Frame the hub and all four vanes "
                "from slightly above. Reduce glare by moving the phone. Keep the lamp and bulb fixed."),
        step(4, "Select <b>1080p, 60 fps</b>, audio on, flash off and Auto FPS off if available. Lock focus and exposure. "
                "<b>With the lamp OFF, check that you can see the vane edges in room light.</b> Also check with the "
                "lamp ON. Keep room lighting fixed. Take a setup photo and settings screenshot. Prepare Chronos (page 2)."),
        paragraph("Run 1 - Three minutes ON, three minutes OFF", HEAD),
        step(5, "Start the phone <b>5 s before lamp ON</b>; <b>do not cut the first 30 s</b>. If you have a spare phone, put a running "
                "stopwatch inside the movie frame. Say your section, group, bulb ID and run number. "
                "One teammate reads the phone's elapsed recording time (mm:ss) and writes it down at each switch."),
        step(6, "Switch the lamp ON, say <b>'lamp on'</b> and start the stopwatch. Keep the lamp on for <b>3 min</b>. "
                "Stop Chronos at 2 min as described on page 2. Keep the phone recording."),
        step(7, "At 3 min, switch the lamp OFF and say <b>'lamp off'</b>. "
                "<span backColor='#fff0bc'><b>Keep filming for 3 full minutes after lamp OFF, even if the rotor pauses.</b></span> "
                "It may then reverse or stay stopped. Keep the phone, bulb and room lighting fixed. At the end, "
                "say whether the rotor is moving and enter this in the notes."),
        paragraph("Run 2 - Use a different bulb", HEAD),
        step(8, "Replace the first bulb with a <b>different assigned bulb</b>, stopped and cooled for at least "
                "10 min since its previous heating. Record its ID and actual cooling time. Use the <b>same "
                "lamp power and measured panel-to-glass gap</b>; remeasure for the new bulb. <font color='#125a9c' backColor='#e8f3ff'>Repeat lux steps 2a-2c.</font> Reframe and "
                "refocus the phone if needed, take a new setup photo, then repeat steps 5-7 as 'Run 2'."),
        paragraph("Brief notes - One entry per run", HEAD),
        paragraph("Enter the original phone filename, bulb ID, phone fps/resolution, lamp power, gap (cm), cooling "
                  "time (min), actual switch times (mm:ss from video start), and any recording issue. "
                  "<font color='#125a9c' backColor='#e8f3ff'>Include OFF/ON lux and meter photos for each lamp run.</font>"),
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
        step2("H1", "Start with a stopped bulb cooled for at least 10 min. Keep the lamp OFF. Secure the phone at "
                   "<b>1080p, 60 fps, audio on</b> with all four vanes visible in room light. Clamp the dryer at the "
                   "assigned gap, aimed at one side of the bulb at vane height. <b>Measure from the nozzle opening to "
                   "the nearest glass in cm.</b> Record the gap and keep the gap, aim and fan speed fixed."),
        step2("H2", "Start the phone 5 s early. Say the bulb ID and run number. Apply <b>HOT for 180 s</b>, switch "
                   "directly to <b>COOL for 180 s</b>, then turn the dryer <b>OFF and film for 60 s more</b>. "
                   "<span backColor='#fff0bc'><b>At each switch, say 'hot', 'cool' or 'dryer off'. A teammate writes "
                   "the phone time (mm:ss) for each.</b></span> Keep recording through any pause."),
        step2("H3", "The bulb must stay still in the airflow. Keep hands clear of the jet and hot glass. Repeat "
                   "with a different stopped bulb cooled for at least 10 min, using the same gap and side. "
                   "Record dryer model, settings, side exposed and any reversal you see, with its phone time."),
        paragraph("Save and upload - All groups", HEAD2),
        step2(9, "Play back part of each original phone movie <b>with sound</b>. Check the bulb ID, switch marks and "
                "final frames against your notes. If audio is missing, flag it and submit the written switch times."),
        step2(10, "Upload both original <b>phone movies</b> for your assigned tests, setup photos, settings screenshot "
                 "and notes to the <b>Lab 6 data location announced in Canvas</b>. Include assigned instrument files. "
                 "Keep the original resolution, frame rate and audio. Open the uploads before leaving and keep the phone originals until confirmed."),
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
