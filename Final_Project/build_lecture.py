"""Build the six-page Question 2 teaching worksheet.

Run from this folder:
    python -m pip install -r requirements.txt
    python build_lecture.py

The examples use illustrative pixel values, not experimental measurements.
"""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

OUT = Path(__file__).with_name('Question2_Teaching_Pages.pdf')
W, H = 792, 612
INK = colors.HexColor('#17293A')
ACCENT = colors.HexColor('#176C7D')
MUTED = colors.HexColor('#52616C')
c = canvas.Canvas(str(OUT), pagesize=(W, H))
c.setTitle('Bilinear Interpolation and Image Warping')
styles = {
    'body': ParagraphStyle('body', fontName='Helvetica', fontSize=17, leading=24, textColor=INK),
    'small': ParagraphStyle('small', fontName='Helvetica', fontSize=12, leading=17, textColor=MUTED),
    'formula': ParagraphStyle('formula', fontName='Helvetica', fontSize=18, leading=26, textColor=INK),
}

def text(s, x, top, width=680, kind='body'):
    p = Paragraph(s, styles[kind]); _, height = p.wrap(width, 500)
    assert top + height < 570, (s, top, height)
    p.drawOn(c, x, H-top-height)
    return top+height

def line(x1,y1,x2,y2):
    c.setStrokeColor(ACCENT);c.setLineWidth(1.8)
    c.line(x1,H-y1,x2,H-y2)

def label(s,x,y,size=15):
    c.setFont('Helvetica',size);c.setFillColor(INK);c.drawString(x,H-y,s)

def page(n,title,subtitle):
    c.setFillColor(INK);c.setFont('Helvetica-Bold',27);c.drawString(48,H-57,title)
    text(subtitle,48,77,kind='small')
    c.setStrokeColor(colors.HexColor('#D5DEE3'));c.line(48,42,W-48,42)
    label('CSc 8830 | Final project | Question 2',48,589,10)
    label(f'{n} / 6',705,589,10)

def finish(): c.showPage()

def cell(x,top,values,scale=1):
    size=160*scale
    c.setFillColor(colors.HexColor('#F0F5F7'))
    c.rect(x,H-top-size,size,size,fill=1,stroke=0)
    for a in [0,size/2,size]:
        line(x+a,top,x+a,top+size);line(x,top+a,x+size,top+a)
    for (dx,dy),v in zip([(0,0),(1,0),(0,1),(1,1)],values):
        label(str(v),x+size*(.18+.5*dx),top+size*(.3+.5*dy),21*scale)

page(1,'Where does a new pixel value come from?','Bilinear interpolation and image warping | Teaching worksheet')
text('An image stores values at pixel centres. Resizing or rotating it often requires a value between those centres.',48,125)
cell(68,230,[10,20,30,50],1.2)
text('Two connected questions',350,220,360)
text('<b>Geometry:</b> Where should this point move?<br/><br/><b>Sampling:</b> What value should the new pixel receive?',350,266,360)
text('We will calculate one interpolated value, connect it to inverse warping, and compare common transformations.',48,467)
finish()

page(2,'Bilinear interpolation: four neighbours','Linear interpolation along x, then along y. Coordinates increase rightward and downward. [1, 2]')
x0,y0,dx,dy=95,165,190,160
line(x0,y0,x0+dx,y0);line(x0,y0+dy,x0+dx,y0+dy)
line(x0,y0,x0,y0+dy);line(x0+dx,y0,x0+dx,y0+dy)
for x,y,s in [(x0-25,y0-15,'Q00 = 10'),(x0+dx-30,y0-15,'Q10 = 20'),(x0-25,y0+dy+27,'Q01 = 30'),(x0+dx-30,y0+dy+27,'Q11 = 50')]:label(s,x,y)
px,py=x0+.5*dx,y0+.25*dy
c.setFillColor(ACCENT);c.circle(px,H-py,4,fill=1,stroke=0)
line(px,py,px,y0+dy);label('a = 0.5',x0+55,y0+dy+55);label('b = 0.25',x0-70,py+10,12)
text('Top: 0.5(10) + 0.5(20) = <b>15</b>',380,159,360)
text('Bottom: 0.5(30) + 0.5(50) = <b>40</b>',380,218,360)
text('Result: 0.75(15) + 0.25(40)<br/>= <b>21.25</b>',380,278,360)
text('I = (1-a)(1-b)Q<sub>00</sub> + a(1-b)Q<sub>10</sub><br/>     + (1-a)bQ<sub>01</sub> + abQ<sub>11</sub>',48,411,kind='formula')
text('a = x - floor(x), b = y - floor(y). Inside the cell, all four weights are nonnegative and add to one.',48,489,kind='small')
finish()

