# -*- coding: utf-8 -*-
"""Generates docs/rele-esp12f_datasheet_user_guide.pdf

Datasheet + user guide for the rele-esp12f module (hardware v3.2, firmware 1.6.1).
Requires: reportlab, PyMuPDF (fitz), Pillow and kicad-cli 10 (for the layer views
and the schematic). Usage:  python scripts/generate_datasheet.py
"""
import os, subprocess, tempfile, datetime, csv
import fitz
from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Image as RLImage, PageBreak,
                                NextPageTemplate, KeepTogether, CondPageBreak, Preformatted)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Drawing, Rect, Line, String, Circle, Polygon, PolyLine, Group
from reportlab.graphics import renderPDF  # noqa: F401  (Drawing as a flowable)

PRJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(PRJ, 'docs', 'rele-esp12f_datasheet_user_guide.pdf')
KICAD_CLI = r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
PCB = os.path.join(PRJ, 'rele-esp12f.kicad_pcb')
SCH = os.path.join(PRJ, 'rele-esp12f.kicad_sch')
DOC_REV = 'D'
DOC_DATE = '2026-12-13'
HW_REV = 'v3.2'
FW_REV = '1.6.1'

# ---------------------------------------------------------------- fonts
F = r'C:\Windows\Fonts'
pdfmetrics.registerFont(TTFont('Sans', os.path.join(F, 'segoeui.ttf')))
pdfmetrics.registerFont(TTFont('Sans-B', os.path.join(F, 'segoeuib.ttf')))
pdfmetrics.registerFont(TTFont('Sans-I', os.path.join(F, 'segoeuii.ttf')))
pdfmetrics.registerFont(TTFont('Sans-BI', os.path.join(F, 'segoeuiz.ttf')))
pdfmetrics.registerFont(TTFont('Mono', os.path.join(F, 'consola.ttf')))
pdfmetrics.registerFont(TTFont('Mono-B', os.path.join(F, 'consolab.ttf')))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('Sans', normal='Sans', bold='Sans-B', italic='Sans-I', boldItalic='Sans-BI')
registerFontFamily('Mono', normal='Mono', bold='Mono-B', italic='Mono', boldItalic='Mono-B')

# ---------------------------------------------------------------- colors
INK = colors.HexColor('#1d2733')
ACC = colors.HexColor('#0f5c8c')      # brand blue
ACC2 = colors.HexColor('#e8f1f8')
GRID = colors.HexColor('#c5d2de')
ZEBRA = colors.HexColor('#f5f8fb')
MUTED = colors.HexColor('#5b6b7a')
RED = colors.HexColor('#b3261e')
RED_BG = colors.HexColor('#fdecea')
AMB = colors.HexColor('#9a6700')
AMB_BG = colors.HexColor('#fff6dc')
BLU_BG = colors.HexColor('#eaf3fb')
GRN = colors.HexColor('#2e7d32')
MAINS_BG = colors.HexColor('#fdeeee')
SELV_BG = colors.HexColor('#eaf2fb')

# ---------------------------------------------------------------- styles
def S(name, **kw):
    base = dict(fontName='Sans', fontSize=9, leading=12.6, textColor=INK)
    base.update(kw)
    return ParagraphStyle(name, **base)

sBody = S('body', alignment=TA_JUSTIFY, spaceAfter=5)
sBodyL = S('bodyl', spaceAfter=4)
sSmall = S('small', fontSize=7.6, leading=10, textColor=MUTED)
sCell = S('cell', fontSize=7.8, leading=10.2)
sCellB = S('cellb', fontName='Sans-B', fontSize=7.8, leading=10.2)
sHead = S('head', fontName='Sans-B', fontSize=7.8, leading=10.2, textColor=colors.white)
sH1 = S('h1', fontName='Sans-B', fontSize=16, leading=20, textColor=ACC, spaceBefore=4, spaceAfter=8, keepWithNext=1)
sH2 = S('h2', fontName='Sans-B', fontSize=11.5, leading=15, textColor=INK, spaceBefore=10, spaceAfter=5, keepWithNext=1)
sH3 = S('h3', fontName='Sans-B', fontSize=9.5, leading=13, textColor=ACC, spaceBefore=7, spaceAfter=3, keepWithNext=1)
sPart = S('part', fontName='Sans-B', fontSize=30, leading=36, textColor=ACC)
sCap = S('cap', fontName='Sans-I', fontSize=7.8, leading=10, textColor=MUTED, alignment=TA_CENTER,
         spaceBefore=3, spaceAfter=8)
sBul = S('bul', leftIndent=11, bulletIndent=2, spaceAfter=2.5)
sNum = S('num', leftIndent=14, bulletIndent=0, spaceAfter=3)
sCode = ParagraphStyle('code', fontName='Mono', fontSize=7.3, leading=9.2, textColor=INK)
sTOC1 = S('toc1', fontName='Sans-B', fontSize=9.2, leading=13.2, leftIndent=0, spaceBefore=1.5)
sTOC2 = S('toc2', fontSize=8.2, leading=10.6, leftIndent=14, textColor=MUTED)

W_FULL = A4[0] - 2 * 18 * mm   # usable portrait width


def P(t, st=sBody):
    return Paragraph(t, st)


def bullets(items, st=sBul):
    return [Paragraph(t, st, bulletText='•') for t in items]


def steps(items):
    return [Paragraph(t, sNum, bulletText=f'{i}.') for i, t in enumerate(items, 1)]


def table(rows, widths, head=True, zebra=True, align_top=True, font=None, span=None, extra=None):
    """rows: list of lists of str/flowables. Strings are converted to Paragraph."""
    data = []
    for r_i, r in enumerate(rows):
        row = []
        for c in r:
            if isinstance(c, str):
                st = sHead if (head and r_i == 0) else sCell
                row.append(Paragraph(c, st))
            else:
                row.append(c)
        data.append(row)
    tot = sum(widths)
    widths = [w * W_FULL / tot for w in widths]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [('GRID', (0, 0), (-1, -1), 0.4, GRID),
          ('VALIGN', (0, 0), (-1, -1), 'TOP' if align_top else 'MIDDLE'),
          ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4),
          ('TOPPADDING', (0, 0), (-1, -1), 2.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5)]
    if head:
        st.append(('BACKGROUND', (0, 0), (-1, 0), ACC))
    if zebra:
        for i in range(1 if head else 0, len(data)):
            if i % 2 == 0:
                st.append(('BACKGROUND', (0, i), (-1, i), ZEBRA))
    if extra:
        st += extra
    t.setStyle(TableStyle(st))
    return t


def callout(kind, title, body):
    pal = {'danger': (RED, RED_BG), 'caution': (AMB, AMB_BG), 'note': (ACC, BLU_BG)}[kind]
    tst = S('ct', fontName='Sans-B', fontSize=8.6, leading=11.5, textColor=pal[0])
    bst = S('cb', fontSize=8.4, leading=11.4)
    content = [Paragraph(title, tst)]
    if isinstance(body, str):
        content.append(Paragraph(body, bst))
    else:
        for b in body:
            content.append(Paragraph(b, bst, bulletText='•') if not b.startswith('§') else Paragraph(b[1:], bst))
    t = Table([[content]], colWidths=[W_FULL])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), pal[1]),
                           ('LINEBEFORE', (0, 0), (0, -1), 3, pal[0]),
                           ('LEFTPADDING', (0, 0), (-1, -1), 9), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                           ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 6)]))
    return KeepTogether([Spacer(1, 3), t, Spacer(1, 6)])


def code(text):
    pre = Preformatted(text.strip('\n'), sCode)
    t = Table([[pre]], colWidths=[W_FULL])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f3f5f7')),
                           ('BOX', (0, 0), (-1, -1), 0.4, GRID),
                           ('LEFTPADDING', (0, 0), (-1, -1), 7), ('TOPPADDING', (0, 0), (-1, -1), 5),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
    return KeepTogether([t, Spacer(1, 6)])


def img(path, width, caption=None):
    im = Image.open(path)
    w, h = im.size
    flow = [RLImage(path, width=width, height=width * h / w)]
    if caption:
        flow.append(Paragraph(caption, sCap))
    return KeepTogether(flow)


def fig(drawing, caption):
    return KeepTogether([drawing, Paragraph(caption, sCap)])


# ---------------------------------------------------------------- graphic assets
def build_assets(tmp):
    a = {}
    # copper views (top and bottom, the latter seen from below)
    for name, layers, extra in [('top', 'F.Cu,F.SilkS,Edge.Cuts', []),
                                ('bot', 'B.Cu,B.SilkS,Edge.Cuts', ['--mirror'])]:
        pdf = os.path.join(tmp, name + '.pdf')
        subprocess.run([KICAD_CLI, 'pcb', 'export', 'pdf', '--layers', layers, '--mode-single',
                        *extra, '-o', pdf, PCB], check=True, capture_output=True)
        pg = fitz.open(pdf)[0]
        bb = None
        for d in pg.get_drawings():
            bb = d['rect'] if bb is None else bb | d['rect']
        clip = fitz.Rect(bb.x0 - 3, bb.y0 - 3, bb.x1 + 3, bb.y1 + 3)
        a[name] = os.path.join(tmp, name + '.png')
        pg.get_pixmap(dpi=400, clip=clip).save(a[name])
    # schematic
    spdf = os.path.join(tmp, 'sch.pdf')
    subprocess.run([KICAD_CLI, 'sch', 'export', 'pdf', '-o', spdf, SCH], check=True, capture_output=True)
    pg = fitz.open(spdf)[0]
    a['sch'] = os.path.join(tmp, 'sch.png')
    pg.get_pixmap(dpi=260).save(a['sch'])
    # existing 3D renders, cropped to the board
    for name, src in [('r3d_top', 'pcb_top.png'), ('r3d_bot', 'pcb_bottom.png')]:
        im = Image.open(os.path.join(PRJ, 'docs', src)).convert('RGB')
        px = im.load()
        W, H = im.size
        # background: lavender gradient (blue > red and light). "Not background" mask.
        xs, ys = [], []
        for y in range(0, H, 2):
            for x in range(0, W, 2):
                r, g, b = px[x, y]
                bg = (b > r + 8) and (b > g) and (r + g + b) > 330 and abs(r - g) < 14
                if not bg:
                    xs.append(x); ys.append(y)
        box = (max(min(xs) - 8, 0), max(min(ys) - 8, 0), min(max(xs) + 8, W), min(max(ys) + 8, H))
        a[name] = os.path.join(tmp, name + '.png')
        im.crop(box).save(a[name])
    return a


# ---------------------------------------------------------------- drawings
def arrow(g, pts, col=INK, w=0.9, head=True, dash=None):
    g.add(PolyLine(pts, strokeColor=col, strokeWidth=w, strokeDashArray=dash))
    if head:
        (x1, y1), (x2, y2) = pts[-4:-2], pts[-2:]
        x1, y1 = pts[-4], pts[-3]
        x2, y2 = pts[-2], pts[-1]
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        L, Wd = 5, 2.4
        p1 = (x2 - L * math.cos(ang) + Wd * math.sin(ang), y2 - L * math.sin(ang) - Wd * math.cos(ang))
        p2 = (x2 - L * math.cos(ang) - Wd * math.sin(ang), y2 - L * math.sin(ang) + Wd * math.cos(ang))
        g.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=col, strokeColor=col, strokeWidth=0.3))


def box(g, x, y, w, h, title, sub=(), fill=colors.white, stroke=INK, tcol=INK):
    g.add(Rect(x, y, w, h, rx=3, ry=3, fillColor=fill, strokeColor=stroke, strokeWidth=0.9))
    lines = [title] + list(sub)
    n = len(lines)
    lh = 9.2
    y0 = y + h / 2 + (n - 1) * lh / 2 - 3
    for i, s in enumerate(lines):
        g.add(String(x + w / 2, y0 - i * lh, s, fontName='Sans-B' if i == 0 else 'Sans',
                     fontSize=7.8 if i == 0 else 6.8, fillColor=tcol, textAnchor='middle'))


def lbl(g, x, y, s, size=6.4, col=MUTED, anchor='start', font='Sans'):
    g.add(String(x, y, s, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor))


def block_diagram():
    H = 300
    d = Drawing(W_FULL, H)
    g = Group()
    Wd = W_FULL
    bar = 262
    g.add(Rect(0, 0, bar - 4, H, fillColor=MAINS_BG, strokeColor=None))
    g.add(Rect(bar + 4, 0, Wd - bar - 4, H, fillColor=SELV_BG, strokeColor=None))
    g.add(Line(bar, 0, bar, H, strokeColor=RED, strokeWidth=1.2, strokeDashArray=[4, 3]))
    lbl(g, 6, 290, 'MAINS ZONE  110–120 VAC', 7.4, RED, font='Sans-B')
    lbl(g, bar + 10, 290, 'SELV ZONE  5 V / 3.3 V', 7.4, ACC, font='Sans-B')
    lbl(g, bar + 3, 236, 'isolation barrier', 6.0, RED)
    lbl(g, bar + 3, 228, '≥ 4.5 mm in copper', 6.0, RED)

    # mains side
    box(g, 6, 150, 48, 80, 'J1', ('3P 5.08', 'N·OUT·L'))
    lbl(g, 6, 278, 'N → PS1, RV1, U3, snubber', 5.6, RED)
    lbl(g, 6, 271, '(not drawn)', 5.6, RED)
    box(g, 68, 110, 60, 38, 'U4  ACS724', ('Hall, ±20 A',))
    box(g, 68, 12, 60, 32, 'R13 · C10', ('RC snubber',))
    box(g, 146, 205, 60, 26, 'F1', ('T1A 250 V',))
    box(g, 146, 160, 60, 26, 'RV1', ('07D221K',))
    box(g, 146, 250, 60, 30, 'R10 · R11', ('2 × 47 kΩ',))
    # parts that cross the barrier
    box(g, 222, 250, 80, 32, 'U3  EL817', ('optocoupler',))
    box(g, 214, 165, 96, 50, 'PS1  HLK-PM01', ('isolated AC/DC', '5 V · 0.6 A'))
    box(g, 200, 15, 124, 55, 'K1  G5RL-1A-E-HR', ('NO contact 16 A', 'coil 5 V · 80 mA'))
    # SELV side
    box(g, 330, 185, 54, 34, 'U1', ('AMS1117-3.3',))
    box(g, 330, 140, 54, 32, 'R14 · R15', ('÷ 5.7 + C13',))
    box(g, 330, 90, 54, 28, 'D2 · D3', ('relay / Wi-Fi',))
    box(g, 330, 20, 54, 36, 'Q1  SS8050', ('+ D1 flyback',))
    box(g, 398, 110, Wd - 404, 140, 'U2  ESP-12F', ('ESP8266EX', 'Wi-Fi 2.4 GHz', 'PCB antenna'))
    box(g, 398, 62, 64, 34, 'SW1 · SW2', ('IO0 · RST',))
    box(g, 398, 10, Wd - 404, 34, 'J3  PROG 2×3', ('UART · IO0 · RST · 5 V',))

    # mains paths
    arrow(g, [54, 190, 61, 190, 61, 129, 68, 129], RED)
    lbl(g, 63, 150, 'L_LINE', 5.8, RED)
    arrow(g, [128, 129, 137, 129, 137, 218, 146, 218], RED)
    arrow(g, [137, 129, 137, 50, 200, 50], RED); lbl(g, 140, 54, 'L_IN → COM', 5.8, RED)
    arrow(g, [206, 218, 214, 218, 214, 195, 222, 195], RED); lbl(g, 180, 243, 'L_F', 5.8, RED)
    arrow(g, [214, 195, 214, 173, 206, 173], RED)
    arrow(g, [214, 218, 214, 240, 176, 240, 176, 250], RED)
    arrow(g, [206, 266, 222, 266], RED)
    arrow(g, [200, 26, 150, 26, 150, 6, 30, 6, 30, 150], RED); lbl(g, 152, 30, 'L_OUT (NO)', 5.8, RED)
    arrow(g, [150, 26, 128, 26], RED)
    lbl(g, 33, 60, 'to the load', 5.8, RED)
    # SELV paths
    arrow(g, [310, 200, 330, 200], ACC); lbl(g, 311, 204, '+5 V', 6.0, ACC)
    arrow(g, [384, 200, 398, 200], ACC); lbl(g, 384, 204, '3V3', 5.8, ACC)
    arrow(g, [98, 110, 98, 100, 314, 100, 314, 155, 330, 155], ACC); lbl(g, 150, 103, 'VIOUT (isolated output)', 5.8, ACC)
    arrow(g, [384, 155, 398, 155], ACC); lbl(g, 385, 159, 'ADC', 5.8, ACC)
    arrow(g, [302, 266, 440, 266, 440, 250], ACC); lbl(g, 330, 270, 'GPIO14 (MAINS_SENSE)', 5.8, ACC)
    arrow(g, [398, 130, 391, 130, 391, 38, 384, 38], ACC); lbl(g, 393, 122, 'GPIO5', 5.8, ACC)
    arrow(g, [391, 104, 384, 104], ACC)
    arrow(g, [330, 38, 324, 38], ACC); lbl(g, 326, 60, 'COIL_N', 5.6, ACC)
    arrow(g, [430, 96, 430, 110], ACC); lbl(g, 433, 101, 'GPIO0 / RST', 5.8, ACC)
    arrow(g, [Wd - 12, 44, Wd - 12, 110], ACC); lbl(g, Wd - 15, 75, 'UART', 5.8, ACC, anchor='end')
    d.add(g)
    return d


