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
    c.drawRightString(W-LEFT, 749, f'Assigned groups  |  {page} / 4')
    c.setStrokeColor(TEAL)
    c.line(LEFT, 740, W-LEFT, 740)
    y = put(c, para(title, 23, 27, bold=True), LEFT, 730, WIDTH)-6
    return put(c, para(intro, 12.3, 15.2), LEFT, y, WIDTH)-13

def heading(c, text, y):
    c.setFont(BOLD, 12.5)
    c.setFillColor(TEAL)
    c.drawString(LEFT, y-12, text.upper())
    return y-19

def bullets(c, items, y):
    for text in items:
        c.setFont(BOLD, 12)
        c.setFillColor(TEAL)
        c.drawString(LEFT+3, y-12, '\u2022')
        y = put(c, para(text), LEFT+17, y, WIDTH-17)-3.5
    return y-7

def timeline(c, rows, y):
    cells = [[para('Stopwatch', 11.2, 13.5, TEAL, True), para('What to do', 11.2, 13.5, TEAL, True),
              para('Thermal photo', 11.2, 13.5, TEAL, True)]]
    cells += [[para(t, 11.7, 14, bold=True), para(a, 11.7, 14), para(ph, 11.7, 14, TEAL, True)] for t, a, ph in rows]
    t = Table(cells, colWidths=[92, WIDTH-92-96, 96], hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),LIGHT),
                           ('LINEBELOW',(0,0),(-1,-1),0.45,RULE),
                           ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                           ('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
                           ('TOPPADDING',(0,0),(-1,-1),3.4),('BOTTOMPADDING',(0,0),(-1,-1),3.4)]))
    return put(c,t,LEFT,y,WIDTH)-13

def end(c, y):
    if y < 34:
        raise ValueError(f'Text crosses the footer at {y:g} pt')
    c.setFont(REG, 10)
    c.setFillColor(MUTED)
    c.drawString(LEFT, 25, 'Prof. Ehsan Roohi  |  University of Massachusetts Amherst  |  Fall 2026')
    c.showPage()

CLOCK = ('<b>One clock for everything.</b> Stand a second phone showing a running stopwatch next to the bulb, '
         'inside the movie frame and readable. All times below are read from this stopwatch.')
STILL = ('<b>Start cold and still.</b> Wait at least 10 min after any heating. The rotor must be completely still '
         'before 0:00. If it is drifting, wait.')
PHONE = ('<b>Filming phone:</b> fixed on a stand, 1080p, 60 fps, audio on, hub and all four vanes in frame. '
         'Record without a break from before 0:00 to the end. The first 30 s after 0:00 matter most.')
ROLES = '<b>Three roles:</b> filming phone; {src} and stopwatch; thermal camera.'
PHOTO = ('<b>At each thermal photo</b> say the bulb ID and the stopwatch time aloud, for example "{b}, three fifteen".')

def fluke(side):
    return ('<b>Thermal camera</b> (Fluke Ti401 PRO, in \u00b0C): from the side, put the centre spot on the outer glass '
            f'at vane height, on the side facing the {side}. Keep the same spot, angle and distance for every photo. '
            'Avoid glare and the glass edge.')

def hand_in(extra):
    return ['Upload the original phone movie, all thermal files and one photo of the setup to Lab 6 in Canvas.',
            'In the run notes write: bulb ID, ' + extra + ', and the stopwatch time of each thermal photo. '
            'If a photo was late or missed, write that down.']

DRYER_ROWS = [
    ('Before 0:00', 'Dryer OFF, rotor still. Start filming 5 s early and say the bulb ID.', 'Baseline'),
    ('0:00', 'Start the stopwatch. Switch to <b>HOT</b> and say "hot on".', ''),
    ('2:55', 'Still HOT.', 'Yes'),
    ('3:00', 'Switch straight to <b>COOL</b> and say "cool on". Keep the air flowing.', ''),
    ('3:05, 3:10', '5 and 10 s after COOL.', 'Yes, each'),
    ('3:20, 3:30', '20 and 30 s after COOL.', 'Yes, each'),
    ('4:00', '60 s after COOL.', 'Yes'),
    ('6:00', 'Switch the dryer <b>OFF</b> and say "dryer off".', ''),
    ('6:30', '30 s after OFF.', 'Yes'),
    ('7:00', 'Stop filming, even if the rotor has stopped earlier.', '')]

def dryer_setup(c, y, bulb):
    return bullets(c, [
        'Test lamp OFF, room light on so the vanes are visible.',
        STILL, CLOCK,
        'Clamp the dryer at the gap set by the instructor, aimed at one side of the glass at vane height. '
        'Measure nozzle to nearest glass in cm. Do not move the dryer, the bulb or the fan-speed setting during the run. '
        'Keep hands away from the air jet and the hot glass.',
        fluke('nozzle') + ' Keep the nozzle out of the centre spot.',
        PHONE, ROLES.format(src='dryer'), PHOTO.format(b=bulb)], y)

