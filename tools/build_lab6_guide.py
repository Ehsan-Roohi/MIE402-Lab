"""Build the two-page Lab 6 recording handout and bench copy.

Run python tools/build_lab6_guide.py. The instructor analyzes the submitted
recordings. Students follow the common recording procedure.
"""
from pathlib import Path
import shutil

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
)
from reportlab.graphics.shapes import Drawing, Line, Circle, String
import lab6_figures as figures

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "site" / "docs"
FONT_DIR = Path("C:/Windows/Fonts")
for name, file in [("LabTimes", "times.ttf"), ("LabTimes-Bold", "timesbd.ttf"),
                   ("LabTimes-Italic", "timesi.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / file)))
pdfmetrics.registerFontFamily("LabTimes", normal="LabTimes", bold="LabTimes-Bold",
                             italic="LabTimes-Italic", boldItalic="LabTimes-Bold")

INK = colors.HexColor("#172b34")
RED = colors.HexColor("#881c1c")
TEAL = colors.HexColor("#216a70")
PALE = colors.HexColor("#f1f5f5")
BODY = ParagraphStyle("Body", fontName="LabTimes", fontSize=10.8, leading=13.3,
                      spaceAfter=5.5, textColor=INK)
TITLE = ParagraphStyle("Title", parent=BODY, fontName="LabTimes-Bold", fontSize=19,
                       leading=22, spaceAfter=8, textColor=RED)
HEAD = ParagraphStyle("Head", parent=BODY, fontName="LabTimes-Bold", fontSize=12.5,
                      leading=15, spaceBefore=7, spaceAfter=5)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=9.2, leading=11.2, spaceAfter=4)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=9.3, leading=11, spaceAfter=0)
STEP = ParagraphStyle("Step", parent=BODY, leftIndent=17, firstLineIndent=-17)

def paragraph(text, style=BODY):
    return Paragraph(text, style)

def step(number, text):
    return paragraph(f"<b>{number}.</b>  {text}", STEP)

def camera_figure():
    figure = figures.camera_side(width=500, height=150)
    for item in figure.contents:
        if isinstance(item, String):
            item.fontName = "LabTimes-Bold" if "Bold" in item.fontName else "LabTimes"
            if item.text.startswith("Figure 2."):
                item.text = "Camera position and the view to record"
            if "Lab6_Rotor_Speed.py" in item.text:
                item.text = "keep the full vane-tip path in the picture"
            if item.text == "a level side view cannot":
                item.text = "raise the phone to see"
            if item.text == "show the direction":
                item.text = "the direction of rotation"
    figure.scale(1.01, .82)
    figure.width = 505
    figure.height = 123
    return figure