def wiring_diagram():
    d = Drawing(W_FULL, 220)
    g = Group()
    # board
    bx, by, bw, bh = 120, 120, 170, 88
    g.add(Rect(bx - 12, by - 12, bw + 24, bh + 24, rx=6, ry=6, fillColor=colors.HexColor('#f4f4f4'),
               strokeColor=MUTED, strokeDashArray=[3, 2], strokeWidth=0.8))
    lbl(g, bx - 6, by + bh + 4, 'Insulating enclosure (IP rating suited to the location)', 6.4, MUTED)
    g.add(Rect(bx, by, bw, bh, rx=3, ry=3, fillColor=colors.HexColor('#21412a'), strokeColor=INK))
    lbl(g, bx + bw / 2, by + bh - 18, 'rele-esp12f', 9, colors.white, 'middle', 'Sans-B')
    lbl(g, bx + bw / 2, by + bh - 30, 'J1 on the bottom edge', 6.6, colors.HexColor('#cfe3d3'), 'middle')
    xN, xO, xL = bx + 40, bx + 85, bx + 130
    for x, t in [(xN, 'N'), (xO, 'OUT'), (xL, 'L')]:
        g.add(Rect(x - 13, by - 2, 26, 22, fillColor=colors.HexColor('#5fbf7a'), strokeColor=INK, strokeWidth=0.6))
        g.add(Circle(x, by + 9, 5.5, fillColor=colors.white, strokeColor=INK, strokeWidth=0.6))
        lbl(g, x, by + 26, t, 7.4, colors.white, 'middle', 'Sans-B')
    # mains (supply on the right)
    sx = W_FULL - 70
    g.add(Rect(sx, 20, 66, 112, rx=3, ry=3, fillColor=colors.white, strokeColor=INK))
    lbl(g, sx + 33, 118, 'Distribution', 7.6, INK, 'middle', 'Sans-B')
    lbl(g, sx + 33, 108, 'panel', 7.6, INK, 'middle', 'Sans-B')
    lbl(g, sx + 33, 96, '110–120 VAC', 6.6, MUTED, 'middle')
    # circuit breaker on L
    yL, yN, yPE = 70, 40, 20
    g.add(Rect(sx - 100, yL - 11, 46, 22, fillColor=AMB_BG, strokeColor=AMB))
    lbl(g, sx - 77, yL + 1.5, 'Breaker', 6.2, AMB, 'middle', 'Sans-B')
    lbl(g, sx - 77, yL - 7, '≤ 10 A, C', 6.2, AMB, 'middle', 'Sans-B')
    g.add(Line(sx, yL, sx - 54, yL, strokeColor=RED, strokeWidth=1.6))
    g.add(PolyLine([sx - 100, yL, xL, yL, xL, by - 2], strokeColor=RED, strokeWidth=1.6))
    lbl(g, sx - 4, yL + 3, 'L (line)', 6.6, RED, 'end')
    # neutral
    g.add(PolyLine([sx, yN, xN, yN, xN, by - 2], strokeColor=ACC, strokeWidth=1.6))
    lbl(g, sx - 4, yN + 3, 'N (neutral)', 6.6, ACC, 'end')
    # load
    lx, ly = xO, 6
    g.add(PolyLine([xO, by - 2, xO, 104], strokeColor=colors.HexColor('#7a3a9a'), strokeWidth=1.6))
    g.add(Circle(xO, 92, 12, fillColor=colors.HexColor('#fff8d6'), strokeColor=INK, strokeWidth=0.9))
    g.add(Line(xO - 8.5, 83.5, xO + 8.5, 100.5, strokeColor=INK, strokeWidth=0.8))
    g.add(Line(xO - 8.5, 100.5, xO + 8.5, 83.5, strokeColor=INK, strokeWidth=0.8))
    lbl(g, xO - 16, 95, 'LOAD', 7.2, INK, 'end', 'Sans-B')
    lbl(g, xO - 18, 84, 'compressor ≤ 1/2 HP', 6.2, MUTED, 'end')
    g.add(PolyLine([xO, 80, xO, yN], strokeColor=ACC, strokeWidth=1.6))
    g.add(Circle(xO, yN, 2.2, fillColor=ACC, strokeColor=ACC))
    # protective earth to the load
    g.add(PolyLine([sx, yPE, xO + 22, yPE, xO + 22, 84, xO + 11, 88], strokeColor=GRN, strokeWidth=1.2,
                   strokeDashArray=[4, 2]))
    lbl(g, sx - 4, yPE + 3, 'PE (earth) → to the load only, not to the board', 6.4, GRN, 'end')
    d.add(g)
    return d


def mech_drawing():
    # Coordinates in mm from the top-left board corner (KiCad 100, 93), taken from rele-esp12f.kicad_pcb.
    s = 4.6  # pt per mm
    BW, BH = 66.5, 63.5
    ox, oy = 52, 50
    d = Drawing(W_FULL, BH * s + 86)
    g = Group()

    def X(x): return ox + x * s
    def Y(y): return oy + (BH - y) * s

    g.add(Rect(X(0), Y(BH), BW * s, BH * s, rx=2 * s, ry=2 * s, fillColor=colors.HexColor('#f2f6f2'),
               strokeColor=INK, strokeWidth=1.1))
    # board cut-out under the antenna (x 58.9-66.5, y 0-25.7 mm; 1 mm fillets omitted)
    g.add(Rect(X(58.9), Y(25.7), 8.6 * s, 26.7 * s, fillColor=colors.white, strokeColor=None))
    g.add(PolyLine([X(58.9), Y(0), X(58.9), Y(25.7), X(66.5), Y(25.7)], strokeColor=INK, strokeWidth=1.1))
    # isolation slots (1 mm routed)
    for (x0, y0, y1) in [(5.38, 51.0, 61.6), (10.3, 48.3, 61.6), (20.53, 37.7, 53.4)]:
        g.add(Rect(X(x0), Y(y1), 1.0 * s, (y1 - y0) * s, fillColor=colors.white, strokeColor=INK, strokeWidth=0.6))
    lbl(g, X(21.6) + 2, Y(53.0), 'slots', 5.6, MUTED)

    def comp(x, y, w, h, t, col=INK, fill=colors.white, fs=6.0):
        g.add(Rect(X(x - w / 2), Y(y + h / 2), w * s, h * s, fillColor=fill, strokeColor=col, strokeWidth=0.6))
        lbl(g, X(x), Y(y) - 2.2, t, fs, col, 'middle', 'Sans-B')
    # ESP-12F module with its antenna over the cut-out
    comp(53.25, 16.55, 24.0, 16.0, 'U2 (ESP-12F)', ACC)
    g.add(Rect(X(59.0), Y(24.5), 6.3 * s, 15.9 * s, fillColor=colors.HexColor('#fff3c4'),
               strokeColor=AMB, strokeDashArray=[2, 2], strokeWidth=0.7))
    lbl(g, X(62.2), Y(15.0), 'antenna', 5.6, AMB, 'middle', 'Sans-B')
    lbl(g, X(62.2), Y(18.0), '(no PCB)', 5.2, AMB, 'middle')
    comp(18.9, 19.0, 34.0, 20.0, 'PS1 (HLK-PM01)')
    comp(31.35, 44.3, 29.0, 12.7, 'K1')
    comp(28.65, 57.1, 7.5, 10.3, 'U4', fs=5.6)
    comp(30.5, 3.75, 6.5, 4.6, 'U3', fs=5.4)
    for (x, t) in [(6.0, 'R10'), (15.0, 'R11')]:
        comp(x, 3.75, 6.3, 3.2, t, RED, fs=5.4)
    comp(14.95, 33.55, 8.0, 4.0, 'F1', RED, fs=5.6)
    comp(6.55, 33.0, 7.0, 3.6, 'RV1', RED, fs=5.6)
    comp(13.3, 41.75, 5.0, 10.3, 'C10', RED, fs=5.4)
    comp(6.55, 39.5, 6.3, 3.2, 'R13', RED, fs=5.4)
    g.add(Circle(X(33.4), Y(34.2), 3.15 * s, fillColor=colors.white, strokeColor=INK, strokeWidth=0.6))
    lbl(g, X(33.4), Y(34.2) - 2.2, 'C1', 5.6, INK, 'middle', 'Sans-B')
    comp(44.1, 32.8, 6.5, 7.0, 'U1', ACC, fs=5.6)
    comp(61.71, 40.65, 7.6, 5.1, 'J3', ACC, fs=5.6)
    for (x, y, t) in [(61.0, 32.2, 'SW1'), (57.2, 53.0, 'SW2')]:
        comp(x, y, 6.0, 6.0, t, ACC, fs=5.6)
    for (x, y, t, c) in [(55.3, 31.0, 'D2', RED), (48.0, 51.3, 'D3', ACC)]:
        g.add(Circle(X(x), Y(y), 1.6 * s / 2 + 1, fillColor=c, strokeColor=c))
        lbl(g, X(x) - 6, Y(y) - 2, t, 5.8, c, 'end', 'Sans-B')
    # J1 (wire entry towards the bottom edge)
    g.add(Rect(X(0.8), Y(62.8), 15.24 * s, 7.5 * s, fillColor=colors.HexColor('#e3f4e7'), strokeColor=RED,
               strokeWidth=0.6))
    for (px, t) in [(3.34, 'N'), (8.42, 'OUT'), (13.50, 'L')]:
        g.add(Circle(X(px), Y(58.3), 1.5 * s / 2 + 0.5, fillColor=colors.white, strokeColor=RED))
        lbl(g, X(px), Y(61.9), t, 5.4, RED, 'middle', 'Sans-B')
    lbl(g, X(8.4), Y(54.2), 'J1', 6.0, RED, 'middle', 'Sans-B')
    # mounting holes
    for (x, y) in [(51.2, 47.6), (63.9, 53.4)]:
        g.add(Circle(X(x), Y(y), 1.1 * s, fillColor=colors.white, strokeColor=INK, strokeWidth=0.9))
        g.add(Circle(X(x), Y(y), 2.5 * s, fillColor=None, strokeColor=MUTED, strokeDashArray=[1.5, 1.5],
                     strokeWidth=0.5))
    lbl(g, X(51.2) - 14, Y(47.6) - 2, 'MH1', 5.8, INK, 'middle', 'Sans-B')
    lbl(g, X(63.9) - 14, Y(53.4) - 13, 'MH2', 5.8, INK, 'middle', 'Sans-B')

    # dimensions
    def hdim(x1, x2, y, t):
        g.add(Line(X(x1), y, X(x2), y, strokeColor=MUTED, strokeWidth=0.5))
        for xx in (x1, x2):
            g.add(Line(X(xx), y - 3, X(xx), y + 3, strokeColor=MUTED, strokeWidth=0.5))
        lbl(g, (X(x1) + X(x2)) / 2, y + 2.5, t, 6.4, INK, 'middle')

    def vdim(y1, y2, x, t):
        g.add(Line(x, Y(y1), x, Y(y2), strokeColor=MUTED, strokeWidth=0.5))
        for yy in (y1, y2):
            g.add(Line(x - 3, Y(yy), x + 3, Y(yy), strokeColor=MUTED, strokeWidth=0.5))
        lbl(g, x - 4, (Y(y1) + Y(y2)) / 2 - 2, t, 6.4, INK, 'end')

    hdim(0, BW, Y(0) + 14, '66.5 mm')
    vdim(0, BH, X(0) - 10, '63.5 mm')
    hdim(0, 51.2, Y(BH) - 12, '51.2')
    hdim(0, 63.9, Y(BH) - 24, '63.9')
    hdim(58.9, BW, Y(0) + 26, '7.6')
    vdim(0, 25.7, X(BW) + 22, '25.7')
    vdim(0, 47.6, X(BW) + 42, '47.6')
    vdim(0, 53.4, X(BW) + 62, '53.4')
    for yy in (47.6, 53.4):
        g.add(Line(X(BW) + 2, Y(yy), X(BW) + 64, Y(yy), strokeColor=GRID, strokeWidth=0.4,
                   strokeDashArray=[1, 2]))
    lbl(g, X(0) + 2, Y(0) + 3, '0,0', 5.6, MUTED)
    lbl(g, X(0), oy - 42, 'Origin at the top-left corner (top view). R2 mm corners. All parts on the top side. '
        'MH1/MH2 holes Ø2.2 mm (M2); dashed circle = Ø5 mm keep-out for traces.', 6.2, MUTED)
    d.add(g)
    return d


# ---------------------------------------------------------------- page templates
class Doc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        super().__init__(fn, **kw)
        self.part = ''

    def afterFlowable(self, f):
        if isinstance(f, Paragraph):
            sn = f.style.name
            if sn in ('h1', 'h2'):
                lvl = 0 if sn == 'h1' else 1
                txt = f.getPlainText()
                key = 'k%d' % id(f)
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(txt, key, level=lvl, closed=lvl > 0)
                self.notify('TOCEntry', (lvl, txt, self.page, key))
            elif sn == 'part':
                key = 'p%d' % id(f)
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(f.getPlainText(), key, level=0)


def page_deco(c, doc):
    w, h = c._pagesize
    c.saveState()
    c.setStrokeColor(ACC); c.setLineWidth(1.2)
    c.line(18 * mm, h - 13 * mm, w - 18 * mm, h - 13 * mm)
    c.setFont('Sans-B', 7.6); c.setFillColor(ACC)
    c.drawString(18 * mm, h - 11.3 * mm, 'rele-esp12f')
    c.setFont('Sans', 7.6); c.setFillColor(MUTED)
    c.drawString(18 * mm + 44, h - 11.3 * mm, '·  Wi-Fi relay module 110–120 VAC  ·  Datasheet and user guide')
    c.drawRightString(w - 18 * mm, h - 11.3 * mm, f'Hardware {HW_REV}  ·  Doc. rev. {DOC_REV}  ·  {DOC_DATE}')
    c.setStrokeColor(GRID); c.setLineWidth(0.5)
    c.line(18 * mm, 12 * mm, w - 18 * mm, 12 * mm)
    c.setFont('Sans', 7.2)
    c.drawString(18 * mm, 8.3 * mm, 'Hardware CERN-OHL-W v2  ·  Uncertified prototype: see §1.4 and §8')
    c.drawRightString(w - 18 * mm, 8.3 * mm, f'Page {doc.page}')
    c.restoreState()