def main():
    c = Canvas(str(PDF), pagesize=letter)
    c.setTitle('Lab 6 Thermal Appendix | G2 lamp, O2 hair-dryer, G2 hair-dryer and B3/G1 short-pulse tests')
    c.setAuthor('MIE 402 | University of Massachusetts Amherst')

    y = start(c, 1, 'G2 spherical radiometer | Lamp test',
              'For the two groups assigned G2 with the lamp. Each group runs G2 once: the first group at lamp setting 1, '
              'the second at setting 2, unless the instructor says otherwise.')
    y = heading(c, 'Set up', y)
    y = bullets(c, [
        'Lamp face <b>2.5 cm</b> from the nearest glass. Same lamp angle, bulb position and room lighting for both groups.',
        'Measure lux at vane height with the lamp OFF and ON (guide steps 2a-2c). Photograph the meter with its unit and '
        'multiplier visible. Then put G2 back.',
        STILL, CLOCK, fluke('lamp'), PHONE, ROLES.format(src='lamp'), PHOTO.format(b='G2')], y)
    y = heading(c, 'Run', y)
    y = timeline(c, [
        ('Before 0:00', 'Lamp OFF, rotor still. Start filming 5 s early and say "G2" and the lamp setting.', 'Baseline'),
        ('0:00', 'Start the stopwatch and switch the lamp <b>ON</b>.', ''),
        ('2:55', 'Lamp still ON.', 'Yes'),
        ('3:00', 'Say "light off" and switch the lamp <b>OFF</b>.', ''),
        ('3:15, 3:30', '15 and 30 s after OFF.', 'Yes, each'),
        ('3:45, 3:55, 4:05', '45, 55 and 65 s after OFF.', 'Yes, each'),
        ('4:30', '90 s after OFF.', 'Yes'),
        ('6:00', 'Stop filming, even if the rotor has stopped earlier.', '')], y)
    y = heading(c, 'Hand in', y)
    y = bullets(c, hand_in('lamp setting, both lux readings, measured gap, cooling time'), y)
    end(c, y)

    y = start(c, 2, 'O2 tall radiometer | Hair-dryer test',
              'For the group assigned O2 with the hair dryer. One continuous movie covers three stages: '
              'HOT air, COOL air, dryer OFF.')
    y = heading(c, 'Set up', y)
    y = dryer_setup(c, y, 'O2')
    y = heading(c, 'Run', y)
    y = timeline(c, DRYER_ROWS, y)
    y = heading(c, 'Hand in', y)
    y = bullets(c, hand_in('dryer heat and fan settings, nozzle gap, side heated, cooling time'), y)
    end(c, y)

    y = start(c, 3, 'G2 spherical radiometer | Hair-dryer test',
              'For the group the instructor assigns. This is the same G2 used in the lamp test, now heated through the glass '
              'by the dryer instead of the lamp. Run it after both G2 lamp runs are finished.')
    y = heading(c, 'Set up', y)
    y = bullets(c, [
        '<b>Before you start,</b> watch G2 under the lamp for a few seconds, or ask a G2 lamp group, and write down which way '
        'it turns with the lamp ON: black side leading or silver side leading. Then switch the lamp off and move it away.',
        '<b>Set up exactly as on page 2,</b> with G2 in place of O2: cold and still rotor, stopwatch phone in the movie frame, '
        'dryer clamped at the same gap, thermal spot on the glass facing the nozzle, three roles.',
        PHOTO.format(b='G2')], y)
    y = heading(c, 'Run', y)
    y = timeline(c, DRYER_ROWS, y)
    y = heading(c, 'Hand in', y)
    y = bullets(c, hand_in('dryer heat and fan settings, nozzle gap, side heated, cooling time, and the lamp-ON turning direction '
                           'you noted'), y)
    end(c, y)

    y = start(c, 4, 'B3 and G1 | Short-pulse coast-down test',
              'For the group assigned B3 and G1. Each bulb gets two lamp-off movies in the same setup: a short 20 s pulse '
              'and the usual 3 min run. Comparing how the rotor coasts to a stop separates pivot friction from heat left in the glass.')
    y = heading(c, 'Set up', y)
    y = bullets(c, [
        'Lamp at <b>setting 1</b>, face <b>18 cm</b> from the nearest glass, the same as the Dec 2 runs. Measure the gap. '
        'Mark the bulb position on the bench with tape so B3 and G1 sit in exactly the same place.',
        STILL, CLOCK,
        PHONE + ' Keep the glass rim and the base visible too, and do not touch the stand between runs.',
        'Order: <b>B3 short, G1 short, B3 long, G1 long.</b> Wait at least 10 min between runs on the same bulb.',
        '<b>Two roles:</b> filming phone; lamp and stopwatch. No thermal camera needed.'], y)
    y = heading(c, 'Run', y)
    y = timeline(c, [
        ('Before 0:00', 'Lamp OFF, rotor still. Start filming 5 s early; say the bulb ID and "short" or "long".', ''),
        ('0:00', 'Start the stopwatch and switch the lamp <b>ON</b>.', ''),
        ('0:20', '<b>Short run:</b> say "light off" and switch the lamp OFF.', ''),
        ('3:00', '<b>Long run:</b> say "light off" and switch the lamp OFF.', ''),
        ('Stop + 30 s', 'Keep filming until the rotor has been completely still for 30 s, then stop.', '')], y)
    y = heading(c, 'Hand in', y)
    y = bullets(c, ['Upload the four original phone movies and one photo of the setup to Lab 6 in Canvas.',
                    'In the run notes write for each movie: bulb ID, short or long, measured gap, cooling time, and the '
                    'stopwatch time of lamp ON, lamp OFF and when the rotor stopped.'], y)
    end(c, y)
    c.save()

if __name__ == '__main__':
    main()