def timeline():
    d = Drawing(505, 64)
    points = [(16, "Start phone", "-5 s"), (100, "Lamp ON", "0 s"),
              (290, "Lamp OFF", "120 s"), (488, "Finish*", "270 s")]
    d.add(Line(16, 28, 488, 28, strokeColor=TEAL, strokeWidth=2.4))
    for x, label, value in points:
        align = "start" if x == 16 else "end" if x == 488 else "middle"
        d.add(Circle(x, 28, 3.2, strokeColor=TEAL, fillColor=TEAL))
        d.add(String(x, 44, label, fontName="LabTimes-Bold", fontSize=10,
                     textAnchor=align, fillColor=INK))
        d.add(String(x, 10, value, fontName="LabTimes", fontSize=9.8,
                     textAnchor=align, fillColor=INK))
    return d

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
        paragraph("Lab 6 · Record the radiometer", TITLE),
        paragraph("<b>Your submission</b> is two original phone movies, one setup photo and the short run notes "
                  "on page 2. Staff will analyze the recordings. "
                  "The instructor directs the specialist turntable and tall-radiometer station."),
        paragraph("Set up once", HEAD),
        step(1, "Record your section, group and the bulb ID. Begin with the rotor stopped and the bulb cooled "
                "for at least 10 min since its previous lamp exposure."),
        step(2, "Use the lamp position and power set at your bench by the instructor. Keep the panel clear of "
                "the glass. Measure the gap from the lamp's emitting face to the nearest glass, in cm. "
                "Mark the bulb and lamp positions and take one setup photo."),
        step(3, "Secure your phone in its stand. Place the lens above the vanes, looking down so the hub and "
                "all four vanes are visible. Ask the instructor to adjust a stand that is too low. Clean the lens."),
        step(4, "Select normal <b>Video, 1080p, 60 fps</b>, with the flash off and audio on. Lock focus and "
                "exposure on the rotor. Check that vane edges remain visible with the test lamp both ON and OFF. "
                "Keep room lighting fixed. Keep the bright lamp panel outside the picture and the phone still."),
        camera_figure(),
        paragraph("Run 1 · Two minutes of light", HEAD),
        timeline(),
        step(5, "Start the phone at least 5 s before lamp ON. Say your group, bulb ID and 'Run 1'. "
                "Use a stopwatch for the lamp timing. Include its display in the picture if available."),
        step(6, "Switch the lamp ON, say <b>'light on'</b> at the switch, and start the stopwatch. "
                "Leave the lamp on for <b>120 s</b>."),
        step(7, "At 120 s, switch the lamp OFF and say <b>'light off'</b> at the switch. Keep the phone "
                "recording continuously for <b>150 s after OFF</b>, including any pause, recoil or reversal."),
        paragraph("* If motion continues, record to 180 s after OFF. Then finish "
                  "and note whether it is still moving. A brief pause can precede reversal. "
                  "One movie lasts about <b>4 min 35 s</b>, or up to <b>5 min 5 s</b>.", SMALL),
        PageBreak(),
        paragraph("Repeat, label and upload", TITLE),
        step(8, "With the lamp OFF, let the rotor stop and allow at least <b>10 min of cooling</b>. "
                "Record the actual waiting time."),
        step(9, "Repeat steps 5-7 as <b>Run 2</b>, using the same bulb, lamp power, gap and camera position. "
                "Staff will check repeatability."),
        paragraph("Record the conditions", HEAD),
        paragraph("Write the section, group, date and bulb ID at the top of one note or a photo of this page. "
                  "Complete one column per movie. Keep the spoken switch marks in the movie."),
    ]
    rows = [
        ["Condition", "Run 1", "Run 2"],
        ["Original movie filename", "", ""],
        ["Bulb ID", "", ""],
        ["Phone model / actual resolution and fps", "", ""],
        ["Lamp power setting / panel-to-glass gap (cm)", "", ""],
        ["Clock time at ON / OFF, if recorded", "", ""],
        ["Spoken ON and OFF marks present?", "", ""],
        ["Cooling wait before the run (min)", "", ""],
        ["After OFF: stopped / briefly rocked / reversed / still moving / unclear", "", ""],
    ]
    data = [[paragraph(text, CELL) for text in row] for row in rows]
    table = Table(data, colWidths=[245, 130, 130], rowHeights=[23, 27, 23, 27, 30, 30, 27, 27, 38])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALE),
        ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#a9b4b7")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [
        table,
        paragraph("Shared equipment · The instructor coordinates its use", HEAD),
        paragraph("<b>Lux meter.</b> When the meter reaches your bench, record ambient lux with the lamp OFF "
                  "and total lux with it ON. The sensor goes at the rotor's marked position, facing the lamp, "
                  "while the bulb is lifted away. Include any displayed multiplier, then return the bulb to its mark.", SMALL),
        paragraph("<b>Chronos.</b> The instructor checks the actual recording capacity at 1000 fps and saves one "
                  "short clip spanning lamp OFF when scheduled. Its rolling memory overwrites the earliest frames "
                  "when full. Keep the phone running while staff stops and saves the clip; staff records the capture "
                  "rate, resolution and switch timing.", SMALL),
        paragraph("<b>Temperature.</b> "
                  "Include any supplied readings with filename or time, units, and the location "
                  "measured by T1 and T2. Photograph the sensor locations.", SMALL),
        paragraph("Submit your recording folder", HEAD),
        step(10, "Put the two original MP4/MOV movies, setup photo and run note in one folder named "
                 "<b>section_group_bulb</b>. Include any shared-equipment files supplied by the instructor. "
                 "Keep the original resolution, frame rate and audio."),
        step(11, "Upload the folder to the <b>Lab 6 data location announced in Canvas</b>. Verify that each uploaded "
                 "movie opens and contains the rotor and both switch events. Keep your phone originals until the "
                 "upload is confirmed. Tell the instructor about a failed or unclear recording before leaving."),
    ]
    return story

def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    target = DOCS / "MIE402_Lab6_Radiometer_Instructions_Fall2026.pdf"
    doc = SimpleDocTemplate(str(target), pagesize=letter, leftMargin=43, rightMargin=43,
                            topMargin=42, bottomMargin=39, title="Lab 6 recording instructions",
                            author="Ehsan Roohi", pageCompression=1)
    doc.build(make_story(), onFirstPage=footer, onLaterPages=footer)
    shutil.copyfile(target, DOCS / "MIE402_Lab6_Bench_Checklist.pdf")
    print(target)

if __name__ == "__main__":
    main()