def cover_deco(c, doc):
    w, h = A4
    c.saveState()
    c.setFillColor(ACC)
    c.rect(0, h - 92 * mm, w, 92 * mm, stroke=0, fill=1)
    c.setFillColor(colors.HexColor('#0b4a72'))
    c.rect(0, h - 96 * mm, w, 4 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont('Sans', 10.5)
    c.drawString(20 * mm, h - 24 * mm, 'DATASHEET  ·  USER GUIDE')
    c.setFont('Sans-B', 34)
    c.drawString(20 * mm, h - 42 * mm, 'rele-esp12f')
    c.setFont('Sans', 14)
    c.drawString(20 * mm, h - 52 * mm, 'Wi-Fi relay module for 110–120 VAC compressor loads')
    c.setFont('Sans', 10)
    c.setFillColor(colors.HexColor('#cfe2f0'))
    c.drawString(20 * mm, h - 60 * mm, 'ESP-12F (ESP8266EX)  ·  Omron G5RL-1A-E-HR 16 A  ·  mains-loss and load-current sensing')
    c.setFont('Sans', 8.6)
    c.drawString(20 * mm, h - 82 * mm, f'Hardware {HW_REV}   ·   Firmware {FW_REV}   ·   Document rev. {DOC_REV}   ·   {DOC_DATE}')
    # footer
    c.setFillColor(MUTED); c.setFont('Sans', 7.4)
    c.drawString(20 * mm, 14 * mm, 'KiCad 10 project · Hardware CERN-OHL-W v2 · Author: @techmigue')
    c.drawRightString(w - 20 * mm, 14 * mm, 'Development prototype — not certified (UL/CE)')
    c.restoreState()


def land_deco(c, doc):
    page_deco(c, doc)


# ---------------------------------------------------------------- content
def content(a):
    st = []
    E = st.extend
    A = st.append

    # ======================= COVER
    A(Spacer(1, 92 * mm))
    A(img(a['r3d_top'], 150 * mm))
    feat_l = [
        '<b>Mains switching</b>: 1 normally-open contact (SPST-NO) on the line conductor, 10 A resistive (board limit); 16 A relay rated 1/2 HP at 120 VAC, high-inrush model (100 A).',
        '<b>Compressor protection</b> in the firmware: 5 min minimum off time, 5 min delay after power returns, ≤ 6 starts per hour, locked-rotor, overload and welded-contact detection.',
        '<b>Sensing</b>: mains-loss optocoupler (relay released within 40 ms of a cut) and isolated Hall current sensor (±20 A).',
    ]
    feat_r = [
        '<b>Protection</b>: T1A time-lag fuse for the supply, 07D221K varistor, RC snubber across the load, flyback diode on the coil.',
        '<b>Isolation</b>: ≥ 4.5 mm in copper between mains and low voltage; 1 mm routed slots between relay input and output.',
        '<b>Full assembly at JLCPCB</b>: 45 parts, all on the top side; 66.5 × 63.5 mm, 2 layers.',
    ]
    ft = Table([[bullets(feat_l), bullets(feat_r)]], colWidths=[W_FULL / 2, W_FULL / 2])
    ft.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    A(Spacer(1, 4))
    A(ft)
    A(NextPageTemplate('normal'))
    A(PageBreak())

    # ======================= TABLE OF CONTENTS
    A(Paragraph('Contents', S('tt', fontName='Sans-B', fontSize=16, leading=20, textColor=ACC, spaceAfter=10)))
    toc = TableOfContents()
    toc.levelStyles = [sTOC1, sTOC2]
    toc.dotsMinLevel = 0
    A(toc)
    A(PageBreak())

    # ======================= PART I
    A(Spacer(1, 40 * mm))
    A(Paragraph('Part I', sPart))
    A(P('<font size="15" color="#5b6b7a">Technical datasheet</font>', S('x', leading=22)))
    A(Spacer(1, 6))
    A(P(f'Electrical, functional and design specifications of the rele-esp12f module, hardware revision {HW_REV}.', sBodyL))
    A(Spacer(1, 30 * mm))
    A(P('<b>How to read this document.</b> <b>Part I</b> is the datasheet: limits, characteristics, '
        'functional description and design rationale of the board. <b>Part II</b> is the user guide: '
        'safety, firmware flashing, installation, configuration, operation, maintenance and troubleshooting. '
        'Every numeric value in the specification tables carries a source tag, because not all of them have '
        'the same degree of certainty:', sBody))
    A(table([['Tag', 'Meaning'],
             ['<b>[D]</b>', 'Manufacturer datasheet, linked or listed by LCSC code in the README (Omron G5RL, Hi-Link HLK-PM01, AMS1117, ESP8266EX, Allegro ACS724, Everlight EL817, Reomax MTS, KNSCHA MPX, NCC KYA).'],
             ['<b>[F]</b>', 'Manufacturer data whose datasheet is <b>not</b> in the project (e.g. KANGNEX terminal block, varistor, SS8050). Verify before relying on it.'],
             ['<b>[C]</b>', 'Calculated from the design (schematic, layout, IPC-2221). The calculation is in Appendix A.'],
             ['<b>[M]</b>', 'Measured on the KiCad layout (distances, dimensions). Not a measurement on a physical board.'],
             ['<b>[E]</b>', 'Design estimate or recommendation. Not measured on a real board.']],
            [1, 9]))
    A(PageBreak())

    # ---- 1. General description
    A(Paragraph('1. General description', sH1))
    A(P('The <b>rele-esp12f</b> is a single-channel, Wi-Fi-controlled mains switching module. It connects '
        'directly to a 110–120 VAC line with neutral, is powered from it through an isolated switch-mode '
        'supply and drives a load of up to 10 A through an Omron power relay whose normally-open contact is '
        'in series with the line conductor. Control is handled by an ESP-12F module (ESP8266EX SoC) running '
        f'the project\'s own firmware (SmartRele {FW_REV}, in <font face="Mono">firmware/</font>).'))
    A(P('Revision v3.2 is built to drive a <b>refrigerator or freezer compressor</b>. An optocoupler (U3) tells '
        'the firmware within 40 ms that mains has dropped, and a Hall-effect sensor (U4) in series with the line '
        'measures the load current. With them the firmware never restarts the compressor against head pressure '
        '(5 min minimum off time, also after a short cut that the supply rides through), stops a locked rotor '
        'or an overload, and reports a welded contact. An RC snubber across the load reduces the arc when the '
        'contact opens on the compressor\'s inductive current.'))
    A(P('The board is physically split into two zones: the <b>mains zone</b> (terminal block, current sensor '
        'primary, fuse, varistor, snubber, supply input, mains-sense resistors and relay contacts) and the '
        'extra-low-voltage <b>SELV zone</b> (5 V and 3.3 V, microcontroller, driver, LEDs, push buttons and '
        'programming header). The two zones only interact through four parts that provide their own '
        'isolation: the HLK-PM01 supply, relay K1, optocoupler U3 and current sensor U4.'))
    A(Paragraph('1.1 Key features', sH2))
    E(bullets([
        'Mains input 110–120 VAC, 50/60 Hz, with neutral. Estimated self-consumption ≈ 0.8 W with the relay open and ≈ 1.4 W with it closed [E].',
        'Switched-line SPST-NO output; 10 A rms resistive as the board limit; Omron G5RL-1A-E-HR relay rated 16 A / 250 VAC, 1/2 HP at 120 VAC and 60 LRA / 10 FLA (UL), inrush up to 100 A [D].',
        'Hi-Link HLK-PM01 isolated supply (5 V, 600 mA, ≥ 2500 VAC isolation) protected by a T1A time-lag fuse and a 140 VAC varistor [D].',
        'Mains-loss detection: EL817 optocoupler fed from the line through 2 × 47 kΩ; one pulse per mains cycle on GPIO14.',
        'Load-current measurement: Allegro ACS724 Hall sensor, ±20 A, 0.85 mΩ primary, 4.8 kVrms isolation, read by the ESP8266 ADC [D].',
        'RC snubber across the load (100 Ω + 100 nF X2): no leakage to the load with the relay open.',
        'AMS1117-3.3 regulator and 10 µF + 100 nF decoupling next to the ESP-12F, following the Espressif guidelines.',
        'ESP8266EX: Xtensa L106 CPU at 80/160 MHz, Wi-Fi 802.11 b/g/n, +20 dBm in 802.11b [D].',
        'Safe boot state: the relay stays open during reset and boot (pull-down resistor on the transistor base).',
        'Indicators: red relay-status LED (hardwired) and blue Wi-Fi LED (firmware-controlled).',
        'Push button SW1 (GPIO0: flashing mode, setup access point, Wi-Fi reset) and reset push button SW2.',
        'Programming header J3 (2×3, 2.54 mm) powered at 5 V from the USB-serial adapter; later updates over the air (OTA).',
        '2-layer FR-4 PCB, 1.6 mm, 35 µm copper, 66.5 × 63.5 mm. All components on the top side.',
    ]))
    A(Paragraph('1.2 Applications', sH2))
    E(bullets(['Control of a domestic refrigerator or freezer (hermetic compressor up to 1/2 HP at 120 VAC) from an inverter or load manager (LoadPilot, over ESP-NOW).',
               'Remote switching of resistive heaters, lighting and small appliances up to the limits of §2.4.',
               'Timed, cyclic and scheduled control of mains loads.']))
    A(Paragraph('1.3 Block diagram', sH2))
    A(fig(block_diagram(), 'Figure 1. Block diagram. The red dashed line is the isolation barrier: only PS1 (supply '
          'transformer), K1 (8 mm coil-to-contact), U3 (optocoupler, 5000 Vrms) and U4 (Hall sensor, 4.8 kVrms) cross it.'))
    A(img(a['r3d_bot'], 105 * mm, 'Figure 2. 3D render of the bottom side: copper, solder mask and THT leads only; there are no components (single-sided assembly).'))
    A(Paragraph('1.4 Product status', sH2))
    A(callout('caution', 'Development prototype, not certified', [
        'This board has not undergone electrical safety (IEC 62368-1, UL, CE) or electromagnetic compatibility testing. Isolation distances follow a design criterion (4 mm), not a formal assessment.',
        'Espressif lists the ESP8266EX as <b>NRND</b> (not recommended for new designs) in its 2025.11 datasheet. The module is still available, but its replacement should be planned for future revisions.',
        'Values tagged [E] have not been measured on a physical board. See Appendix C for known open points.']))
    A(PageBreak())

    # ---- 2. Specifications
    A(Paragraph('2. Specifications', sH1))
    A(Paragraph('2.1 Absolute maximum ratings', sH2))
    A(P('Exceeding any of these values may permanently damage the board or create a fire or shock hazard. '
        'They are not operating conditions.'))
    A(table([
        ['Parameter', 'Condition', 'Limit', 'Source / reason'],
        ['Mains voltage L–N', 'continuous', '140 VAC rms', '[F] Maximum continuous voltage of the 07D221K varistor. Above it, the varistor conducts and is destroyed.'],
        ['Motor load (K1 contact)', 'UL, 40 °C', '1/2 HP 120 VAC; 60 LRA / 10 FLA 250 VAC', '[D] UL rating of the G5RL-1A-E-HR, 6,000 test operations at 40 °C. The board limits the running current to 10 A.'],
        ['Load current (J1 OUT)', 'continuous rms', '10 A', '[C] 2 × 2.5 mm traces, 35 µm: +12 °C at 10 A (IPC-2221).'],
        ['Inrush peak current', 'K1 contact', '100 A peak', '[D] VDE test of the G5RL-1A-E-HR: 240 VAC, 100 A (0-P), 10 A steady state.'],
        ['Contact voltage', 'K1', '250 VAC', '[D] Omron G5RL.'],
        ['Voltage on J3 pin 2 (+5 V)', 'mains disconnected', '5.5 V', '[D] U4 (ACS724) supply 4.5–5.5 V; K1 coil ≤ 6.5 V (130 %); C2/C4 rated 10 V, C1 16 V.'],
        ['Voltage on TX, RX, IO0, RST (J3)', '—', '−0.3 … 3.6 V', '[D] ESP8266EX, V<sub>IH</sub> max. 3.6 V. Not 5 V tolerant.'],
        ['Current per GPIO', 'per pin', '12 mA', '[D] ESP8266EX, I<sub>MAX</sub>.'],
        ['U1 junction temperature', '—', '125 °C', '[D] AMS1117.'],
        ['Electrostatic discharge', 'HBM, ESP pins', '2 kV', '[D] ESP8266EX. Handle J3 with ESD precautions.'],
    ], [3.2, 2, 1.8, 6]))
    A(Paragraph('2.2 Recommended operating conditions', sH2))
    A(table([
        ['Parameter', 'Min.', 'Typ.', 'Max.', 'Unit', 'Notes'],
        ['Mains voltage', '100', '115', '127', 'VAC', '110/120 V mains ±10 %. For 230 V, RV1 must be replaced (e.g. 07D471K).'],
        ['Mains frequency', '47', '50/60', '63', 'Hz', '[F] Usual for the HLK-PM01; its datasheet does not state the range.'],
        ['Resistive load', '—', '—', '10', 'A', 'See §2.4 for other load types.'],
        ['Ambient temperature (inside the enclosure)', '0', '25', '40', '°C', '[E] Conservative recommendation for the room. PS1 is rated −25…+60 °C ambient [D] and the air inside the closed enclosure runs warmer than the room; the relay is rated −40…85 °C [D].'],
        ['Relative humidity', '5', '—', '85', '%', '[D] Omron G5RL; non-condensing.'],
        ['Voltage on J3 (flashing only)', '4.75', '5.0', '5.25', 'V', 'VBUS from the USB-serial adapter.'],
    ], [3.6, 0.8, 0.9, 0.8, 0.9, 5.6]))
    A(Paragraph('2.3 Electrical characteristics', sH2))
    A(P('Unless otherwise noted, at 25 °C and 115 VAC.', sSmall))
    A(table([
        ['Parameter', 'Symbol / condition', 'Min.', 'Typ.', 'Max.', 'Unit', 'Source'],
        ['<b>Power supply</b>', '', '', '', '', '', ''],
        ['5 V rail voltage', 'V<sub>5V</sub>, PS1 output', '—', '5.0', '—', 'V', '[D]'],
        ['5 V ripple and noise', 'PS1 at full load', '—', '—', '100', 'mVpp', '[D]'],
        ['Available current on 5 V', 'I<sub>PS1</sub>', '—', '—', '600', 'mA', '[D]'],
        ['3.3 V rail voltage', 'V<sub>3V3</sub>, 0–0.8 A, full T<sub>j</sub>', '3.201', '3.300', '3.399', 'V', '[D]'],
        ['U1 dropout', 'I<sub>OUT</sub> = 0.8 A', '—', '1.1', '1.3', 'V', '[D]'],
        ['Available regulation headroom', 'V<sub>5V</sub> − V<sub>3V3</sub>', '—', '1.7', '—', 'V', '[C]'],
        ['ESP8266EX current, average', 'connected to Wi-Fi', '—', '80', '—', 'mA', '[D]'],
        ['ESP8266EX current, transmitting', '802.11b, 11 Mbps, +17 dBm', '—', '170', '—', 'mA', '[D]'],
        ['K1 coil current', '5 V', '—', '80', '—', 'mA', '[D] ±10 %'],
        ['U4 supply current', 'I<sub>CC</sub>, 5 V', '—', '10', '14', 'mA', '[D]'],
        ['Total load on the 5 V rail', 'relay closed + continuous TX', '—', '≈ 285', '—', 'mA', '[C] 48 % of PS1'],
        ['U1 dissipation', 'average / TX peak', '—', '0.16 / 0.31', '—', 'W', '[C]'],
        ['Power drawn from mains', 'relay open / closed', '—', '≈ 0.8 / 1.4', '—', 'W', '[E] PS1 η ≥ 72 % [D] + mains sense'],
        ['<b>Output (relay K1)</b>', '', '', '', '', '', ''],
        ['Contact configuration', '—', 'SPST-NO (1 NO), switches the line conductor', '', '', '', ''],
        ['Load current, board limit', 'resistive, rms', '—', '—', '10', 'A', '[C]'],
        ['Contact rated current', '250 VAC resistive', '—', '—', '16', 'A', '[D]'],
        ['Motor load (UL, 40 °C)', '1/2 HP 120 VAC; 60 LRA / 10 FLA 250 VAC', '6,000', '—', '—', 'ops', '[D]'],
        ['Contact resistance', '1 A, 5 VDC, initial', '—', '—', '100', 'mΩ', '[D]'],
        ['Operate time', '—', '—', '—', '15', 'ms', '[D]'],
        ['Release time', 'without diode; D1 extends it', '—', '—', '5', 'ms', '[D]'],
        ['Coil must-operate / must-release voltage', '% of 5 V', '≥ 0.5 V', '—', '≤ 3.5 V', 'V', '[D] 70 % / 10 %'],
        ['Voltage across the coil', '5 V − V<sub>CE(sat)</sub>', '—', '≈ 4.8', '—', 'V', '[C]'],
        ['Electrical endurance', '16 A, 250 VAC resistive, 1,800 ops/h', '50,000', '—', '—', 'ops', '[D]'],
        ['Mechanical endurance', '18,000 ops/h', '10<super>7</super>', '—', '—', 'ops', '[D]'],
        ['<b>Sensing</b>', '', '', '', '', '', ''],
        ['Mains-loss detection', 'no pulse on GPIO14 (firmware)', '—', '—', '40', 'ms', '[C]'],
        ['U3 LED current', 'peak, 132 VAC', '—', '≈ 2', '—', 'mA', '[C]'],
        ['R10, R11 dissipation (each)', '132 VAC; 1 W parts', '—', '93', '—', 'mW', '[C]'],
        ['Current sensing range', 'U4 ACS724KMATR-20AB', '−20', '—', '20', 'A', '[D]'],
        ['U4 sensitivity', 'V<sub>IOUT</sub> around V<sub>CC</sub>/2', '—', '100', '—', 'mV/A', '[D]'],
        ['Scale at the ESP8266 ADC', 'R14/R15 divider, ÷ 5.7', '—', '17.5', '—', 'mV/A', '[C]'],
        ['U4 total output error', 'I<sub>P</sub> = 20 A, 25–125 °C', '−2.5', '±1', '2.5', '%', '[D]'],
        ['Current reading update', '100 reads × 23 ms, RMS', '—', '2.3', '—', 's', '[C]'],
        ['<b>Isolation</b>', '', '', '', '', '', ''],
        ['Mains ↔ SELV copper clearance', 'GND pours / tracks and pads', '4.50 / 5.77', '—', '—', 'mm', '[M] both sides'],
        ['Between mains nets', 'except the pairs in §5.2', '2.13', '—', '—', 'mm', '[M]'],
        ['Relay input ↔ output creepage', 'L_IN ↔ L_OUT, around the slots', '3.02', '—', '—', 'mm', '[M]'],
        ['Mains copper ↔ board edge', 'outer edge and slots', '0.50', '—', '—', 'mm', '[M] U4 primary copper'],
        ['K1 coil ↔ contact', 'clearance / creepage', '8 / 8', '—', '—', 'mm', '[D] reinforced'],
        ['Coil ↔ contact dielectric strength', '1 min, 50/60 Hz', '6,000', '—', '—', 'VAC', '[D]'],
        ['Coil ↔ contact impulse', '1.2 × 50 µs', '10', '—', '—', 'kV', '[D]'],
        ['PS1 input–output isolation', 'withstand voltage', '2,500', '—', '—', 'VAC', '[D] 2,500 or 3,000: the datasheet states both'],
        ['U3 input–output isolation', 'V<sub>ISO</sub>, 1 min', '5,000', '—', '—', 'Vrms', '[D]'],
        ['U4 primary ↔ signal pins', 'dielectric strength, 60 s', '4,800', '—', '—', 'Vrms', '[D]'],
    ], [3.5, 2.95, 0.95, 1.05, 0.95, 0.8, 1.85],
        extra=[('SPAN', (0, 1), (-1, 1)), ('BACKGROUND', (0, 1), (-1, 1), ACC2),
               ('SPAN', (0, 15), (-1, 15)), ('BACKGROUND', (0, 15), (-1, 15), ACC2),
               ('SPAN', (2, 16), (-1, 16)),
               ('SPAN', (0, 27), (-1, 27)), ('BACKGROUND', (0, 27), (-1, 27), ACC2),
               ('SPAN', (0, 36), (-1, 36)), ('BACKGROUND', (0, 36), (-1, 36), ACC2)]))
    A(Spacer(1, 6))
    A(table([
        ['Parameter (microcontroller and radio)', 'Condition', 'Value', 'Source'],
        ['SoC', '—', 'ESP8266EX, Xtensa L106 32-bit, 80/160 MHz', '[D]'],
        ['Operating voltage', '—', '2.5 … 3.6 V (3.3 V typ.)', '[D]'],
        ['Flash memory', 'ESP-12F module', '4 MB typ. (depends on module batch/vendor)', '[F]'],
        ['Band', '—', '2,412 … 2,484 MHz, 802.11 b/g/n (HT20)', '[D]'],
        ['Transmit power', '802.11b / g / n', '+20 / +17 / +14 dBm', '[D]'],
        ['Sensitivity', '11 Mbps CCK / 54 Mbps / MCS7', '−91 / −75 / −72 dBm', '[D]'],
        ['Logic levels', 'V<sub>IL</sub> / V<sub>IH</sub> / V<sub>OH</sub>', '≤ 0.25 V<sub>IO</sub> / ≥ 0.75 V<sub>IO</sub> / ≥ 0.8 V<sub>IO</sub>', '[D]'],
        ['Enable / reset delay', 'R1·C7 / R2·C8', 'τ = 0.47 ms (EN) / 0.1 ms (RST): EN rises after RST', '[C]'],
        ['ADC (TOUT)', 'load current', '10 bit, 0–1.0 V input', '[D]'],
    ], [3.6, 3, 5, 1]))
    A(Paragraph('2.4 Switching capacity by load type', sH2))
    A(P('The G5RL-1A-E-HR relay is designed for high-inrush loads, but the board limits the steady-state '
        'current to 10 A. For non-resistive loads, contact wear depends on the make inrush and on the break '
        'arc, so derating is recommended:'))
    A(table([
        ['Load type', 'Recommended steady current', 'At 120 VAC', 'Rationale'],
        ['Resistive (heater, heating element, oven)', '≤ 10 A', '≤ 1,200 W', '[C] Trace limit; 16 A contact [D].'],
        ['Incandescent / halogen lamp', '≤ 5 A', '≤ 600 W', '[D] UL TV-5 rating at 120 VAC (5 A steady, cold-filament inrush).'],
        ['LED drivers, switch-mode supplies (capacitive load)', '≤ 5 A', '≤ 600 W', '[E] The HR model is tested at 100 A peak [D]; margin is left for the sum of inrush peaks of several drivers.'],
        ['Refrigerator / freezer compressor (hermetic, single-phase)', '≤ 10 A running; ≤ 60 A locked rotor', '≤ 1/2 HP', '[D] UL rating of the G5RL-1A-E-HR: 1/2 HP at 120 VAC, 60 LRA / 10 FLA, 6,000 test operations. Use with the firmware compressor protection (§13.3); the RC snubber is fitted.'],
        ['Other motors, fans, transformers (inductive)', '≤ 10 A running', '≤ 1/2 HP', '[D] Same UL motor rating. The snubber also limits the arc at turn-off.'],
    ], [3.8, 2.4, 1.6, 6]))
    A(callout('note', 'The load is not protected by F1',
              'F1 (T1A) only protects the PS1 supply. The OUT terminal must be protected upstream by a '
              'circuit breaker or fuse of <b>10 A maximum</b>. For a compressor it must ride through the 35–55 A '
              'start: a C-curve breaker (a B curve can trip at 30–50 A) or a North American thermal-magnetic '
              'breaker. An on-board fuse would not do: its breaking capacity (35 A for F1 [D]) is far below the '
              'short-circuit current of a mains outlet.'))
    A(Paragraph('2.5 Mechanical and environmental characteristics', sH2))
    A(table([
        ['Parameter', 'Value', 'Source'],
        ['Board dimensions', '66.5 × 63.5 mm, R2 mm corners; 7.6 × 25.7 mm cut-out in the top-right corner under the antenna; three 1 mm routed isolation slots next to J1 and K1', '[M]'],
        ['Thickness / material', '1.6 mm, FR-4, 2 layers, 35 µm (1 oz) copper on both sides', '[M]'],
        ['Height above the top side', '≈ 16 mm (relay 15.7 mm max.; HLK-PM01 15 mm; C1 11 mm)', '[D]'],
        ['Height below the board', '3.3 mm (longest THT leads, PS1, on the 3D model)', '[M]'],
        ['Mounting holes', '2 × Ø2.2 mm (M2) at (51.2; 47.6) and (63.9; 53.4) mm from the top-left corner; head or washer ≤ Ø5 mm', '[M]'],
        ['Terminal block J1', '3 poles, 5.08 mm pitch, 250 V / 18 A, wire entry towards the board edge', '[F]'],
        ['Relay weight', '≈ 10 g', '[D]'],
        ['Vibration (relay)', '10–55 Hz, 1.5 mm double amplitude', '[D]'],
        ['Shock (relay)', '100 m/s² malfunction; 1,000 m/s² destruction', '[D]'],
    ], [3, 8, 1]))
    A(fig(mech_drawing(), 'Figure 3. Mechanical drawing and interface elements (top view, dimensions in mm). '
          'Red outlines: mains zone; blue: low voltage; black: parts that cross the isolation barrier (PS1, K1, U3, U4). '
          'The antenna area is drawn from the ESP-12F footprint outline; the board is cut out below it.'))
    A(PageBreak())

    # ---- 3. Functional description
    A(Paragraph('3. Functional description', sH1))
    A(Paragraph('3.1 Mains input and protection', sH2))
    A(P('The line conductor enters through J1-3 (<b>L</b>, net <font face="Mono">L_LINE</font>) and the neutral '
        'through J1-1 (<b>N</b>). L first crosses the 0.85 mΩ primary of current sensor U4 and becomes '
        '<font face="Mono">L_IN</font>, so U4 sees exactly the load current. From <font face="Mono">L_IN</font> two '
        'paths leave: the load path, which goes to the K1 common contact and from its NO contact to J1-2 '
        '(<b>OUT</b>, net <font face="Mono">L_OUT</font>), and the supply path, which goes through fuse F1 '
        '(net <font face="Mono">L_F</font>) to PS1, varistor RV1 and the mains-sense resistors R10/R11. RV1 sits '
        'between <font face="Mono">L_F</font> and N, i.e. <i>after</i> the fuse.'))
    E(bullets([
        '<b>Why RV1 is after F1.</b> Under a sustained overvoltage (e.g. 230 V connected by mistake) the varistor conducts continuously. This way the fuse opens, instead of the varistor overheating with no current limit.',
        '<b>Why F1 is a T1A time-lag fuse.</b> It is the external fuse Hi-Link recommends for the HLK-PM01 (1 A / 250 VAC slow-blow). The supply draws an inrush current when charging its input capacitor: ≤ 10 A, about 0.2 A²s assuming 2 ms, 3.5 % of the 5.77 A²s melting I²t of the MTS1100A [D].',
        '<b>Why the load does not go through F1.</b> The load current (up to 10 A, 35–55 A at a compressor start) has nothing to do with the supply current (tens of mA). Its protection belongs to the installation (§2.4).',
        '<b>Why U4 is before the F1 branch.</b> Its primary is in series with everything that leaves L, so a welded or leaking contact is seen as current with the relay open. The supply branch adds a few tens of mA at most, far under the 1 A welded-contact threshold.',
    ]))
    A(Paragraph('3.2 Isolated supply and regulation', sH2))
    A(P('PS1 (Hi-Link HLK-PM01) converts mains into isolated 5 V. The 5 V rail feeds the relay coil, current '
        'sensor U4 and the linear regulator U1 (AMS1117-3.3), which generates the 3.3 V for the ESP-12F.'))
    A(table([
        ['Component', 'Value', 'Function'],
        ['C1', '220 µF 16 V aluminium electrolytic (Nippon Chemi-Con KYA, 5000 h at 105 °C)', '5 V energy reservoir: absorbs the current step when the relay closes (80 mA) and the transmit peaks. 100–220 µF is the range Hi-Link recommends at the HLK-PM01 output; more can upset its start-up.'],
        ['C12', '100 nF', 'U4 supply decoupling, next to its VCC pin.'],
        ['C2 · C3', '22 µF X5R 0805 · 100 nF', 'U1 input: stability and fast response.'],
        ['C4 · C6', '22 µF X5R 0805 · 100 nF', 'U1 output. The AMS1117 needs ≥ 22 µF at its output to be stable.'],
        ['C9 · C5', '10 µF X5R 0603 · 100 nF', 'Next to the ESP-12F VCC pin (combination recommended by Espressif). C4 is ~25 mm of trace away and cannot cover the transmit edges.'],
    ], [1.6, 3.4, 8]))
    A(P('<b>LDO selection rationale.</b> With 5 V in and 3.3 V out there is 1.7 V of headroom, above the '
        'AMS1117 dropout (1.1 V typ. at 0.8 A [D]). Average dissipation is (5 − 3.3) V × 80 mA ≈ '
        '0.14 W; with θ<sub>JA</sub> ≈ 90 °C/W the junction temperature rise is about 13 °C (26 °C at transmit '
        'peak). A switching converter would save ~0.1 W, but would add noise next to the radio and more parts.'))
    A(Paragraph('3.3 Microcontroller and boot configuration', sH2))
    A(P('The ESP8266EX samples three strapping pins on the rising edge of reset to decide where to boot from. '
        'The on-board resistors select normal boot from flash; SW1 forces UART flashing mode.'))
    A(table([
        ['Pin', 'Net', 'Components', 'Level at boot', 'Effect'],
        ['GPIO15', '/GPIO15', 'R5 10 k to GND', '0', 'Must be 0 to boot from flash or UART.'],
        ['GPIO2', '/GPIO2', 'R4 10 k to 3V3', '1', 'Must be 1.'],
        ['GPIO0', '/GPIO0', 'R3 10 k to 3V3; SW1 to GND; J3-5', '1 (0 with SW1)', '1 = boot from flash; 0 = UART flashing mode.'],
        ['EN (CH_PD)', '/EN', 'R1 10 k to 3V3; C7 47 nF to GND', '↑ with τ = 0.47 ms', 'Enables the chip once VCC has settled.'],
        ['RST', '/RST', 'R2 10 k to 3V3; C8 10 nF; SW2 to GND; J3-6', '↑ with τ = 0.1 ms', 'External reset; SW2 restarts the module.'],
    ], [1.4, 1.4, 3.6, 1.8, 4.6]))
    A(P('The RC delay on EN and RST follows the Espressif power-up sequence: EN and RST must rise '
        'after VDD33 (t<sub>3</sub>, t<sub>5</sub> ≥ 0.1 ms [D]). Without capacitors, a slow ramp of the '
        '3.3 V rail can leave the chip in an undefined state.'))
    A(Paragraph('3.4 Relay driver', sH2))
    A(P('GPIO5 (net <font face="Mono">/RELAY</font>) drives the base of Q1 (SS8050, NPN) through R6 (1 kΩ). '
        'Q1 switches the low side of the coil (<font face="Mono">/COIL_N</font>); the other end is at +5 V. '
        'D1 (1N4148W) recirculates the coil current when Q1 turns off and clamps its collector to '
        '≈ 5.7 V. R7 (10 kΩ) holds the base at GND while GPIO5 is high-impedance (reset, boot, '
        'flashing): the relay <b>cannot close</b> until the firmware commands it.'))
    A(table([
        ['Quantity', 'Calculation', 'Result'],
        ['Coil current', '5 V / 62.5 Ω', '80 mA'],
        ['Base current (V<sub>OH</sub> = 3.3 V)', '(3.3 − 0.75) / 1 k − 0.75 / 10 k', '2.48 mA'],
        ['Base current (V<sub>OH</sub> min. = 2.64 V)', '(2.64 − 0.75) / 1 k − 0.75 / 10 k', '1.82 mA'],
        ['Forced β (worst case)', '80 mA / 1.82 mA', '≈ 44 → saturation with ample margin (SS8050 h<sub>FE</sub> ≫ 44)'],
        ['Total GPIO5 current', 'I<sub>B</sub> + I<sub>D2</sub> ≈ 2.5 + 1.4', '≈ 3.9 mA (< 12 mA [D])'],
    ], [3.3, 4.7, 5]))
    A(P('With a plain parallel diode the coil current decays slowly and the contact opens somewhat later than '
        'the 5 ms in the datasheet (not measured). For a 10 A AC load this is acceptable; a zener in series '
        'with D1 would speed up release at the cost of more voltage on Q1.', sBody))
    A(Paragraph('3.5 Indicators and push buttons', sH2))
    A(table([
        ['Ref.', 'Element', 'Connection', 'Logic', 'Notes'],
        ['D2', 'Red "relay" LED', 'GPIO5 → D2 → R8 1 k → GND', 'Active high', 'In parallel with the driver: on = close command issued. ≈ 1.4 mA [E].'],
        ['D3', 'Blue "Wi-Fi" LED', 'GPIO4 → R9 100 Ω → D3 → GND', 'Active high', 'Meaning defined by the firmware. Current ≈ 4–7 mA, depends on the blue LED V<sub>F</sub> [E].'],
        ['SW1', 'TS-1187A push button', 'GPIO0 ↔ GND', 'Active low', 'Local switching in service; held during reset = flashing mode.'],
        ['SW2', 'TS-1187A push button', 'RST ↔ GND', 'Active low', 'Module reset.'],
    ], [0.8, 2.3, 3.6, 1.6, 5]))
    A(Paragraph('3.6 Mains-loss sensor', sH2))
    A(P('R10 and R11 (2 × 47 kΩ, 2512, 1 W) feed the LED of optocoupler U3 (EL817) from <font face="Mono">L_F</font> '
        'to N; D4 (1N4148W), antiparallel to the LED, carries the negative half-cycle and limits the reverse '
        'voltage on the LED to about 0.7 V (the EL817 LED tolerates 6 V [D]). On every positive half-cycle the U3 '
        'transistor pulls <font face="Mono">/MAINS_SENSE</font> (GPIO14, R12 10 kΩ to 3.3 V) low. C11 (10 nF) with '
        'R12 forms a 100 µs filter: it removes spikes coupled from relay and compressor switching without '
        'touching the mains pulses, which last milliseconds.'))
    E(bullets([
        '<b>Why it is needed.</b> The HLK-PM01 rides through cuts of a few hundred milliseconds without resetting the ESP-12F. Without the sensor, the compressor would restart as soon as mains returns, against head pressure, and stall. With it, the firmware releases the relay within 40 ms of the last missing pulse and restarts the 5 min delay.',
        '<b>Ratings.</b> At 132 VAC: about 2 mA peak in the LED and 93 mW in each resistor (9 % of 1 W). Two resistors in series share the voltage: each sees about 93 V peak, under its 200 V working voltage [C].',
        '<b>Failure mode.</b> If the sensor stops sending pulses while the ESP-12F stays powered for more than 2 s (which a real outage cannot do), the firmware treats it as failed, falls back to the timing-only protection and reports <font face="Mono">mains.failed</font>.',
    ]))
    A(Paragraph('3.7 Load-current sensor', sH2))
    A(P('U4 (Allegro ACS724KMATR-20AB-T) is a Hall-effect sensor: the load current flows through a 0.85 mΩ copper '
        'primary inside the package (pins 1–8) and the signal side (pins 9–16) is isolated from it (4.8 kVrms, '
        '8.2 mm creepage inside the package [D]). Its output is 2.5 V at 0 A and changes by 100 mV/A over ±20 A. '
        'R14 (47 kΩ) and R15 (10 kΩ) divide it by 5.7 to fit the 0–1.0 V ESP8266 ADC (0.09–0.79 V over the full '
        'range), and C13 (10 nF) filters it at about 1.9 kHz.'))
    E(bullets([
        '<b>Dissipation in the primary.</b> 85 mW and 8.5 mV of drop at 10 A. A compressor start (35–55 A for a few hundred milliseconds) costs a few watts during that time.',
        '<b>Copper around U4.</b> Solid <font face="Mono">L_LINE</font> and <font face="Mono">L_IN</font> zones on both layers around pins 1–8, stitched with vias, spread the load current and the package heat.',
        '<b>What it cannot measure.</b> The start peak saturates at 20 A, so only the running current is measured; a locked rotor reads about 15–19 A. There is no voltage measurement: the power shown is apparent power at 120 V nominal.',
        '<b>Firmware reading.</b> One ADC read every 23 ms (never in bursts, which disturb the ESP8266 radio) and the RMS of the AC part every 100 reads (2.3 s), so the sensor offset cancels. The nominal scale (±5 %) must be checked against a clamp meter (Appendix C).',
    ]))
    A(Paragraph('3.8 Load snubber and isolation slots', sH2))
    A(P('R13 (100 Ω, 2512, 1 W) and C10 (100 nF X2, 310 VAC film) are in series between N and '
        '<font face="Mono">L_OUT</font>, i.e. across the load. When the contact opens on the compressor\'s inductive '
        'current, that current flows into C10 instead of forcing an arc across the contact, which reduces contact '
        'erosion and radiated noise. With the relay closed the snubber draws 4.5 mA (2 mW in R13) at 120 VAC 60 Hz; '
        'when the contact closes, C10 charges through R13 with about 1.7 A peak and 1.4 mJ [C].'))
    A(P('Because the snubber is across the load and not across the contact, there is <b>no leakage to the load '
        'with the relay open</b>, and three 1 mm routed slots can really separate the relay output from its input: '
        'on both sides of the J1 OUT pin and between the K1 contact columns. The surface path between '
        '<font face="Mono">L_IN</font> and <font face="Mono">L_OUT</font> is at least 3.02 mm (DRC creepage rule ≥ 3 mm).'))
    A(PageBreak())

    # ---- 4. Connectors and pin assignment
    A(Paragraph('4. Connectors and pin assignment', sH1))
    A(Paragraph('4.1 J1 — Mains terminal block', sH2))
    A(table([
        ['Pin', 'Label', 'Net', 'Function', 'Recommended wire size'],
        ['1', 'N', '/N', 'Neutral for PS1, the mains sensor and the snubber. The load neutral is joined off-board (§11.3).', '0.75–1.5 mm² [E]'],
        ['2', 'OUT', '/L_OUT', 'Switched line to the load', '1.5 mm² (≈ 14 AWG) for 10 A [E]'],
        ['3', 'L', '/L_LINE', 'Input line (from the circuit breaker), through U4 to K1', '1.5 mm²'],
    ], [0.7, 1, 1.3, 5, 4]))
    A(P('KANGNEX WJ500V-5.08-3P terminal block (250 V / 18 A) [F]. The wire entry faces the bottom edge of the '
        'board. Use copper conductors; for stranded wire, use ferrules of the right size.', sBody))
    A(Paragraph('4.2 J3 — Programming (2×3, 2.54 mm pitch)', sH2))
    jt = Table([
        [P('<b>IO0</b><br/>pin 5', sCell), P('<b>TX</b><br/>pin 3', sCell), P('<b>GND</b><br/>pin 1 ■', sCell)],
        [P('<b>RST</b><br/>pin 6', sCell), P('<b>RX</b><br/>pin 4', sCell), P('<b>5V</b><br/>pin 2', sCell)],
    ], colWidths=[22 * mm] * 3, rowHeights=[12 * mm] * 2)
    jt.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.8, INK), ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fafafa')),
                            ('BACKGROUND', (2, 0), (2, 0), colors.HexColor('#ffe9a8'))]))
    jdesc = table([
        ['Pin', 'Signal', 'Connect to adapter'],
        ['1 (square)', 'GND', 'GND'],
        ['2', '+5 V (input)', '5 V / VBUS'],
        ['3', 'ESP TXD', 'adapter RX'],
        ['4', 'ESP RXD', 'adapter TX'],
        ['5', 'GPIO0', 'GND to flash (or use SW1)'],
        ['6', 'RST', 'optional (or use SW2)'],
    ], [1.3, 1.6, 2.6])
    wrap = Table([[jt, jdesc]], colWidths=[75 * mm, W_FULL - 75 * mm])
    wrap.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    jdesc._argW = [w * (W_FULL - 75 * mm) / W_FULL for w in jdesc._argW]
    A(wrap)
    A(P('Top view, with the board oriented as in Figure 3 (matches the silkscreen label). '
        'TX/RX are <b>3.3 V</b> lines: the adapter must use 3.3 V logic even though the board is powered '
        'from its 5 V.', sSmall))
    A(callout('danger', 'Use J3 only with the board disconnected from mains',
              'J3 is in the SELV zone, but an insulation failure in PS1 or K1 would bring it to mains potential, '
              'and through the adapter the computer as well. Never connect anything to J3 while mains is connected to J1.'))
    A(Paragraph('4.3 ESP-12F pin assignment', sH2))
    A(table([
        ['Module pin', 'GPIO', 'Net', 'Direction', 'Use'],
        ['20', 'GPIO5', '/RELAY', 'Output', 'Relay K1 (via Q1) and LED D2. Active high.'],
        ['19', 'GPIO4', '/WIFI_LED', 'Output', 'LED D3. Active high.'],
        ['18', 'GPIO0', '/GPIO0', 'Input', 'Push button SW1 (active low, pull-up R3). Strapping pin.'],
        ['22', 'GPIO1 / TXD', '/TXD', 'Output', 'UART0 TX → J3-3. Firmware log at 115,200 bit/s.'],
        ['21', 'GPIO3 / RXD', '/RXD', 'Input', 'UART0 RX ← J3-4.'],
        ['17', 'GPIO2', '/GPIO2', '—', 'Pull-up R4. Strapping pin. Usable by the firmware with care (on many ESP-12F modules it drives the on-module blue LED, active low [F]).'],
        ['16', 'GPIO15', '/GPIO15', '—', 'Pull-down R5. Strapping pin. Do not use.'],
        ['1 · 3', 'RST · EN', '/RST · /EN', 'Input', 'Reset (SW2, J3-6) and enable, with RC delays of 0.1 and 0.47 ms.'],
        ['5', 'GPIO14', '/MAINS_SENSE', 'Input', 'Mains sensor U3: low once per positive half-cycle (R12 10 k to 3V3, C11 10 nF).'],
        ['2', 'ADC (TOUT)', '/I_SENSE', 'Analog input', 'Load current from U4 through the R14/R15 divider (0–1.0 V).'],
        ['4, 6, 7', 'GPIO16, 12, 13', '—', '—', 'Not connected. Only reachable by soldering to the module castellations.'],
        ['9–14', 'GPIO6–11', '—', '—', 'Internal flash bus. <b>Do not use.</b>'],
    ], [1.5, 2.1, 1.8, 1.4, 6.4]))
    A(PageBreak())

    # ---- 5. Hardware design
    A(Paragraph('5. Hardware design', sH1))
    A(P('This section summarizes the engineering criteria that define the topology, layout and margins of the '
        'board. The full schematic is on the following page.'))
    A(Paragraph('5.1 Board partitioning', sH2))
    E(bullets([
        '<b>Top band (7 mm):</b> the mains-sense resistors R10/R11 and D4 on the left, optocoupler U3 straddling the mains / low-voltage boundary, then R12/C11 and the ADC divider R14/R15/C13 next to the ESP-12F TOUT pin.',
        '<b>Middle strip:</b> PS1 on the left and the ESP-12F rotated 270° on the right, with its antenna overhanging a 7.6 × 25.7 mm cut-out in the top-right corner (no FR-4 and no copper below it).',
        '<b>Bottom left, mains zone:</b> J1 on the bottom edge, U4 to its right under K1, F1, RV1 and the snubber R13/C10 above J1, and the K1 contacts. The three isolation slots sit between J1 OUT and its neighbours and between the K1 contact columns.',
        '<b>Bottom right, low voltage:</b> U1 and its capacitors, C1, relay driver, push buttons, LEDs, J3 and the two mounting holes.',
        '<b>GND planes</b> on both sides, kept ≥ 4.5 mm from all mains copper by a custom rule for pours (measured 4.50 mm). Tracks and pads keep the 4 mm rule (measured 5.77 mm, U4 primary copper to U4 pin 10).',
        '<b>Mounting holes</b> inside the low-voltage zone, with a Ø5 mm circle free of traces and signal vias (GND plane only), so a metal washer cannot damage a trace.',
        '<b>Single-sided assembly:</b> every part is on the top side; the bottom side only carries copper and the THT leads.',
    ]))
    A(Paragraph('5.2 Design and isolation rules', sH2))
    A(P('Custom rules in <font face="Mono">rele-esp12f.kicad_dru</font>, checked by the DRC with no violations. '
        'The measured values come from a DRC run with every limit raised, which reports the real minimum of each rule.', sBody))
    A(table([
        ['Rule', 'Value (measured)', 'Rationale'],
        ['Mains ↔ low voltage', '4.0 mm (5.77 mm)', 'Design distance between mains and SELV circuits, with no exceptions across the board.'],
        ['Low-voltage pours ↔ mains', '4.5 mm (4.50 mm)', '0.5 mm margin over the 4 mm rule, so etching tolerance cannot take a pour below 4 mm.'],
        ['Between mains nets', '2.0 mm (2.13 mm)', 'Functional insulation between 120 V conductors (L_LINE, L_IN, L_OUT, L_F, N, SNUB, OPTO_*).'],
        ['L_IN ↔ L_OUT and L_LINE ↔ L_OUT, creepage', '3.0 mm (3.02 / 5.47 mm)', 'Surface path between the relay input and output, lengthened by the slots.'],
        ['Mains copper ↔ board edge and slots', '0.5 mm (0.50 mm)', 'Manufacturing margin; the enclosure must still be insulating.'],
        ['OPTO_A ↔ N', '0.5 mm', 'U3 pins 1–2 are 0.76 mm apart; the LED and D4 clamp that pair to ≤ 1.2 V.'],
        ['L_LINE ↔ L_IN', '0.2 mm', 'The two ends of the 0.85 mΩ U4 primary, millivolts apart; U4 pins 4–5 are 0.67 mm apart.'],
        ['K1 coil ↔ contact', '8 mm (internal) / 20 mm between pads', 'G5RL reinforced insulation [D].'],
        ['SELV signal / power', '0.25–0.3 mm / 0.5–0.6 mm', 'Standard JLCPCB manufacturing capability.'],
    ], [3.6, 3.0, 7]))
    A(Paragraph('5.3 Power traces', sH2))
    A(P('The load current flows through L_LINE (J1-3 → U4), L_IN (U4 → K1) and L_OUT (K1 → J1-2). All three are '
        '2.5 mm traces <b>duplicated on both sides</b> and joined at the THT pads of J1 and K1; around the U4 pins '
        'they become solid zones on both layers. Per IPC-2221 (external layer, 35 µm), 2 × 2.5 mm carry ≈ 12 A '
        'with a 20 °C rise; at 10 A the expected rise is ≈ 12 °C [C]. The G5RL-1A-E is a high-capacity model: '
        'each contact comes out on <b>two</b> pins and Omron requires both to be used [D]; on the board each pair '
        'is joined by the power trace. N and L_F are 0.4–1.0 mm, enough for the tens of milliamps of the supply '
        'branch and the snubber.'))
    A(Paragraph('5.4 Radio frequency', sH2))
    A(P('The ESP-12F printed antenna overhangs a 7.6 × 25.7 mm cut-out in the top-right corner, so there is '
        'neither copper nor FR-4 below it, as the Espressif hardware design guidelines recommend: the base-board '
        'dielectric would detune the antenna and add loss. Only the module ground area sits on the board, and its '
        'feed point is at the edge of the cut-out. J3 is ≈ 10 mm from the antenna. In the installation, the '
        'enclosure and wiring must not cover that area (§11.2).'))
    A(Paragraph('5.5 Copper views', sH2))
    two = Table([[RLImage(a['top'], width=W_FULL / 2 - 6, height=(W_FULL / 2 - 6) * Image.open(a['top']).size[1] / Image.open(a['top']).size[0]),
                  RLImage(a['bot'], width=W_FULL / 2 - 6, height=(W_FULL / 2 - 6) * Image.open(a['bot']).size[1] / Image.open(a['bot']).size[0])]],
                colWidths=[W_FULL / 2, W_FULL / 2])
    two.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER')]))
    A(KeepTogether([two, Paragraph('Figure 4. Left: top copper (F.Cu) with silkscreen. Right: bottom copper '
                                   '(B.Cu) seen from below (mirrored). The wide traces in the mains zone are '
                                   'L_LINE, L_IN and L_OUT, duplicated on both sides; the white bars are the slots.', sCap)]))
    A(Paragraph('5.6 Manufacturing and assembly', sH2))
    E(bullets([
        'Goal: fully assembled board from JLCPCB; all 45 parts, SMD and THT, are soldered at the factory on the top side only (THT by wave or selective soldering). No part is left for hand soldering (MH1 and MH2 are just holes).',
        'Files in <font face="Mono">fabrication/</font>: gerbers and drill files (12 files), <font face="Mono">BOM_JLCPCB.csv</font> (28 lines) and <font face="Mono">CPL_JLCPCB.csv</font> (45 parts), packaged in <font face="Mono">gerbers_JLCPCB.zip</font> together with the CPL. The three slots are 1 mm routed cut-outs on Edge.Cuts.',
        'The CPL uses the <b>pad center</b>, not the body center: this is the reference JLCPCB uses. On U2 the antenna offsets the body (X = 149.65 mm); K1 is placed at the center of its 6 pads.',
        'CPL rotation = KiCad rotation for every part except K1 (KiCad 270°, CPL 180°). The v3.1 boards came back correctly assembled with that rule (U1, U2, Q1, J3 included). U4 is new and its rotation has not been through an order yet.',
        'Drill sizes matched to the real parts: J1 Ø1.5 mm and RV1 Ø1.0 mm, to give insertion and wave-soldering clearance. Copper pads are unchanged, so isolation distances are too.',
        'Before paying, check in the JLCPCB viewer that U2 and K1 sit on their pads, that the J1 wire entry faces the edge, that J3 pin 1 lands on the square pad (GND), that U3 pin 1 (dot) is on the pad next to D4 and D4\'s cathode band faces U3 pin 1, that U4 pin 1 is at the top left next to K1, and that every BOM line has a part selected. Tick <i>Confirm Parts Placement</i>.',
    ]))
    A(NextPageTemplate('landscape'))
    A(PageBreak())
    # landscape schematic
    lw = landscape(A4)[0] - 2 * 14 * mm
    A(Paragraph('5.7 Schematic', sH2))
    im = Image.open(a['sch'])
    iw, ih = im.size
    hmax = landscape(A4)[1] - 2 * 18 * mm - 30
    w = min(lw, hmax * iw / ih)
    A(RLImage(a['sch'], width=w, height=w * ih / iw))
    A(Paragraph('Figure 5. Full schematic (rele-esp12f.kicad_sch, exported with kicad-cli 10.0.5).', sCap))
    A(NextPageTemplate('normal'))
    A(PageBreak())

    # ---- 6. BOM
    A(Paragraph('6. Bill of materials', sH1))
    A(P('Generated from <font face="Mono">fabrication/BOM_JLCPCB.csv</font> when this document is built, so it '
        'always matches the file sent to JLCPCB. All parts are mounted on the top side.'))
    with open(os.path.join(PRJ, 'fabrication', 'BOM_JLCPCB.csv'), newline='', encoding='utf-8') as fh:
        bom = list(csv.DictReader(fh))
    rows = [['Ref.', 'Qty', 'Value / part', 'Footprint', 'LCSC']]
    n_parts = 0
    for r in bom:
        refs = [x.strip() for x in r['Designator'].split(',')]
        n_parts += len(refs)
        rows.append([', '.join(refs), str(len(refs)), r['Comment'], r['Footprint'].replace('_', ' '), r['LCSC Part #']])
    A(table(rows, [2.2, 0.7, 5.6, 4.2, 1.5]))
    assert n_parts == 45, f'BOM has {n_parts} parts: update the part count in the cover and §5.6'
    A(P(f'Total: {n_parts} assembled parts ({len(bom)} BOM lines) plus 2 mounting holes (MH1, MH2: M2, no part).', sSmall))

    # ---- 7. Verification
    A(Paragraph('7. Design verification', sH1))
    A(table([
        ['Check', 'Tool', 'Result', 'Comment'],
        ['DRC (design rules)', 'kicad-cli 10.0.5, zones refilled', '0 errors · 0 unconnected · 32 warnings', '23 footprints that differ from the library (adjusted J1/RV1 drills, custom 3D models; pads otherwise identical). 9 silkscreen items clipped by the edge (PS1/J1 at the rounded corners, U2 outline over the antenna cut-out).'],
        ['ERC (schematic)', 'kicad-cli 10.0.5', '0 errors · 7 warnings', 'Embedded symbols that differ from the KiCad 10 library; their pinout was checked against the datasheets.'],
        ['Schematic ↔ PCB parity', 'kicad-cli 10.0.5', '0 differences', ''],
        ['Isolation distances', 'DRC with every limit raised', 'See §5.2', 'Mains ↔ low voltage ≥ 4.50 mm (pours) and ≥ 6.55 mm (tracks and pads), both sides.'],
        ['Deterministic gate', 'kicad-verify', 'PASS, 0 failures', 'Pinout against the datasheets, mounting holes against the enclosure, isolation barriers, fab capabilities, and consistency of the Gerbers, drill files, BOM and CPL with the board.'],
        ['Independent reviews', 'Three adversarial reviews', 'Findings fixed', 'Including the CPL rotations, C1 life, enclosure airflow and three firmware fixes (1.6.1).'],
        ['Enclosure fit', 'FreeCAD, board STEP', '0 mm³ interference', 'Base and lid against the 103 solids of the assembled board.'],
        ['Firmware', 'PlatformIO', f'{FW_REV} builds', 'Native unit tests of the compressor guard and the ESP-NOW protocol exist; they were not re-run for this edition (Appendix C).'],
    ], [2.6, 2.6, 2.8, 5.6]))
    A(callout('note', 'Pending validation on a physical board (bench test before installation)', [
        'Boot and switching with mains connected; 5 V and 3.3 V rails, ripple during transmission and when the relay switches.',
        'Mains-loss detection: a cut of a few hundred milliseconds must release the relay and restart the 5 min delay.',
        'Current reading against a clamp meter at 1, 5 and 10 A; welded-contact alarm silent after normal openings.',
        'Compressor start on the real appliance; temperature of U4, K1, J1 and the power traces at full load inside the enclosure.',
        'Wi-Fi range inside the final enclosure; dielectric strength test between J1 and J3.']))
    A(PageBreak())

    # ======================= PART II
    A(Spacer(1, 60 * mm))
    A(Paragraph('Part II', sPart))
    A(P('<font size="15" color="#5b6b7a">User guide</font>', S('x2', leading=22)))
    A(Spacer(1, 6))
    A(P('Installation, configuration, operation and maintenance of the rele-esp12f module.', sBodyL))
    A(PageBreak())

    # ---- 8. Safety
    A(Paragraph('8. Safety', sH1))
    A(callout('danger', 'DANGER — Mains voltage: risk of death by electric shock', [
        'Installation must be carried out by a qualified person, in accordance with local electrical regulations.',
        'Switch off the supply at the panel and verify the absence of voltage before touching the board or the wiring.',
        'With mains connected, the left half of the board (J1, U4, F1, RV1, R13/C10, PS1 input, K1 contacts) and the left part of the top band (R10, R11, D4, U3 input) are at mains potential. Do not touch the board while it is operating.',
        'The board must always be installed inside an <b>insulating</b> enclosure that prevents contact with any part of it.',
        'Never connect the USB-serial adapter to J3 while the board is connected to mains.']))
    A(callout('caution', 'CAUTION — Intended use', [
        'For 110–120 VAC mains only. At 230 VAC varistor RV1 conducts and is destroyed (and F1 opens). For 230 V the design must be reviewed (RV1, R10/R11, firmware nominal voltage).',
        'Maximum load 10 A running current, compressor ≤ 1/2 HP; less for other load types (§2.4). Protect the line upstream with a circuit breaker of 10 A maximum, C curve for a compressor.',
        'The relay only interrupts the line conductor. With the relay open, the load remains connected to neutral: to work on the load, switch off at the panel.',
        '<b>Protective earth does not pass through the board or the enclosure.</b> A refrigerator is class I: join its earth conductor straight from the supply to the appliance, outside the enclosure (for example with a lever connector in the junction box).',
        'Connect L and N as marked. If they are swapped, the relay interrupts the neutral and the appliance stays live while "off".',
        'Do not use in safety applications, medical equipment, systems whose failure could harm people, or outdoors without a suitable enclosure.',
        'The assembly is not certified. Its use is the responsibility of the installer.']))
    A(Paragraph('8.1 Board symbols and labels', sH2))
    A(table([
        ['Silkscreen label', 'Meaning'],
        ['DANGER: 110 VAC', 'Marks the mains zone.'],
        ['N · OUT · L (next to J1)', 'Neutral, switched output, input line.'],
        ['IO0 TX GND / RST RX 5V (next to J3)', 'Programming header pinout.'],
        [f'rele-esp12f {HW_REV}', 'Hardware revision identifier.'],
    ], [4, 8]))

    # ---- 9. Required material
    A(Paragraph('9. Required material', sH1))
    A(table([
        ['For', 'Material'],
        ['First flashing', 'USB-serial adapter with <b>3.3 V</b> logic and a 5 V output (CH340, CP2102, FT232…, or an ESP32-S3 DevKitC-1 held in reset); 4 female dupont wires; PC with PlatformIO (or esptool and a <font face="Mono">firmware.bin</font>).'],
        ['Enclosure', 'The project enclosure (<font face="Mono">enclosure/</font>, printed in PETG or ASA/ABS; flame-retardant material or an approved junction box for a permanent installation), 2 × M2×6 self-tapping screws for the board, 4 × M3×12 for the lid, 1 cable tie.'],
        ['Installation', '1.5 mm² copper wire (or the size required by the installation); ferrules for stranded wire; lever connectors for the load neutral and the earth; 3 mm flat screwdriver; voltage tester.'],
        ['Line protection', 'Circuit breaker of 10 A maximum (C curve for a compressor), dedicated or shared with the load.'],
    ], [2.6, 10]))
    A(PageBreak())

    # ---- 10. First flashing
    A(Paragraph('10. First firmware flashing', sH1))
    A(P(f'The board is designed for the project firmware (SmartRele {FW_REV}, folder <font face="Mono">firmware/</font>, '
        'PlatformIO with the Arduino core for ESP8266). The first flashing is done through J3 with the board '
        '<b>disconnected from mains</b>; later updates go over Wi-Fi (OTA) or from LoadPilot over ESP-NOW.'))
    A(Paragraph('10.1 Adapter connection', sH2))
    A(table([
        ['USB-serial adapter', '→', 'Board J3'],
        ['GND', '→', 'pin 1 · GND (square pad)'],
        ['5 V (VBUS)', '→', 'pin 2 · 5V'],
        ['TX', '→', 'pin 4 · RX'],
        ['RX', '→', 'pin 3 · TX'],
        ['(optional) GND on a separate wire', '→', 'pin 5 · IO0, instead of pressing SW1'],
    ], [5, 0.6, 6]))
    A(P('<b>Why 5 V and not 3.3 V.</b> The 3.3 V pin of a typical adapter supplies on the order of 50–100 mA, '
        'while the ESP8266 draws peaks of several hundred mA when calibrating the radio: flashing that way causes '
        'resets. With the USB 5 V (up to 500 mA) the board runs as in service, through its own regulator. Besides, '
        'feeding 3.3 V into the AMS1117 output would forward-bias its internal diode and load the whole 5 V rail. '
        'An ESP32-S3 DevKitC-1 can be the bridge: hold its EN at GND, use its "UART" USB port, and wire its TX to J3 TX '
        'and RX to J3 RX (the DevKit labels name the S3 pins; see <font face="Mono">firmware/README.md</font>).'))
    A(Paragraph('10.2 Entering flashing mode', sH2))
    E(steps([
        'With the board <b>disconnected from mains</b>, wire the adapter as in the table above and plug it into the PC.',
        'Press and hold <b>SW1</b> (IO0).',
        'Press and release <b>SW2</b> (RST).',
        'Release SW1. The ESP8266 now waits for data on the UART. The red LED stays off and the relay does not move.',
    ]))
    A(Paragraph('10.3 Flashing', sH2))
    A(code('''
cd firmware
pio run -e esp12f -t erase  --upload-port COM5      # repeat steps 2-4 first
pio run -e esp12f -t upload --upload-port COM5      # repeat steps 2-4 first
pio device monitor                                  # 115,200 bit/s: IP address and relay events
'''))
    A(P('Replace <font face="Mono">COM5</font> with the adapter port (on Linux, <font face="Mono">/dev/ttyUSB0</font>). '
        'Flashing mode must be entered again (steps 2–4) before each command, because this header has no DTR/RTS '
        'auto-reset circuit. If the upload fails at 460,800 bit/s, set <font face="Mono">upload_speed = 115200</font>. '
        'Without PlatformIO, the built image (<font face="Mono">.pio/build/esp12f/firmware.bin</font>) can be written '
        'with <font face="Mono">esptool.py --chip esp8266 write_flash 0x0 firmware.bin</font>. When done, press SW2.'))
    A(callout('caution', 'Third-party firmware (Tasmota, ESPHome, custom code)',
              'It runs on the board (pin assignment in §4.3: relay GPIO5, LED GPIO4, button GPIO0, mains sense '
              'GPIO14, current on the ADC), but it has <b>none of the compressor protection</b> of §13.3: it would '
              'restart a compressor against head pressure after a short cut or a quick off/on. Do not use it to drive '
              'a compressor. Any firmware must drive GPIO5 low first thing at boot.'))
    A(PageBreak())

    # ---- 11. Installation
    A(Paragraph('11. Installation', sH1))
    A(Paragraph('11.1 Wiring diagram', sH2))
    A(fig(wiring_diagram(), 'Figure 6. Typical wiring. The relay interrupts the line conductor to the load; the load '
          'neutral is joined to the supply neutral outside the board. The protective earth (PE) goes directly to the load.'))
    A(Paragraph('11.2 Mechanical mounting', sH2))
    E(bullets([
        'Use the project enclosure (<font face="Mono">enclosure/</font>: 77.5 × 74.5 × 28.5 mm, 101.9 × 84.7 mm with the mounting tabs and the strain-relief apron), or a <b>plastic</b> (non-metallic) enclosure with an IP rating suited to the location and at least 67 × 64 × 22 mm of inner space plus the wiring and its bend radius.',
        'Fix the board through holes MH1 and MH2 (M2) on standoffs of ≥ 5 mm: the longest THT leads (PS1) protrude 3.3 mm below the board. Do not pass screws through the board anywhere else.',
        'Use screws with a head or washer of Ø ≤ 5 mm: this is the trace-free diameter around each hole.',
        'Keep the antenna area (top-right corner, Figure 3) free of metal and wiring. If the enclosure goes inside a metal box, the Wi-Fi range will drop significantly.',
        'Keep the mains wiring physically away from J3 and the ESP-12F, and secure it with the cable tie on the enclosure apron: pulling the cable must never reach the terminal block.',
        'Do not block the ventilation slots: at 10 A the power traces, U4, the relay and the terminal block heat up.',
    ]))
    A(Paragraph('11.3 Electrical connection', sH2))
    E(steps([
        'Switch off the circuit at the panel and <b>verify the absence of voltage</b> with a suitable tester.',
        'Strip 6–7 mm of each conductor (or crimp ferrules on stranded wire) [E: verify with the terminal block datasheet].',
        'Connect the <b>line</b> coming from the circuit breaker to <b>L</b> (J1-3).',
        'Connect the <b>neutral</b> to <b>N</b> (J1-1). The load neutral is joined to the supply neutral off-board with a splice connector; J1 accepts a single conductor per pole [E].',
        'Connect the line wire going to the load to <b>OUT</b> (J1-2).',
        'Join the appliance earth (PE) straight to the supply earth, outside the enclosure.',
        'Tighten the J1 screws firmly (≈ 0.4–0.5 N·m, typical for 5.08 mm terminal blocks; check the KANGNEX datasheet [F]). Gently pull each wire to verify it.',
        'Check there are no loose strands or exposed copper outside the terminal block, and close the enclosure before applying power.',
    ]))
    A(Paragraph('11.4 Pre-commissioning checks', sH2))
    A(table([
        ['#', 'Check', 'Correct if…'],
        ['1', 'Firmware flashed and tested while powered from J3 (no mains)', 'The setup access point appears and the relay switches from the web page.'],
        ['2', 'J3 disconnected and free of wires', 'Nothing remains connected to the programming header.'],
        ['3', 'J1 polarity', 'L on the pole labeled "L", N on "N", load on "OUT". Earth straight to the load.'],
        ['4', 'Upstream protection', 'Circuit breaker ≤ 10 A on the line (C curve for a compressor).'],
        ['5', 'Enclosure closed', 'No part of the board is accessible.'],
        ['6', 'Power-up', 'The firmware boots in 1–3 s; the relay stays open for at least 5 min (compressor start-up delay), even if the last state was "on".'],
        ['7', 'First run with the load', 'After closing, the web page shows the current; with the relay open it reads below 1 A and no welded-contact alarm.'],
    ], [0.5, 5, 7]))
    A(PageBreak())

    # ---- 12. Configuration
    A(Paragraph('12. Configuration', sH1))
    A(P('The web interface is embedded in the firmware and is in Spanish (<i>Temporizador</i> = timer, '
        '<i>Rutina</i> = cyclic routine, <i>Ajustes</i> = settings). The full description and the REST API are in '
        '<font face="Mono">firmware/README.md</font>.'))
    A(Paragraph('12.1 Connecting to the Wi-Fi network', sH2))
    E(steps([
        'With no network configured, the board opens the access point <font face="Mono">SmartRele-XXXXXX</font> (password <font face="Mono">smartrele</font>); the blue LED blinks at 2 Hz. XXXXXX is the chip ID.',
        'Join it from a phone. The setup page opens by itself; if it does not, browse to <font face="Mono">http://192.168.4.1</font>.',
        'Under <i>Ajustes</i>, set an <b>admin password</b> (user <font face="Mono">admin</font>, 8–32 characters).',
        'Under <i>Ajustes → Red Wi-Fi</i>, pick the network (2.4 GHz, WPA2), enter its password and press <i>Conectar</i>.',
        'The board joins the network (blue LED steady) and is reachable at <font face="Mono">http://smartrele-xxxxxx.local/</font> or at the IP address the router assigns.',
    ]))
    A(Paragraph('12.2 Recommended settings', sH2))
    E(bullets([
        '<b>Admin password</b>: always set one. Without it, anyone on the network (or on the access point, whose password is public) can switch the load, and any LoadPilot master in range can control the relay.',
        '<b>LoadPilot</b>: pairing over ESP-NOW is automatic by host name. The relay admin password must be the "relay password" configured in LoadPilot: every packet is authenticated with it.',
        '<b>State at power-up</b> (<i>Ajustes</i>): Off (default), On or Last state. In every case the compressor guard still applies the 5 min start-up delay.',
        '<b>Cyclic routine</b>: each phase is at least 5 min. Choose phases as long as the application allows: every closing on a compressor wears the contact (§14.2).',
        '<b>Time zone and schedules</b>: up to 16 weekly schedules, managed through the REST API (POSIX time zone, NTP).',
    ]))
    A(Paragraph('12.3 OTA updates', sH2))
    A(P('Three ways, all protected by the admin password: from the browser (<i>Ajustes → Actualizar firmware</i>, '
        '<font face="Mono">http://&lt;device&gt;/update</font>, upload <font face="Mono">firmware.bin</font>); from '
        'PlatformIO (<font face="Mono">pio run -e esp12f_ota -t upload</font> with <font face="Mono">SMARTRELE_PASS</font> '
        'set); or from LoadPilot over ESP-NOW, which the relay installs only if size, SHA-256, image header and the '
        '<font face="Mono">SMARTRELE-FW:esp12f</font> mark match. The relay keeps its state while the image is written; '
        'the restart that follows releases it and the start-up delay applies. If an update leaves the module unable to '
        'boot, the only way back is flashing through J3 with the board removed from the installation (§10).'))

    # ---- 13. Operation
    A(Paragraph('13. Operation', sH1))
    A(Paragraph('13.1 Indicators', sH2))
    A(table([
        ['Indicator', 'State', 'Meaning'],
        ['Red LED (D2)', 'On / off', 'Relay commanded closed / open. It is wired in parallel with the driver, so it reflects the command, not the mechanical position of the contact.'],
        ['Blue LED (D3)', 'Steady', 'Connected to the Wi-Fi network, or managed by a LoadPilot master over ESP-NOW.'],
        ['Blue LED (D3)', 'Short flash every second', 'Looking for the network or the master.'],
        ['Blue LED (D3)', 'Fast blink (2 Hz)', 'Setup access point active.'],
        ['Blue LED (D3)', 'Very fast blink', 'SW1 held: at 8 s the Wi-Fi settings are erased.'],
        ['Audible click', 'When switching', 'K1 contact closing or opening. If the red LED changes without a click, see §15.'],
    ], [2.2, 3, 7.4]))
    A(Paragraph('13.2 Push buttons', sH2))
    A(table([
        ['Button', 'Action', 'Result'],
        ['SW1', 'Short press (1–3 s)', 'Opens the setup access point for 10 minutes.'],
        ['SW1', 'Hold 8 s', 'Erases the Wi-Fi network and restarts in access point mode. Schedules and the admin password are kept.'],
        ['SW1', 'Held at boot or while pressing SW2', 'Flashing mode: the firmware does not start. Release and press SW2 to return to normal mode.'],
        ['SW2', 'Press', 'Restarts the module. The relay opens during the restart and the start-up delay applies.'],
    ], [1.6, 4, 7]))
    A(callout('caution', 'The push buttons are on the board', 'SW1 and SW2 are only reachable with the enclosure open, '
              'that is, next to parts at mains potential. Use them only with the board disconnected from mains (powered '
              'from J3). The relay is controlled from the web page, the REST API or LoadPilot, not from SW1.'))
    A(Paragraph('13.3 Compressor protection', sH2))
    A(P('Every command goes through the compressor guard of the firmware. It can delay a start but never skips a '
        'protection, and it keeps the last request: the relay closes as soon as every condition holds. While a start '
        'is pending, the web page shows <i>Esperando</i> with the reason, and <font face="Mono">GET /api/status</font> '
        'reports it in <font face="Mono">relay.hold</font>.'))
    A(table([
        ['Rule', 'Value'],
        ['Minimum off time after any stop', '5 min'],
        ['Delay after boot or after a mains cut', '5 min'],
        ['Minimum on time (automatic commands: timer, routine, schedules, LoadPilot)', '2 min'],
        ['Starts per hour', '6 at most'],
        ['Mains cut', 'Relay released within 40 ms, then the 5 min delay restarts'],
        ['Locked rotor', '> 14 A for 4 s: open'],
        ['Overload', '> 12 A for 60 s: open'],
        ['Repeated trips', '3 locked-rotor or overload trips within 1 h lock the relay open until the board restarts (<i>Ajustes</i> → restart, <font face="Mono">POST /api/reboot</font> or a power cycle)'],
        ['Welded contact', '> 1 A flowing from 1 s after opening, for 2 s: alarm in <font face="Mono">relay.alarms</font>, kept until the board restarts'],
        ['Automatic OFF', 'Waits up to 15 min for the current to drop below 0.5 A (the thermostat stopped the compressor), so the contact opens with no arc'],
        ['Manual OFF (web page, API)', 'Opens at once'],
    ], [6.6, 6]))
    A(Paragraph('13.4 Behavior on events', sH2))
    A(table([
        ['Event', 'Board behavior'],
        ['Power-up / mains restored', 'Relay open (R7 keeps Q1 off while the ESP-12F boots); then the configured state, after the 5 min start-up delay.'],
        ['Short mains cut (the supply rides through)', 'U3 stops pulsing: relay released within 40 ms; the 5 min delay restarts when mains returns.'],
        ['Long power outage', 'The relay opens (no coil supply). On return: 5 min delay, then the configured state.'],
        ['Wi-Fi or LoadPilot lost', 'The relay keeps its state, with every protection active. The access point opens after a minute if nobody manages the relay.'],
        ['Mains sensor failure', 'Silence > 2 s with the ESP-12F powered: the firmware falls back to timing-only protection and reports <font face="Mono">mains.failed</font> until the next reboot.'],
        ['Transient overvoltage', 'RV1 clips the peaks at the PS1 input. It does not protect the load: use a surge protector at the panel for that.'],
        ['Sustained overvoltage (e.g. 230 V)', 'RV1 conducts, F1 opens and the board stops working. Requires repair (§14.4).'],
        ['Short circuit in the load', 'Must be cleared by the upstream circuit breaker. The K1 contact may be damaged or welded: the welded-contact alarm tells; inspect it (§15).'],
    ], [3.6, 9]))
    A(PageBreak())

    # ---- 14. Maintenance
    A(Paragraph('14. Maintenance', sH1))
    A(callout('danger', 'Before any intervention', 'Switch off the supply at the panel and verify the absence of voltage. '
              'No maintenance task is performed with the board energized.'))
    A(Paragraph('14.1 Inspection schedule', sH2))
    A(table([
        ['When', 'Task', 'What to look for'],
        ['One month after installation', 'Re-tighten the J1 screws', 'Copper settles after the first thermal cycles and the connection loosens.'],
        ['Every 12 months', 'Visual inspection with the enclosure open and de-energized', 'Discoloration or charring at J1, around K1, U4 or on the power traces; RV1 or C10 bulged, cracked or blackened; C1 bulged; burning smell.'],
        ['Every 12 months', 'Check the status page', 'Operation counter (<font face="Mono">relay.operations</font>), alarms, mains losses, and that the current reading matches the appliance.'],
        ['Every 12 months', 'Firmware', 'Apply firmware updates over OTA.'],
        ['After a storm or surge', 'RV1 inspection and functional test', 'A varistor that has absorbed strong surges degrades; if damaged, repair it (§14.4).'],
    ], [2.6, 3.6, 6.4]))
    A(Paragraph('14.2 Relay service life', sH2))
    A(P('Omron rates the G5RL-1A-E-HR for <b>6,000 operations</b> at 1/2 HP 120 VAC (UL, make and break at full '
        'motor load) and 50,000 at 16 A resistive [D]. The relay only switches on a command, not every time the '
        'appliance thermostat cycles the compressor, and automatic OFF commands open with no current, so the real '
        'wear is mostly the closing on the start current. Conservative life on the 6,000-operation figure [C]:'))
    A(table([
        ['Relay closings per day (compressor load)', 'Estimated minimum life [C]'],
        ['2 (e.g. one night-time cut)', '≈ 8.2 years'],
        ['6 (load rationing, 1 h on / 3 h off)', '≈ 2.7 years'],
        ['24', '≈ 8 months'],
    ], [6, 6]))
    A(P('End-of-life symptoms: the load does not turn off (welded contact: alarm on the status page), does not turn '
        'on or flickers (burnt contact), or there is abnormal heating around K1. In those cases, replace the relay or '
        'the board. The operation counter on the status page tells how many closings the relay has made.', sBody))
    A(Paragraph('14.3 Cleaning', sH2))
    A(P('De-energized, with dry air or an antistatic brush. Do not use water or solvents, and do not apply '
        'conformal coating on the relay or the terminal block. If moisture has entered or there is condensation in '
        'the enclosure, keep the board out of service until it is completely dry and check the enclosure sealing.'))
    A(Paragraph('14.4 Repairs', sH2))
    E(bullets([
        '<b>F1 is not a user-replaceable fuse</b>: it is soldered. If it opens, the cause is usually an overvoltage (RV1) or a PS1 fault. Diagnose it before replacing the fuse, always with the same type: T1A 250 V, time-lag (Reomax MTS1100A or an equivalent with the same footprint and I²t).',
        'RV1, K1, C10 and PS1 are THT and can be replaced with a soldering iron and a desoldering tool. Use exactly the BOM part numbers (§6): a relay without the "-E" variant, a non-X2 capacitor or a different supply changes the ratings or the isolation.',
        'After any repair in the mains zone, make sure no solder residue or wire strands reduce the isolation distances or bridge the slots, and repeat the checks of §11.4.',
    ]))
    A(PageBreak())

    # ---- 15. Troubleshooting
    A(Paragraph('15. Troubleshooting', sH1))
    A(P('For any measurement with the board open, power it from J3 with the USB adapter (5 V) and <b>with no '
        'mains on J1</b>. This allows checking the whole SELV section safely. Faults in the mains zone must be '
        'diagnosed de-energized (continuity, resistance) or by a qualified technician. Many symptoms are explained '
        'by the status page or <font face="Mono">GET /api/status</font>: check it first.'))
    A(table([
        ['Symptom', 'Probable cause', 'Check / solution'],
        ['The relay does not close after a command', 'The compressor guard is waiting (start-up delay, minimum off time, starts per hour, stall lock).', 'The web page shows <i>Esperando</i> and the reason (<font face="Mono">relay.hold</font>). Wait; a lock after 3 trips is cleared by restarting the board (§13.3), after checking the appliance.'],
        ['The relay opens on its own', 'Mains cut, locked rotor (> 14 A for 4 s) or overload (> 12 A for 60 s).', 'Check <font face="Mono">relay.alarms</font> and <font face="Mono">mains.losses</font>. Repeated stalls point to the appliance (start capacitor, refrigerant) or to low mains voltage.'],
        ['Welded-contact alarm', 'K1 contact welded, or leakage on the OUT side.', 'De-energized: L↔OUT continuity with the relay at rest. If there is continuity, replace K1 and check the load.'],
        ['<font face="Mono">mains.failed</font> reported', 'U3, R10, R11 or D4 faulty, or bad soldering in the top band.', 'The board keeps working with timing-only protection. Repair de-energized; the protection returns after three good pulses or a reboot.'],
        ['Current reads 0 A with the load running', 'U4 not powered or ADC divider faulty; v3.1 board (no U4).', 'Measure 5 V at U4 VCC and ≈ 0.44 V at the ADC pin with no load (powered from J3).'],
        ['Current reading off by more than 5 %', 'Nominal scale not calibrated.', 'Compare with a clamp meter at a known load; see Appendix C.'],
        ['With mains: no LED, not visible on the network', 'F1 open, PS1 faulty, terminal block badly wired or no firmware.', 'Without mains, power from J3: if it works, the fault is in the mains zone (F1, RV1, PS1). Check F1 continuity de-energized.'],
        ['Firmware does not start; the serial console shows "boot mode:(1,x)"', 'GPIO0 low at boot.', 'SW1 stuck or IO0 wire to GND on J3. Release it and press SW2.'],
        ['Upload does not connect', 'Not in flashing mode; TX/RX not crossed; port or drivers.', 'Repeat §10.2; cross TX↔RX (straight with an ESP32-S3 DevKit); try 115,200 bit/s; check the COM port.'],
        ['Resets when Wi-Fi connects or the relay switches', 'Insufficient supply.', 'Via J3: use the adapter 5 V, not 3.3 V, and a short USB cable. With mains: check C1/C9 and the PS1 output.'],
        ['Red LED changes but there is no click and no switching', 'Q1, D1 or K1 coil faulty; low 5 V.', 'Measure 5 V between J3-2 and J3-1 (powered from J3). With GPIO5 high, the Q1 collector must be < 0.3 V.'],
        ['Weak Wi-Fi or disconnections', 'Metal enclosure, covered antenna, distance, router on 5 GHz.', 'Relocate the enclosure; clear the antenna area; 2.4 GHz network; repeater.'],
        ['Hot terminal block or enclosure', 'Loose screw, undersized wire, load > 10 A.', 'Re-tighten, 1.5 mm² wire, reduce the load. If there is discoloration, replace the board.'],
        ['Does not work after a storm', 'RV1 and F1 damaged by overvoltage.', 'Visual inspection of RV1; repair per §14.4.'],
    ], [3.4, 3.6, 5.6]))
    A(PageBreak())

    # ======================= APPENDICES
    A(Paragraph('Appendix A. Design calculations', sH1))
    A(Paragraph('A.1 Power budget', sH2))
    A(table([
        ['Consumer', 'Rail', 'Typical', 'Worst case', 'Source'],
        ['ESP8266EX (average / 802.11b TX)', '3.3 V → 5 V via U1', '80 mA', '170 mA', '[D]'],
        ['LED D3 (R9 100 Ω)', '3.3 V', '≈ 5 mA', '≈ 7 mA', '[E]'],
        ['LED D2 + Q1 base', '3.3 V', '3.9 mA', '3.9 mA', '[C]'],
        ['Pull-ups, R12, dividers', '3.3 V', '< 1 mA', '≈ 1.3 mA', '[C]'],
        ['U4 ACS724', '5 V', '10 mA', '14 mA', '[D]'],
        ['K1 coil', '5 V', '80 mA', '88 mA (−10 % R)', '[D]'],
        ['<b>Total on 5 V</b>', '', '<b>≈ 180 mA</b>', '<b>≈ 285 mA</b>', '[C]'],
        ['Margin on PS1 (600 mA)', '', '70 %', '52 %', '[C]'],
    ], [4.6, 2.8, 1.6, 2.2, 1.2]))
    A(P('The radio calibration peaks at boot (hundreds of mA for milliseconds) are covered by C1, C4 and C9. '
        'Power drawn from mains, assuming the PS1 full-load efficiency of 72 % [D] (lower at light load), is '
        '≈ 0.7 W with the relay open (≈ 100 mA × 5 V / 0.72) and ≈ 1.25 W with it closed (≈ 180 mA × 5 V / 0.72), '
        'plus 0.15 W in R10/R11 (A.6).'))
    A(Paragraph('A.2 Regulator U1', sH2))
    A(code('''
P_U1 (average) = (5.0 - 3.3) V x 0.092 A  = 0.16 W   ->  dTj = 0.16 x 90 C/W ~ 14 C
P_U1 (peak)    = (5.0 - 3.3) V x 0.182 A  = 0.31 W   ->  dTj = 0.31 x 90 C/W ~ 28 C
Dropout margin: 5.0 - 3.3 = 1.7 V  >  1.1 V typ. (0.8 A) / 1.3 V max.
'''))
    A(Paragraph('A.3 Relay driver', sH2))
    A(code('''
I_coil   = 5 V / 62.5 ohm                        = 80 mA
I_B      = (V_OH - V_BE)/R6 - V_BE/R7
         = (2.64 - 0.75)/1000 - 0.75/10000       = 1.82 mA   (minimum V_OH = 0.8 x 3.3 V)
beta_forced = 80 / 1.82                           ~ 44       (saturation guaranteed)
V_coil   = 5.0 - V_CE(sat) (~0.2 V)               ~ 4.8 V   >  3.5 V (70 %, must operate)
V_collector at turn-off = 5.0 + V_F(D1) (~0.7 V)  ~ 5.7 V
'''))
    A(Paragraph('A.4 EN and RST delay', sH2))
    A(code('''
tau_EN  = R1 x C7 = 10 kohm x 47 nF = 0.47 ms   10-90 % rise = 2.2 tau = 1.0 ms
tau_RST = R2 x C8 = 10 kohm x 10 nF = 0.10 ms   10-90 % rise = 0.22 ms
Both rise in <= 2 ms and EN crosses mid-rail ~0.26 ms after RST (ESP8266EX power-up sequence)
'''))
    A(Paragraph('A.5 Power trace capacity (IPC-2221, external layer)', sH2))
    A(code('''
I = k x dT^0.44 x A^0.725      k = 0.048 (external), A in mil^2, dT in C
2.5 mm x 35 um trace  ->  A = 98.4 mil x 1.38 mil = 136 mil^2
dT = 20 C:  I(1 trace) ~ 6.3 A    I(2 traces, F.Cu + B.Cu) ~ 12 A
I = 10 A over 2 traces (5 A each):  dT ~ 12 C
'''))
    A(Paragraph('A.6 Mains-loss sensor', sH2))
    A(code('''
R_total = R10 + R11 = 94 kohm; D4 conducts the negative half-cycle, so current flows in both halves
P (132 VAC) = 132^2 / 94 k = 0.185 W   ->  93 mW per resistor (9 % of 1 W)
V per resistor (peak, 132 VAC) = 132 x 1.414 / 2 = 93 V   (< 200 V working)
I_LED (peak, 132 VAC) = 187 V / 94 k = 2.0 mA     (EL817 I_F max 60 mA)
Output filter: R12 x C11 = 10 kohm x 10 nF = 100 us   (mains pulses last milliseconds)
'''))
    A(Paragraph('A.7 Current sensor scaling', sH2))
    A(code('''
V_IOUT = 2.5 V + 0.100 V/A x I            (U4, +-20 A, VCC = 5 V)
V_ADC  = V_IOUT x R15/(R14 + R15) = V_IOUT / 5.7
         I = 0 A -> 0.439 V    I = +20 A -> 0.789 V    I = -20 A -> 0.088 V   (ADC range 0-1.0 V)
Scale at the ADC = 100 / 5.7 = 17.5 mV/A  ->  ~57 mA per LSB (10 bit, 1.0 V)
Filter: (R14 || R15) x C13 = 8.2 kohm x 10 nF = 82 us  ->  1.9 kHz
Primary loss at 10 A = 10^2 x 0.85 mohm = 85 mW
'''))
    A(Paragraph('A.8 Load snubber', sH2))
    A(code('''
X_C10 (60 Hz) = 1 / (2 pi x 60 x 100 nF) = 26.5 kohm  ->  I = 120 V / 26.5 k = 4.5 mA (relay closed)
P_R13 = (4.5 mA)^2 x 100 ohm = 2 mW
Closing at the mains peak: I_peak = 170 V / 100 ohm = 1.7 A, E = 1/2 x C x V^2 = 1.4 mJ (in R13)
Relay open: L_OUT is not driven, so no current flows through the snubber or the load
'''))
    A(Paragraph('A.9 C1 service life', sH2))
    A(code('''
L = L0 x 2^((T0 - T)/10)        L0 = 5000 h at T0 = 105 C (NCC KYA datasheet)
T = 60 C inside the enclosure:  L = 5000 x 2^4.5 ~ 113,000 h ~ 12.9 years (continuous)
'''))
    A(Paragraph('A.10 Relay life', sH2))
    A(code('''
Life (years) = 6,000 operations / (closings_per_day x 365)     (UL 1/2 HP 120 VAC, make and break)
6 closings/day -> 6,000 / 2,190 = 2.7 years   (conservative: automatic OFF opens with no current)
'''))

    A(Paragraph('Appendix B. References', sH1))
    A(table([
        ['Document', 'Location'],
        ['Omron G5RL PCB Power Relay', 'https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5rl.pdf'],
        ['Hi-Link HLK-PM01 3 W AC/DC module', 'LCSC C209903'],
        ['AMS1117 1A Low Dropout Voltage Regulator', 'http://www.advanced-monolithic.com/pdf/ds1117.pdf'],
        ['ESP8266EX Datasheet (2025.11, NRND)', 'https://www.espressif.com/sites/default/files/documentation/0a-esp8266ex_datasheet_en.pdf'],
        ['ESP8266 Hardware Design Guidelines', 'https://www.espressif.com/sites/default/files/documentation/esp8266_hardware_design_guidelines_en.pdf'],
        ['ESP-WROOM-02 Datasheet (module design reference)', 'https://www.espressif.com/sites/default/files/documentation/0c-esp-wroom-02_datasheet_en.pdf'],
        ['Allegro ACS724 current sensor', 'https://www.allegromicro.com/-/media/files/datasheets/acs724kma-datasheet.pdf'],
        ['Everlight EL817 optocoupler', 'LCSC C2912100'],
        ['Reomax MTS time-lag fuses', 'LCSC C2762401'],
        ['KNSCHA MPX X2 capacitor', 'LCSC C489100'],
        ['Nippon Chemi-Con KYA electrolytic capacitor', 'LCSC C2972622'],
        ['Schematic and layout', 'rele-esp12f.kicad_sch / rele-esp12f.kicad_pcb (KiCad 10)'],
        ['Manufacturing files', 'fabrication/ (BOM, CPL, gerbers, ZIP for JLCPCB)'],
        ['Firmware, REST API and ESP-NOW link', 'firmware/README.md'],
        ['Enclosure', 'enclosure/README.md'],
        ['IPC-2221B, Generic Standard on Printed Board Design', 'Trace current capacity'],
    ], [6, 6.6]))

    A(Paragraph('Appendix C. Known open points', sH1))
    A(P('Items identified while preparing this document. None prevents ordering the prototypes; all of them must '
        'be closed before production.'))
    A(table([
        ['#', 'Where', 'Open point', 'Approach taken here'],
        ['1', 'JLCPCB viewer', 'U4 is a new part: its CPL rotation (0°) has not been through an order.', 'Check pin 1 at the top left, next to K1, before paying (§5.6).'],
        ['2', 'Bench test', 'Nothing in this document has been measured on a physical v3.2 board.', 'Bench tests listed in §7 before installation.'],
        ['3', 'Current scale', 'The current reading uses the nominal U4 and divider scale (±5 %).', 'Compare with a clamp meter; a calibration factor is not yet configurable.'],
        ['4', 'Firmware', 'The native unit tests could not be linked on the development PC (MinGW and a path with a space).', 'The firmware builds for the ESP-12F; run the tests on another machine.'],
        ['5', 'Datasheet links', 'The datasheets for the KANGNEX WJ500V terminal block, the 07D221K varistor and the SS8050 are missing.', 'Their values are tagged [F].'],
        ['6', 'Espressif', 'The ESP8266EX is listed as NRND.', 'Warning in §1.4; the v5 board moves to the ESP32-C6.'],
    ], [0.5, 2.4, 6, 3.7]))

    A(Paragraph('Appendix D. Revision history', sH1))
    A(table([
        ['Revision', 'Date', 'Changes'],
        ['Hardware v1', '2026-09-25', '66 × 66 mm board with SRD-05VDC-SL-C relay.'],
        ['Hardware v2', '2026-09-30', '66.5 × 44 mm board, 110 VAC; new layout, 2×3 J3, GND planes with an isolation polygon, single-sided assembly.'],
        ['Hardware v3', '2026-10-03', 'Omron G5RL-1A-E-HR relay (16 A, reinforced insulation); 66.5 × 49 mm board; C7/C8 delay on EN/RST; C9 10 µF next to the ESP-12F; J3 powered at 5 V; L_IN/L_OUT duplicated on both sides (10 A); mains copper ≥ 2 mm from the edge; adjusted J1/RV1 drills; full assembly at JLCPCB.'],
        ['Document rev. A', '2026-10-03', 'First edition of the datasheet and user guide (Spanish).'],
        ['Document rev. B', '2026-10-04', 'English edition; silkscreen and schematic labels updated to English.'],
        ['Hardware v3.1', '2026-10-08', 'Board cut-out under the ESP-12F antenna (Espressif guideline); MPN/manufacturer fields on every part; F1 symbol on the schematic grid. Circuit, placement and routing unchanged.'],
        ['Document rev. C', '2026-10-08', 'Updated for hardware v3.1.'],
        ['Hardware v3.2', '2026-12-13', 'Compressor version: mains-loss sensor (U3), load-current sensor (U4), RC snubber across the load, isolation slots, F1 T1A, C1 NCC KYA 5000 h, EN/RST timing to the ESP8266 datasheet, R9 100 Ω; board 66.5 × 63.5 mm with every part on the top side.'],
        ['Document rev. D', DOC_DATE, f'Updated for hardware v3.2 and firmware {FW_REV}: new sensing and protection sections, measured isolation distances, BOM generated from the fabrication file, user guide for the project firmware.'],
    ], [2.2, 1.8, 8.6]))
    return st


