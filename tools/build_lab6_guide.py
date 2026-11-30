"""Build the current two-page Lab 6 recording instructions and bench copy."""
from pathlib import Path
import shutil

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak, Table, TableStyle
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


def paragraph(text, style=BODY):
    return Paragraph(text, style)


def step(number, text):
    return paragraph(f"<b>{number}.</b>  {text}", STEP)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("LabTimes", 8.7)
    canvas.setFillColor(INK)
    canvas.drawString(43, 768, "MIE 402  |  Lab 6  |  Recording instructions  |  November 30, 2026")
    canvas.drawRightString(569, 768, str(doc.page))
    canvas.drawString(43, 25, "Prof. Ehsan Roohi  |  University of Massachusetts Amherst")
    canvas.restoreState()


def make_story():
    story = [
        paragraph("Lab 6 - Record two lamp tests", TITLE),
        paragraph("Record and upload two original phone movies, a setup photo and brief notes. "
                  "Staff will analyze the recordings; no code, plots or formal report are required. "
                  "The instructor directs specialist stations separately."),
        paragraph("Set up once", HEAD),
        step(1, "Record your section, group and bulb ID. Start with the rotor stopped and at least "
                "<b>10 min of cooling</b> since the previous lamp exposure."),
        step(2, "Keep the lamp <b>close to the bulb</b> at the instructor-set gap and power, clear of the glass. "
                "Measure the gap from the emitting face to the nearest glass, in cm. Mark both positions. "
                "Keep the lamp and bulb at these marks for both runs."),
        step(3, "Clean the phone's <b>back-camera lens</b> and secure the phone in its stand. View the hub and "
                "all four vanes from slightly above. Adjust only the phone position, angle or framing to reduce "
                "glare and exclude the bright panel from the picture. Do not move the lamp or bulb apart, "
                "or block the light."),
        step(4, "Select normal <b>Video, 1080p, 60 fps</b>; turn Auto FPS off if available. Keep flash off "
                "and audio on. Lock focus and exposure on the rotor. Check that vane edges are visible with "
                "the lamp ON and OFF. Keep room lighting fixed. Take a setup photo and a screenshot of the "
                "capture settings. Coordinate any Chronos recording with staff before starting (page 2)."),
        paragraph("Run 1 - One continuous phone movie", HEAD),
        step(5, "Start the phone <b>5 s before lamp ON</b>. Say your section, group, bulb ID and 'Run 1'. "
                "Keep the phone fixed throughout the movie."),
        step(6, "Switch the lamp ON, say <b>'light on'</b> at the switch and start a stopwatch. "
                "Leave the lamp on for <b>120 s</b>."),
        step(7, "At 120 s, switch the lamp OFF and say <b>'light off'</b>. Record continuously for the full "
                "<b>180 s after OFF, even if the rotor stops</b>. A pause can precede reversal. "
                "Finish after 180 s and note if it is still moving. Each movie lasts about <b>5 min 5 s</b>."),
        paragraph("Run 2 - Repeat the same test", HEAD),
        step(8, "Keep the lamp OFF until the rotor stops and at least <b>10 min</b> have passed. "
                "Note the actual cooling time. Repeat steps 5-7 as 'Run 2', using the same bulb, lamp gap, "
                "power and phone settings and position."),
        PageBreak(),
        paragraph("Chronos, notes and submission", TITLE),
        paragraph("Chronos - Staff coordinates one scheduled run", HEAD),
        paragraph("Staff verifies <b>1000 fps</b>, the actual buffer capacity, and suitable focus and exposure. "
                  "Keep room lighting, lamp gap and lamp power unchanged. The buffer overwrites its earliest "
                  "frames when full."),
        paragraph("If the verified buffer holds at least <b>20 s of real motion</b>, staff records from "
                  "<b>10 s before lamp OFF to 10 s after OFF</b>. Otherwise, staff specifies and records a "
                  "shorter window spanning OFF. <b>The phone continues recording during Chronos stopping "
                  "and saving.</b> Chronos supplements the continuous phone movie."),
        paragraph("Keep the original Chronos file or frames. Staff records capture fps, resolution, frame count "
                  "and the lamp-OFF frame or synchronized clock time. Use the <b>capture rate</b>, not playback "
                  "speed: at 1000 fps, 1000 captured frames represent 1 s of real motion."),
        paragraph("Brief recording notes", HEAD),
        paragraph("Put section, group, date and bulb ID at the top. Complete one column per run; "
                  "keep the spoken ON/OFF announcements in each movie."),
    ]
    rows = [
        ["Condition", "Run 1", "Run 2"],
        ["Original phone movie filename", "", ""],
        ["Phone capture fps / resolution", "", ""],
        ["Lamp power setting / gap (cm)", "", ""],
        ["ON/OFF announcements present? Clock times, if recorded", "", ""],
        ["Actual cooling time before run (min)", "", ""],
        ["Still moving after 180 s OFF? Other recording issue?", "", ""],
        ["Chronos filename, if recorded; staff adds capture fps, resolution, frame count and OFF frame/time", "", ""],
    ]
    table = Table([[paragraph(value, CELL) for value in row] for row in rows],
                  colWidths=[245, 130, 130], rowHeights=[24, 27, 27, 27, 32, 27, 32, 46])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALE),
        ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#a9b4b7")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [
        table,
        paragraph("Save and upload", HEAD),
        step(9, "Before leaving, check the beginning, lamp-OFF moment and end of both phone movies. "
                "Report any failed or unclear recording to the instructor."),
        step(10, "Upload both original phone movies, the setup photo, settings screenshot and brief notes to "
                 "the <b>Lab 6 data location announced in Canvas</b>. Include original Chronos recordings when "
                 "provided; staff may append shared-equipment files. Keep the original resolution, frame rate "
                 "and audio. Verify that uploaded files open, and keep the phone originals until upload is confirmed."),
    ]
    return story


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
