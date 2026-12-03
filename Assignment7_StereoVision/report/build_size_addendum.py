"""Build the Part 2 metric-size supplement and combined reference. Run after build_documents.py; requires reportlab and pypdf."""
from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter
root=Path(__file__).resolve().parent
out=root
pdfmetrics.registerFont(TTFont('Arial','/System/Library/Fonts/Supplemental/Arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold','/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold')
body=ParagraphStyle('body',fontName='Arial',fontSize=10,leading=13,spaceAfter=5)
head=ParagraphStyle('head',parent=body,fontName='Arial-Bold',fontSize=11,spaceBefore=5)
title=ParagraphStyle('title',parent=head,fontSize=15,leading=18,spaceAfter=8)
sections=[
('title','Part 2: complete the object-size derivation'),
('body','Supplement to the two-page epipolar calculation reference. This typed reference is not the required handwritten appendix. The extra numerical example below is illustrative, not a second measurement of the ETH3D crate.'),
('head','1. Why the fundamental matrix does not give real lengths'),
('body',"With homogeneous points, x ~ PX. For any invertible 4 × 4 matrix H, replacing X by HX and P by PH<super>-1</super> leaves the same image: (PH<super>-1</super>)(HX) = PX. A general H changes angles and length ratios. Thus F gives projective geometry; one known length alone cannot remove the full projective ambiguity."),
('head','2. Obtain metric geometry under explicit additional assumptions'),
('body','One possible self-calibration route assumes square pixels, zero skew, a known principal point (c<sub>x</sub>, c<sub>y</sub>), and two identifiable vanishing points v<sub>1</sub>, v<sub>2</sub> belonging to perpendicular scene directions. These are extra assumptions, not information supplied by F.'),
('body','Their camera rays are perpendicular: (K<super>-1</super>v<sub>1</sub>)<super>T</super>(K<super>-1</super>v<sub>2</sub>) = 0. For K with rows [f,0,c<sub>x</sub>], [0,f,c<sub>y</sub>], [0,0,1], expanding gives'),
('body','f² = -[(u<sub>1</sub>-c<sub>x</sub>)(u<sub>2</sub>-c<sub>x</sub>) + (v<sub>1</sub>-c<sub>y</sub>)(v<sub>2</sub>-c<sub>y</sub>)].'),
('body','Example: principal point (320,240), vanishing points (420,240) and (220,240). Then f² = -[(100)(-100)+0] = 10000, so f = 100 px. A nonpositive result indicates incompatible assumptions or observations. Determine K for each view, or share it only when the camera settings are unchanged.'),
('head','3. Recover cameras and triangulate the selected object corners'),
('body','Compute E = K<sub>R</sub><super>T</super> F K<sub>L</sub>. Enforce singular values (s,s,0). For E = U diag(s,s,0)V<super>T</super>, use W = [[0,-1,0],[1,0,0],[0,0,1]], R = UWV<super>T</super> or UW<super>T</super>V<super>T</super>, and t = ±(third column of U). Ensure det(R)=1; select the pose with points in front of both cameras. Translation still has arbitrary scale.'),
('body','Set P<sub>L</sub> = K<sub>L</sub>[I|0] and P<sub>R</sub> = K<sub>R</sub>[R|t]. For each corner and each view i, stack (u<sub>i</sub>p<sub>i</sub><sup>3T</sup>-p<sub>i</sub><sup>1T</sup>)X = 0 and (v<sub>i</sub>p<sub>i</sub><sup>3T</sup>-p<sub>i</sub><sup>2T</sup>)X = 0. Solve by SVD and divide by the last coordinate. The resulting Euclidean points have correct geometry up to an overall scale.'),
('head','4. Set scale, then calculate the dimensions'),
('body','For reconstructed reference endpoints A, B and a known reference length L<sub>ref</sub>, k = L<sub>ref</sub>/||B-A||. For any reconstructed edge endpoints C, D, its real length is L = k||D-C||, where ||D-C|| = sqrt((D<sub>x</sub>-C<sub>x</sub>)²+(D<sub>y</sub>-C<sub>y</sub>)²+(D<sub>z</sub>-C<sub>z</sub>)²).'),
('body','Illustrative example: the reference measures 1.5 reconstructed units and is known to be 0.30 m. Therefore k = 0.30/1.5 = 0.20 m/unit. Rectangle corners C=(0,0,5), D=(3,0,5), E=(0,2,5), G=(3,2,5) give width = 0.20 × 3 = 0.60 m and height = 0.20 × 2 = 0.40 m. In real data calculate both opposite edges and report their agreement.'),
('body','For a circular face, fit a circle to metrically reconstructed coplanar boundary points and report diameter 2r. For a polygon, apply the edge-distance formula to every adjacent pair, including the closing edge. If the calibration assumptions or physical scale are unavailable, report only projective geometry rather than inventing dimensions.'),
('body','References: Hartley and Zisserman, Multiple View Geometry, 2nd ed., 2004 (epipolar geometry, self-calibration and triangulation); Hartley, In Defense of the Eight-Point Algorithm, 1997. The first two reference pages use ETH3D image matches; the worked metric example on this page is synthetic.')]
story=[]
for kind,s in sections:story.append(Paragraph(s,{'body':body,'head':head,'title':title}[kind]))
add=out/'Part2_Size_Derivation_Addendum.pdf'
SimpleDocTemplate(str(add),pagesize=letter,leftMargin=36,rightMargin=36,topMargin=30,bottomMargin=30).build(story)
writer=PdfWriter()
for src in [root/'Part2_Concise_Handwriting_Reference.pdf',add]:
 for pg in PdfReader(src).pages:writer.add_page(pg)
with open(out/'Assignment7_Part2_Complete_Reference.pdf','wb') as f:writer.write(f)
print('Addendum pages:',len(PdfReader(add).pages))
print('Combined reference pages:',len(writer.pages))
