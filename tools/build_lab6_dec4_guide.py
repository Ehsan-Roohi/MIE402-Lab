"""Build the two-page station guide for the December 4 Lab 6 sessions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_lab6_thermal_appendix import (BOLD, LEFT, LIGHT, REG, RULE, TEAL, W, WIDTH,
                                         bullets, end, heading, para, put)
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'site' / 'docs' / 'MIE402_Lab6_Guide_Dec4.pdf'


def start(c, page, title, intro):
    c.setFillColor(TEAL)
    c.setFont(BOLD, 11.5)
    c.drawString(LEFT, 749, 'MIE 402  |  LAB 6  |  DECEMBER 4 STATION GUIDE')
    c.setFont(REG, 11)
    c.drawRightString(W-LEFT, 749, f'All groups, December 4  |  {page} / 2')
    c.setStrokeColor(TEAL)
    c.line(LEFT, 740, W-LEFT, 740)
    y = put(c, para(title, 23, 27, bold=True), LEFT, 730, WIDTH)-6
    return put(c, para(intro, 12.3, 15.2), LEFT, y, WIDTH)-13


def table(c, header, rows, widths, y, size=11.4):
    cells = [[para(h, size-0.3, size+2.2, TEAL, True) for h in header]]
    cells += [[para(v, size, size+2.6, bold=(i == 0)) for i, v in enumerate(r)] for r in rows]
    t = Table(cells, colWidths=widths, hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), LIGHT),
                           ('LINEBELOW', (0, 0), (-1, -1), 0.45, RULE),
                           ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                           ('TOPPADDING', (0, 0), (-1, -1), 3.4), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.4)]))
    return put(c, t, LEFT, y, WIDTH)-13


def main():
    c = Canvas(str(PDF), pagesize=letter)
    c.setTitle('Lab 6 | December 4 station guide')
    c.setAuthor('MIE 402 | University of Massachusetts Amherst')

    y = start(c, 1, 'Lamp-off runs at a fixed close gap',
              'Every station runs the same reference test: lamp <b>setting 2 (High)</b>, <b>2.5 cm</b> gap, <b>3 min</b> ON, '
              'then film the rotor until it stops. Your station card on page 2 names your bulb(s) and your second run. '
              'Morning and afternoon groups do the same stations, so every result is measured twice.')
    y = heading(c, 'Set up (each run)', y)
    y = bullets(c, [
        '<b>Gap:</b> 2.5 cm from the lamp face to the nearest glass, at vane height, unless your card says otherwise. '
        'Measure it with a ruler and photograph the ruler in place. The lamp must not touch the glass.',
        '<b>Lamp setting:</b> write the number (1 or 2) in the notes. Do not write only "high".',
        '<b>Start cold and still:</b> wait at least <b>10 min</b> after any heating of that bulb. The rotor must be completely '
        'still before 0:00. If it drifts, wait.',
        '<b>Filming phone:</b> on a stand, <b>60 fps</b> (not 30), 1080p, audio on, hub and all four vanes in frame, '
        'glass rim and base visible. Do not touch the stand during a run.',
        '<b>Clock:</b> a second phone with a running stopwatch inside the movie frame and readable.',
        '<b>Lux:</b> once per station at the 2.5 cm gap, lamp OFF and ON at vane height (main instructions step 2). '
        'Photograph the meter with its unit and multiplier.',
        'Chronos is <b>not needed</b> for these runs. The slow motion after lamp-off is read from the phone movie.'], y)
    y = heading(c, 'Run', y)
    y = table(c, ['Stopwatch', 'What to do'], [
        ('Before 0:00', 'Lamp OFF, rotor still. Start filming 5 s early. Say the station, bulb ID, gap and run '
                        '("station 1, A1, 2.5 cm, 30 seconds").'),
        ('0:00', 'Start the stopwatch and switch the lamp <b>ON</b>.'),
        ('0:30 or 3:00', 'Switch the lamp <b>OFF</b> at the time your card gives. Say "light off".'),
        ('After OFF', 'Keep filming. Many bulbs slow down, stop and turn the <b>other way</b>. Do not stop early.'),
        ('End', 'Stop filming when the rotor has been completely still for 30 s, or <b>5 min after OFF</b>, '
                'whichever comes first.')], [100, WIDTH-100], y)
    y = heading(c, 'Hand in', y)
    y = bullets(c, [
        'Upload every original phone movie, the setup and ruler photos, the lux photos and any thermal files to Lab 6 in Canvas.',
        'In the run notes write for each movie: station, bulb ID, run (30 s or 3 min), lamp setting number, measured gap, '
        'cooling time, and the stopwatch times of lamp ON, lamp OFF, the moment the rotor first stops, and the end of filming.',
        'Then do the turntable test from the main instructions as usual.'], y)
    end(c, y)

    y = start(c, 2, 'Station cards',
              'All runs use lamp setting 2. The 2.5 cm, 3 min run is the reference test at every station; stations 1 and 2 do '
              'their 30 s run first. Wait at least 10 min between two runs on the same bulb. A different bulb can start as soon '
              'as it is set up and still. If a session has only six groups, station 7 stays empty.')
    y = table(c, ['Station', 'Bulb', 'Run 1', 'Run 2', 'Why'], [
        ('1', 'A1', '2.5 cm, lamp ON <b>30 s</b>', '2.5 cm, lamp ON 3 min', 'Does a short heating still give a reversal?'),
        ('2', 'B2', '2.5 cm, lamp ON <b>30 s</b>', '2.5 cm, lamp ON 3 min', 'Same question, second bulb'),
        ('3', 'A4', '2.5 cm, lamp ON 3 min', '<b>10 cm</b>, lamp ON 3 min', 'Gap at which the reversal disappears'),
        ('4', 'G2', '2.5 cm, lamp ON 3 min', '<b>5 cm</b>, lamp ON 3 min', 'Gap at which the reversal disappears'),
        ('5', 'G1, then B3', 'G1: 2.5 cm, lamp ON 3 min', 'B3: 2.5 cm, lamp ON 3 min', 'Do these bulbs reverse with strong heating?'),
        ('6', 'C3, then O1', 'C3: 2.5 cm, lamp ON 3 min', 'O1: 2.5 cm, lamp ON 3 min', 'First 60 fps records of these bulbs'),
        ('7', 'O3, then O2', 'O3: 2.5 cm, lamp ON 3 min', 'O2: 2.5 cm, lamp ON 3 min', 'Tall bulbs: O3 at a known gap; O2 never run with the lamp')],
        [52, 74, 128, 128, WIDTH-52-74-128-128], y, size=11.2)
    y = heading(c, 'Station 1 only: thermal camera', y)
    y = bullets(c, [
        'A third student takes thermal photos with the Fluke Ti401 PRO (°C). From the side, put the centre spot on the '
        'outer glass at vane height on the side facing the lamp. Keep the same spot, angle and distance for every photo.',
        'In <b>both</b> A1 runs take a baseline photo before 0:00, one 5 s before lamp OFF, and then <b>15, 30, 45 and 60 s</b> after OFF. '
        'At each photo say "A1" and the stopwatch time aloud.',
        'Move the camera away from the lamp beam while the lamp is ON so the lamp does not heat it.'], y)
    y = heading(c, 'Write down while you watch', y)
    y = bullets(c, [
        'Did the rotor turn the other way after lamp OFF? If yes, the stopwatch time when it first stopped and when it '
        'started turning backward. A movie is still required; the movie decides.',
        'If something went wrong (bumped stand, late switch, lamp moved, recording stopped), write it down and repeat the run '
        'after the bulb has cooled 10 min.'], y)
    end(c, y)
    c.save()


if __name__ == '__main__':
    main()