page(3,'Image warping: find the source first','Warping changes image geometry. Interpolation estimates values at the new sample locations. [1, 2]')
text('<b>Forward:</b> source point p moves to q = T(p).<br/><b>Inverse:</b> each output pixel q reads from p = T<super>-1</super>(q).',48,127)
text('I<sub>out</sub>(q) = interpolated I<sub>in</sub>(T<super>-1</super>(q))',48,218,kind='formula')
cell(68,305,[10,20,40,50],.9)
text('Scale by 2: q = 2p',340,294,390)
text('Output (1, 1) reads source (0.5, 0.5).<br/>Each neighbour has weight 0.25.<br/><br/>I<sub>out</sub>(1, 1) = (10 + 20 + 40 + 50) / 4<br/>= <b>30</b>',340,338,390)
text('Forward scattering can leave holes. Inverse sampling fills each covered output pixel. A border rule handles samples outside the source image.',48,493,kind='small')
finish()

page(4,'Translation, rotation, similarity and affine','Let p = (x, y) and q = (u, v). Each map answers where a point moves. [1, 3]')
rows=[(127,'Translation','q = p + t','Moves position. (2, 3) + (5, -1) = (7, 2).'),
(211,'Rotation / rigid','q = R(theta)p + t','Rigid motion preserves lengths and angles. Rotation is the case t = 0.'),
(295,'Similarity','q = sR(theta)p + t','Adds uniform scale. Angles and shape stay the same.'),
(379,'Affine','q = Ap + t','Allows unequal scaling and shear. Parallel lines stay parallel.')]
for y,name,eq,desc in rows:
 text('<b>'+name+'</b>',48,y,235)
 text(eq,295,y,420,kind='formula')
 text(desc,295,y+33,420,kind='small')
 # Outlines illustrate the changes in shape.
 def outline(points, ox, oy):
  path = c.beginPath(); path.moveTo(ox+points[0][0], H-oy-points[0][1])
  for px,py in points[1:]: path.lineTo(ox+px,H-oy-py)
  path.close(); c.setStrokeColor(ACCENT); c.drawPath(path)
 outline([(0,0),(28,0),(28,20),(0,20)],58,y+42)
 line(101,y+52,126,y+52)
 shapes = {
  'Translation': [(5,5),(33,5),(33,25),(5,25)],
  'Rotation / rigid': [(10,0),(34,14),(24,31),(0,17)],
  'Similarity': [(0,0),(37,0),(37,26),(0,26)],
  'Affine': [(10,0),(45,0),(35,21),(0,21)],
 }
 outline(shapes[name],145,y+39)
text('R(theta) has rows [cos(theta), -sin(theta)] and [sin(theta), cos(theta)].<br/>About a centre c, rotation is q = R(p - c) + c.',48,488,kind='small')
finish()

page(5,'Projective and nonlinear warping','Perspective can make parallel lines meet. A nonlinear map can bend straight lines. [1, 3]')
text('<b>Projective map:</b> use a 3 by 3 homography H, then divide by the last coordinate.',48,124)
text('u = (h11 x + h12 y + h13) / (h31 x + h32 y + h33)<br/>v = (h21 x + h22 y + h23) / (h31 x + h32 y + h33)',48,191,kind='formula')
text('<b>Example:</b> H has rows [1, 0, 0], [0, 1, 0], [0.1, 0, 1].<br/>(2, 3, 1) becomes (2, 3, 1.2).<br/>Divide by 1.2: (u, v) = <b>(1.667, 2.5)</b>.',48,282)
text('<b>Nonlinear map:</b> u = x + d<sub>x</sub>(x,y), v = y + d<sub>y</sub>(x,y).<br/>The displacement varies across the image, as in lens correction.',48,404)
text('A homography models a planar surface between views, or pure camera rotation in the ideal camera model. It does not describe arbitrary depth and translation.',48,495,kind='small')
finish()

page(6,'Where this is used, and what to remember','Resizing, rectification, registration, tracking and video stabilization. [1, 2]')
text('<b>1. Geometry chooses the location.</b><br/>Translation, rigid, similarity, affine, projective and nonlinear maps move points in different ways.',48,127)
text('<b>2. Interpolation chooses the value.</b><br/>Bilinear interpolation combines four surrounding pixels.<br/>Our first example gave 21.25; the scaling example gave 30.',48,227)
text('<b>3. Sampling still has limits.</b><br/>Bilinear interpolation may soften edges. Large downscaling needs anti-alias filtering. Samples outside the image need a border policy.',48,334)
text('<b>References</b><br/>[1] Szeliski, Computer Vision: Algorithms and Applications, 2nd ed., 2022.<br/>[2] OpenCV, Geometric Image Transformations documentation.<br/>[3] Hartley and Zisserman, Multiple View Geometry, 2nd ed., 2004.',48,449,kind='small')
c.linkURL('https://szeliski.org/Book/',(48,110,744,128),relative=0)
c.linkURL('https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html',(48,92,744,110),relative=0)
c.linkURL('https://www.robots.ox.ac.uk/~vgg/hzbook/',(48,74,744,92),relative=0)
finish()
c.save()
print(OUT)
