"""Render the two layouts for reference screenshots (optional)."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab

FONTS = Path(reportlab.__file__).resolve().parent / 'fonts'
pdfmetrics.registerFont(TTFont('PortfolioSans', str(FONTS / 'Vera.ttf')))
pdfmetrics.registerFont(TTFont('PortfolioSansBold', str(FONTS / 'VeraBd.ttf')))
from build import load, validate, band

ROOT = Path(__file__).resolve().parent
W, H = 1080, 755
NAVY, INK, TEAL = map(HexColor, ("#10273B", "#142B40", "#087E78"))
d, e = load()
counts = validate(d, e)


def box(c, x, y, w, h, fill, radius=0):
    c.setFillColor(HexColor(fill))
    c.roundRect(x, y, w, h, radius, stroke=0, fill=1)


def text(c, s, x, y, size=13, color=INK, bold=False):
    c.setFillColor(color)
    c.setFont("PortfolioSansBold" if bold else "PortfolioSans", size)
    c.drawString(x, y, str(s))


def wrapped(c, s, x, y, width, size=12):
    p = Paragraph(escape(str(s)), ParagraphStyle("cell",fontName="PortfolioSans",fontSize=size,leading=size+3,textColor=INK))
    _, height = p.wrap(width, 40)
    p.drawOn(c, x, y-height)


def layout(name, subtitle):
    c = Canvas(str(ROOT / "docs" / (name+".pdf")), pagesize=(W,H))
    c.setTitle(subtitle +" | Fictional GRC Portfolio")
    box(c,0,0,W,H,"#EDF3F6")
    box(c,40,602,1000,116,"#10273B",12)
    text(c,"PORTFOLIO SIMULATION  /  SYNTHETIC DATA ONLY",64,686,12,HexColor("#9FE8DD"),True)
    text(c,subtitle,64,644,31,HexColor("#FFFFFF"),True)
    text(c,d["organization"]+"  |  4 December 2026",65,622,13,HexColor("#D5E4EE"))
    text(c,"Selected evidence only. This is not an audit opinion or a claim of NCA compliance.",40,25,11,INK)
    return c


def table(c, top, widths, labels, rows, row_height, shades=None):
    x0=40
    box(c,x0,top-30,sum(widths),30,"#DDE9EF")
    x=x0
    for label,width in zip(labels,widths):
        text(c,label,x+10,top-19,11,INK,True)
        x+=width
    for i,row in enumerate(rows):
        y=top-30-i*row_height
        box(c,x0,y-row_height,sum(widths),row_height,"#FFFFFF" if i%2==0 else "#E4EFF2")
        x=x0
        for j,(value,width) in enumerate(zip(row,widths)):
            if j==0:
                text(c,value,x+10,y-22,12,TEAL,True)
            elif shades and j==shades[0]:
                fill=shades[1].get(value,"#D4EFEB")
                box(c,x+8,y-27,width-16,18,fill,4)
                text(c,value,x+13,y-22,10,INK,True)
            else:
                wrapped(c,value,x+10,y-8,width-18)
            x+=width
    return top-30-len(rows)*row_height


c=layout("executive","Cybersecurity Risk Assessment")
for i,(number,label) in enumerate([(len(d["assets"]),"Assets"),(len(d["controls"]),"Control tests"),(4,"High residual risks"),(len(d["actions"]),"Planned actions")]):
    x=40+i*252
    box(c,x,520,244,65,"#FFFFFF",8)
    box(c,x,520,4,65,"#087E78")
    text(c,number,x+14,548,24,TEAL,True)
    text(c,label,x+14,530,11)
text(c,"Residual risk priorities",40,489,20,INK,True)
risks=sorted(d["risks"],key=lambda r:(-(r[7]*r[8]),r[0]))
rows=[[r[0],r[3],r[4],f"{r[5]*r[6]} to {r[7]*r[8]}",band(r[7]*r[8])] for r in risks]
table(c,470,[82,498,190,140,90],["Risk","Scenario","Owner","Inherent / residual","Band"],rows,45,(4,{"High":"#F9DACD","Moderate":"#FAF0CE"}))
text(c,"Decisions requested",40,185,20,INK,True)
for i,s in enumerate(["Require expiry on vendor access and remove expired grants.","Fund at least 12 months of security log retention and prove archive retrieval.","Schedule a controlled restore test and record actual recovery times."]):
    text(c,f"{i+1}.  {s}",42,158-27*i,14)
c.showPage()
c.save()

c=layout("controls","Control Testing & Evidence")
text(c,f"{counts['Effective']} effective on sample     {counts['Partial']} partial     {counts['Gap']} gap",40,565,16,TEAL,True)
rows=[[r[0],r[1],r[2],r[5],r[6],r[7]] for r in d["controls"]]
table(c,542,[65,103,247,83,95,407],["Test","NCA ECC","Control focus","Evidence","Result","Finding"],rows,52,(4,{"Effective":"#D4EFEB","Partial":"#FAF0CE","Gap":"#F9DACD"}))
text(c,"Evidence IDs resolve to synthetic workpapers. No remediation closure was claimed.",40,73,13)
c.showPage()
c.save()