def main():
    with tempfile.TemporaryDirectory() as tmp:
        a = build_assets(tmp)
        doc = Doc(OUT, pagesize=A4, title='rele-esp12f — Datasheet and user guide',
                  author='@techmigue', subject=f'ESP-12F Wi-Fi relay module 110–120 VAC, hardware {HW_REV}',
                  creator='scripts/generate_datasheet.py (ReportLab)',
                  leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=17 * mm)
        fr = Frame(18 * mm, 17 * mm, A4[0] - 36 * mm, A4[1] - 35 * mm, id='f', leftPadding=0, rightPadding=0,
                   topPadding=0, bottomPadding=0)
        frc = Frame(18 * mm, 17 * mm, A4[0] - 36 * mm, A4[1] - 35 * mm, id='fc', leftPadding=0, rightPadding=0,
                    topPadding=0, bottomPadding=0)
        L = landscape(A4)
        frl = Frame(14 * mm, 15 * mm, L[0] - 28 * mm, L[1] - 32 * mm, id='fl', leftPadding=0, rightPadding=0,
                    topPadding=0, bottomPadding=0)
        doc.addPageTemplates([PageTemplate('cover', [frc], onPage=cover_deco, pagesize=A4),
                              PageTemplate('normal', [fr], onPage=page_deco, pagesize=A4),
                              PageTemplate('landscape', [frl], onPage=land_deco, pagesize=L)])
        story = content(a)
        # A heading followed by an unbreakable block (figure, code) must not be orphaned
        merged = []
        for f in story:
            if (isinstance(f, KeepTogether) and merged and isinstance(merged[-1], Paragraph)
                    and merged[-1].style.name in ('h1', 'h2', 'h3')):
                h = merged.pop()
                f = KeepTogether([h] + list(f._content))
            merged.append(f)
        doc.multiBuild(merged)
    print('OK ->', OUT)


if __name__ == '__main__':
    main()
