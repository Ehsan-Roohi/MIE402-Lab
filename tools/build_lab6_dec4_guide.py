"""Build the December 4 radiometer station guide (same for the morning and afternoon sessions)."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

DOCS = Path(__file__).resolve().parents[1] / "site" / "docs"
for label, filename, fallback in (
    ("CourseTimes", "times.ttf", "Times-Roman"),
    ("CourseTimesBold", "timesbd.ttf", "Times-Bold"),
):
    font_path = Path("C:/Windows/Fonts") / filename
    if font_path.is_file():
        pdfmetrics.registerFont(TTFont(label, str(font_path)))
    else:
        pdfmetrics.registerFont(pdfmetrics.Font(label, fallback, "WinAnsiEncoding"))
pdfmetrics.registerFontFamily("CourseTimes", normal="CourseTimes", bold="CourseTimesBold")
ink, teal, gray = [colors.HexColor(v) for v in ("#182932", "#155761", "#42545c")]
rule, pale = [colors.HexColor(v) for v in ("#c3d4d6", "#eaf3f4")]
L, R = 43, 569
W = R-L
c = None
S = "morning"
def p(text, size=12.25, lead=15.3, bold=False, color=ink):
    return Paragraph(text, ParagraphStyle("course", fontName="CourseTimesBold" if bold else "CourseTimes",
                     fontSize=size, leading=lead, textColor=color, spaceAfter=0))
def put(obj, x, y, w):
    _, h = obj.wrap(w, 1000)
    obj.drawOn(c, x, y-h)
    return y-h
def text(s,x,y,w=W,**kw):
    return put(p(s,**kw),x,y,w)
def heading(s,y):
    return text(s,L,y,bold=True,color=teal,size=14.4,lead=18)-5
def step(n,s,y):
    text(str(n)+".",L,y,19,bold=True,color=teal)
    return text(s,L+24,y,W-24)-5
def table(headers,rows,widths,y):
    cells=[[p(h,11.3,13.3,True,teal) for h in headers]]
    cells += [[p(v,12.1,14.9,i==0) for i,v in enumerate(row)] for row in rows]
    box=Table(cells,colWidths=widths,hAlign="LEFT")
    box.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),pale),
                             ("LINEBELOW",(0,0),(-1,-1),.55,rule),
                             ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                             ("LEFTPADDING",(0,0),(-1,-1),7),("RIGHTPADDING",(0,0),(-1,-1),7),
                             ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    return put(box,L,y,W)
def start(title,page):
    c.setFillColor(teal);c.setFont("CourseTimesBold",11.5)
    c.drawString(L,750,"MIE 402   |   LAB 6   |   FRIDAY, DECEMBER 4   |   AM AND PM")
    c.setFont("CourseTimes",11.5);c.drawRightString(R,750,f"Station guide   |   {page} / 3")
    c.setStrokeColor(teal);c.setLineWidth(.8);c.line(L,740,R,740)
    return text(title,L,727,bold=True,size=24.7,lead=30)-8
def finish(y):
    assert y>43, f"Footer collision: {y}"
    c.setStrokeColor(rule);c.line(L,42,R,42)
    c.setFillColor(gray);c.setFont("CourseTimes",10.2)
    c.drawString(L,28,"Prof. Ehsan Roohi   |   University of Massachusetts Amherst   |   Fall 2026")
    c.showPage()


def build(session):
    global c, S
    S = session
    c = Canvas(str(DOCS / "MIE402_Lab6_Guide_Dec4.pdf"), pagesize=letter)
    c.setTitle("Lab 6 | December 4 station guide")
    c.setAuthor("MIE 402 | University of Massachusetts Amherst")
    y=start("Film the rotor before and after lamp-off",1)
    y=text(f"<b>Friday, both sessions:</b> Group 1 uses A1. Group 2 uses B2. Each group records two continuous phone movies of the same bulb. Use lamp setting <b>2 (High)</b>, with a <b>2.5 cm gap</b>. Run 1 uses 30 s of light. Run 2 uses 3 min. See page 2 for the A1 thermal photos, the B2 high-speed clip and other assigned stations.",L,y)-13
    y=heading("Set up each run",y)
    y=step(1,"Read the ID on the base. Start with a stationary rotor and at least <b>10 min of cooling</b> since the last heating of that bulb. Record the actual cooling time.",y)
    y=step(2,"Aim the lamp at vane height. Measure from the emitting face to the nearest glass. Photograph the ruler and setup. At each new bulb position or gap, use the LT40 at vane height facing the lamp. Photograph the lamp-OFF and lamp-ON readings, with the lx unit and multiplier visible. Restore the bulb to its mark.",y)
    y=step(3,"Fix the phone on a stand at <b>1080p, 60 fps</b> with audio on and flash off. Frame the hub and all four vanes, the base and a readable stopwatch. Keep room light steady for the whole run. Check focus with the test lamp off.",y)-4
    y=heading("Record one uninterrupted phone movie per run",y)
    y=table(["When","Action"],[
        ("5 s before ON","Start the phone. Say the station, bulb ID, gap and planned lamp-ON time."),
        ("0:00","Start the stopwatch and switch the lamp ON."),
        ("0:30 or 3:00","At the time for your run, switch the lamp OFF and say “light off.” Leave the stopwatch and camera running."),
        ("After lamp OFF","<b>Film for at least 3 full minutes after OFF</b>, even if the rotor pauses. Watch for the first stop and any subsequent motion in the opposite direction."),
        ("End of recording","After those 3 min, finish once the rotor has been still for 30 s. If it keeps moving, stop at <b>5 min after OFF</b>. Say whether it is moving when the movie ends.")
    ], [119,W-119], y)-9
    y=text("<b>Clock check.</b> If OFF was at 0:30, the earliest finish is 3:30. If OFF was at 3:00, the earliest finish is 6:00.",L,y)-11
    y=heading("Hand in",y)
    y=text("Upload the <b>two original phone movies</b> to Lab 6 in Canvas with the setup/lux photos and run notes. Group 1 adds the A1 thermal photos. Group 2 adds its B2 Chronos clip. In each row, give the filename, bulb ID, lamp setting, gap, cooling time and stopwatch times for ON, OFF, first stop, first backward motion and end. If you see no reversal, record how long you watched after OFF. Mark uncertain events “unclear.” Note any interruption or late switch.",L,y)
    finish(y)

    y=start("Station assignments",2)
    y=text("Use lamp setting <b>2</b>. Allow at least 10 min of cooling before reusing a bulb. The morning and afternoon sessions use the same stations, bulbs, gaps and timing, so every result is measured twice.",L,y)-15
    y=heading("Stations 1 and 2",y)
    y=table(["Group / station","Bulb","Run 1","Run 2"],[
        ("1","A1","2.5 cm · 30 s ON","2.5 cm · 3 min ON"),
        ("2","B2","2.5 cm · 30 s ON","2.5 cm · 3 min ON")],[114,65,173,174],y)-9
    y-=4
    y=heading("Station 1 only  |  Thermal photos of A1",y)
    y=text("Use the Fluke Ti401 PRO in °C. From the side, aim at the lamp-facing <b>outer glass</b> at vane height. Keep the same spot, angle and distance. Stay clear of the beam. Say the bulb ID and time of each photo.",L,y)-7
    y=table(["When to take the photo","30 s heating run","3 min heating run"],[
        ("Baseline","Before lamp ON","Before lamp ON"),
        ("5 s before OFF","0:25","2:55"),
        ("15, 30, 45 and 60 s after OFF","0:45, 1:00, 1:15, 1:30","3:15, 3:30, 3:45, 4:00")
    ],[205,158,163],y)-16
    y=heading("Station 2 only  |  One Chronos clip of B2 during Run 2",y)
    y=step(1,"<b>Before lamp ON:</b> Power up Chronos and set <b>250 fps</b>. With the test lamp <b>OFF</b> and room lights at the run setting, manually focus on a vane edge and set a fixed exposure. Check that the edge looks sharp and both faces are visible. Leave these settings fixed.",y)
    y=step(2,"<b>At 3:00:</b> One student switches the lamp OFF and calls “light off.” A second student presses <b>Record</b> on Chronos at that cue. At <b>4:30</b> (90 s after OFF), stop and save. If the buffer holds less, stop before it fills. Say the actual start/stop times aloud. Log fps and saved frame count. The phone keeps filming.",y)-6
    y=heading("Other stations, if assigned",y)
    y=table(["Station","Run 1","Run 2"],[
        ("3","A4 · 2.5 cm · 3 min ON","A4 · 10 cm · 3 min ON"),
        ("4","G2 · 2.5 cm · 3 min ON","G2 · 5 cm · 3 min ON"),
        ("5","G1 · 2.5 cm · 3 min ON","B3 · 2.5 cm · 3 min ON"),
        ("6","C3 · 2.5 cm · 3 min ON","O1 · 2.5 cm · 3 min ON"),
        ("7","O3 · 2.5 cm · 3 min ON","O2 · 2.5 cm · 3 min ON")
    ],[85,221,220],y)-12

    finish(y)
    y=start("Thermocouple group: radiometer glass",3)
    y=text("One group in each session (morning and afternoon) is the thermocouple group. Because taping and filming the meter take time, this group does <b>only one run</b>: its station bulb at lamp setting 2, 2.5 cm gap, <b>3 min ON</b>, then 5 min of filming after OFF. It skips its other station runs. The test measures how fast the radiometer glass cools after lamp OFF, using the Omega HH-52 (two K-type thermocouples).",L,y)-13
    y=heading("Before the run",y)
    y=step(1,"Tape <b>T1 on the lamp side</b> of the glass and <b>T2 on the far side</b>, both at vane height, with a small piece of aluminium tape. The tape must not sit in the beam between lamp and vanes, and must not touch the lamp.",y)
    y=step(2,"Photograph where T1 and T2 are attached and write it in the notes. A reading without its location cannot be used.",y)
    y=step(3,"<b>Set the HH-52 to show T1 alone, not T1−T2.</b> We need the actual glass temperatures. If the display shows a minus sign between T1 and T2, change the mode before you start.",y)
    y=step(4,"Before lamp ON, read T1 and T2 alone and say both values aloud (room-temperature baseline). Wait until T1 has been steady for 1 min and the rotor is still. Then start, as on page 1.",y)-4
    y=heading("During the run",y)
    y=step(1,"The <b>first phone</b> films the rotor exactly as on page 1.",y)
    y=step(2,"A <b>second phone</b> films the HH-52 display for the whole run, with a running stopwatch beside it in the same frame. Audio on. Say “light on” and “light off” aloud so the two movies can be matched.",y)
    y=step(3,"Display <b>T1</b> (not T1−T2) for the whole run. At 0:30, 1:00, 2:00 and 3:00 after OFF, switch to T2 for 5 s, say the value aloud, then return to T1. Keep filming both phones until <b>5 min after OFF</b>.",y)
    y=step(4,"Remove the tape gently after the run.",y)-4
    y=heading("Hand in",y)
    y=text("All meter and rotor movies, the photo of the thermocouple positions, and in the notes: bulb ID, T1 and T2 locations, meter mode, and the stopwatch times of lamp ON and OFF.",L,y)
    finish(y)
    c.save()


build("both")
