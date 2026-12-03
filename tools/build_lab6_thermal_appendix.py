"""Build the two station cards for the assigned Lab 6 thermal recordings."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'site' / 'docs' / 'MIE402_Lab6_Thermal_Appendix.pdf'
W, H = letter
LEFT = 47
WIDTH = W - 2 * LEFT
INK = colors.HexColor('#172732')
TEAL = colors.HexColor('#125c66')
LIGHT = colors.HexColor('#eaf4f5')
RULE = colors.HexColor('#c8d8d9')
MUTED = colors.HexColor('#435660')
REG, BOLD = 'Times-Roman', 'Times-Bold'
font_dir = Path('C:/Windows/Fonts')
if (font_dir / 'times.ttf').is_file() and (font_dir / 'timesbd.ttf').is_file():
    REG, BOLD = 'TNR', 'TNR-Bold'
    pdfmetrics.registerFont(TTFont(REG, str(font_dir / 'times.ttf')))
    pdfmetrics.registerFont(TTFont(BOLD, str(font_dir / 'timesbd.ttf')))
pdfmetrics.registerFontFamily(REG, normal=REG, bold=BOLD)

def para(text, size=11.8, leading=14.8, color=INK, bold=False):
    style = ParagraphStyle('p', fontName=BOLD if bold else REG, fontSize=size,
                           leading=leading, textColor=color, alignment=0)
    return Paragraph(text, style)

def put(c, obj, x, y, width):
    _, height = obj.wrap(width, 1000)
    obj.drawOn(c, x, y-height)
    return y-height

def start(c, page, title, intro):
    c.setFillColor(TEAL)
    c.setFont(BOLD, 11.5)
    c.drawString(LEFT, 749, 'MIE 402  |  LAB 6  |  THERMAL APPENDIX')
    c.setFont(REG, 11)
    c.drawRightString(W-LEFT, 749, f'Assigned groups  |  {page} / 2')
    c.setStrokeColor(TEAL)
    c.line(LEFT, 740, W-LEFT, 740)
    y = put(c, para(title, 23, 27, bold=True), LEFT, 730, WIDTH)-6
    return put(c, para(intro, 12.3, 15.2), LEFT, y, WIDTH)-13

def step(c, n, text, y):
    c.setFont(BOLD, 12.5)
    c.setFillColor(TEAL)
    c.drawString(LEFT, y-12, f'{n}.')
    return put(c, para(text), LEFT+21, y, WIDTH-21)-7

def schedule(c, rows, y):
    cells = [[para('Stopwatch', 11.2, 13.5, TEAL, True), para('Thermal photo', 11.2, 13.5, TEAL, True)]]
    cells += [[para(t, 11.7, 14, bold=True), para(action, 11.7, 14)] for t, action in rows]
    t = Table(cells, colWidths=[122, WIDTH-122], hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),LIGHT),
                           ('LINEBELOW',(0,0),(-1,-1),0.45,RULE),
                           ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                           ('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
                           ('TOPPADDING',(0,0),(-1,-1),3.2),('BOTTOMPADDING',(0,0),(-1,-1),3.2)]))
    return put(c,t,LEFT,y,WIDTH)-12

def end(c, y):
    if y < 34:
        raise ValueError(f'Text crosses the footer at {y:g} pt')
    c.setFont(REG, 10)
    c.setFillColor(MUTED)
    c.drawString(LEFT, 25, 'Prof. Ehsan Roohi  |  University of Massachusetts Amherst  |  Fall 2026')
    c.showPage()

def thermal_setup(dryer=False):
    loc = 'the side facing the nozzle' if dryer else 'the side facing the lamp'
    return (f'<b>Set the Fluke Ti401 PRO to °C.</b> From the side, aim the centre spot at a visible patch of outer glass at vane height toward {loc}. '
            'Keep the camera at the same angle and distance throughout. Check focus, keep the spot clear of glare and the glass edge. Keep the light path or air jet clear. Take a setup photo showing the target. '
            'Use the centre-spot reading for this patch.')

def file_note():
    return ('<b>Save before leaving.</b> Upload the original phone movie, thermal-camera files and setup photo to the Lab 6 location in Canvas. '
            'In the run notes, pair each thermal filename with the bulb ID and actual stopwatch time. If a shot is late or missed, record that.')

def main():
    c = Canvas(str(PDF), pagesize=letter)
    c.setTitle('Lab 6 Thermal Appendix | G2 lamp and O2 hair-dryer tests')
    c.setAuthor('MIE 402 | University of Massachusetts Amherst')
    y = start(c, 1, 'G2 spherical radiometer | Lamp test',
              'Use this page if assigned G2 and the lamp. Each group runs G2 once at its assigned setting. The two groups share the same G2, lamp and thermal camera in turn.')
    y = step(c, 1, '<b>Check the assignment.</b> The first group uses lamp setting 1 and the second uses setting 2, unless the instructor assigns the reverse order. Set the emitting face <b>2.5 cm from the nearest glass</b>. Keep lamp angle, room lighting and bulb position the same for both groups.', y)
    y = step(c, 2, '<b>Start with a cooled bulb.</b> Allow at least 10 min since heating. Start when the rotor is still and the glass is close to its initial room-temperature reading. Follow guide steps 2a-2c for lamp-OFF and lamp-ON lux at vane height. Photograph the meter with its unit and multiplier visible, then restore G2.', y)
    y = step(c, 3, thermal_setup(), y)
    y = step(c, 4, '<b>Assign one person to the phone, one to the lamp and stopwatch, and one to the Fluke.</b> Start the fixed phone (1080p, 60 fps, audio on) 5 s early. Say “G2” and the lamp setting. At <b>0:00</b> switch the lamp ON and start the stopwatch. At <b>3:00</b> say “light off” and switch it OFF. Film until <b>6:00</b>, even if the rotor pauses. Keep the stopwatch running.', y)
    y = step(c, 5, '<b>Take one thermal photo at each listed time.</b> At every shutter press, call out “G2, photo” and the actual stopwatch time so it is recorded in the phone movie.', y)
    y = schedule(c, [
        ('Before 0:00', 'Lamp OFF, phone recording. Take the cooled-glass baseline.'),
        ('2:55', 'Lamp ON, 5 seconds before switch-off.'),
        ('3:15 and 3:30', '15 and 30 seconds after switch-off.'),
        ('3:45, 3:55 and 4:05', '45, 55 and 65 seconds after switch-off.'),
        ('4:30', '90 seconds after switch-off.')],y)
    y = step(c, 6, file_note()+' Record lamp setting, both lux readings, measured gap and cooling time. Use the main guide for the other assigned bulb (B2 if assigned) at the same setting and gap.', y)
    end(c,y)
    y = start(c, 2, 'O2 tall radiometer | Hair-dryer test',
              'Use this page if assigned O2 and the hair dryer. Film O2 through both changes: from HOT to COOL while the fan is running, and from COOL to OFF.')
    y = step(c, 1, '<b>Keep the test lamp OFF.</b> Start with O2 still and cooled for at least 10 min since heating. Clamp the dryer at the instructor-set gap, aimed at one side of the glass at vane height. Measure nozzle outlet to nearest glass in cm. Keep the gap, aim and fan-speed setting fixed; the bulb must stay still. Keep hands clear of the air jet and hot glass.', y)
    y = step(c, 2, thermal_setup(True)+' Keep the nozzle outside the centre spot. Leave the room light on so the four vanes stay visible.', y)
    y = step(c, 3, '<b>Assign one person to the phone, one to the dryer and stopwatch, and one to the Fluke.</b> Frame the hub and vanes on the fixed phone (1080p, 60 fps, audio on). Start filming 5 s early and say “O2, dryer”. At <b>0:00</b> start the stopwatch, switch to HOT and say “hot on”.', y)
    y = step(c, 4, 'At <b>3:00</b> switch directly to <b>COOL</b> and say “cool on”. Leave the air flowing for 3 min. At <b>6:00</b> switch the dryer <b>OFF</b> and say “dryer off”. Keep filming until <b>7:00</b>, even if the rotor pauses. Keep the stopwatch running.', y)
    y = step(c, 5, '<b>Take one thermal photo at each listed time.</b> At every shutter press, call out “O2, photo” and the actual stopwatch time so it is recorded in the phone movie.', y)
    y = schedule(c, [
        ('Before 0:00', 'Dryer OFF, phone recording. Take the cooled-glass baseline.'),
        ('2:55', 'HOT, 5 seconds before switching to COOL.'),
        ('3:05 and 3:10', '5 and 10 seconds after COOL starts.'),
        ('3:20 and 3:30', '20 and 30 seconds after COOL starts.'),
        ('4:00', '60 seconds after COOL starts.'),
        ('6:30', '30 seconds after the dryer is switched OFF.')], y)
    y = step(c, 6, file_note()+' Record the dryer settings, nozzle gap, side heated and cooling time. Use guide step H3 for the other assigned bulb.', y)
    end(c,y)
    c.save()

if __name__ == '__main__':
    main()

