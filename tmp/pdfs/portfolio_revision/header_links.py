from io import BytesIO
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, NameObject
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white
import pypdfium2 as pdfium

base=Path(__file__).parent
src=Path('C:/Users/tlsdn/Desktop/Reports/output/pdf/Park-Shin-Woo_Portfolio_Revised.pdf')
out=src.with_name('Park-Shin-Woo_Portfolio_Final.pdf')
r=PdfReader(src); w=PdfWriter(); w.clone_document_from_reader(r)
projects={
 2:[('GitHub','https://github.com/tlsdn0403/SYJ'),('YouTube','https://www.youtube.com/watch?v=gjeotDi06Fc')],
 7:[('GitHub','https://github.com/tlsdn0403/2026-Shader-Programing')],
 16:[('GitHub','https://github.com/AACHANJINAA/FlickDom'),('YouTube','https://www.youtube.com/watch?v=ddM9ggItGwQ'),('Game Play','https://fantastic-pothos-5ab193.netlify.app/')],
}
mem=BytesIO(); c=canvas.Canvas(mem,pagesize=(960,847.4766))
doc=pdfium.PdfDocument(str(src))
for idx,links in projects.items():
 h=float(r.pages[idx].mediabox.height)
 if idx==16:
  # Remove the previous small buttons, team badge and duplicated source page number.
  im=doc[idx].render(scale=1).to_pil().convert('RGB')
  for yy in range(154,260):
   rgb=im.getpixel((625,yy))
   # Preserve the header rule as a separate drawing below.
   if 244<=yy<=248: rgb=im.getpixel((625,240))
   c.setFillColor(Color(*(v/255 for v in rgb)))
   c.rect(620,h-yy-1,327,1.1,fill=1,stroke=0)
  c.setFillColor(HexColor('#f6f8fa')); c.rect(32,h-251,896,8,fill=1,stroke=0)
  c.setFillColor(HexColor('#282a30')); c.rect(32,h-248,896,3,fill=1,stroke=0)
 else:
  # Use the open space next to the title; clear the old page marker.
  c.setFillColor(HexColor('#fafafa') if idx==2 else white)
  if idx==7: c.rect(704,h-214,235,44,fill=1,stroke=0)
  else: c.rect(704,h-239,235,70,fill=1,stroke=0)
 if idx==7:
  c.setFillColor(white); c.rect(29,h-703,330,42,fill=1,stroke=0)
 width=98; gap=9; total=len(links)*width+(len(links)-1)*gap
 x=930-total; top=179; bh=29; y=h-top-bh
 for label,url in links:
  dark=label=='GitHub'; red=label=='YouTube'
  fill='#252b36' if dark else ('#fff1f2' if red else '#eeeaff')
  border='#252b36' if dark else ('#f5c5cb' if red else '#d3c9ff')
  fg='#ffffff' if dark else ('#cd364b' if red else '#6449d9')
  c.setFillColor(HexColor(fill)); c.setStrokeColor(HexColor(border)); c.setLineWidth(.7)
  c.roundRect(x,y,width,bh,14,fill=1,stroke=1)
  c.setFillColor(HexColor(fg)); c.setStrokeColor(HexColor(fg))
  if red or label=='Game Play':
   if red:
    c.roundRect(x+12,y+9,15,11,3,fill=1,stroke=0); c.setFillColor(white)
    path=c.beginPath(); path.moveTo(x+18,y+11.4); path.lineTo(x+18,y+17.6); path.lineTo(x+23,y+14.5); path.close(); c.drawPath(path,fill=1,stroke=0)
   else:
    path=c.beginPath(); path.moveTo(x+15,y+9); path.lineTo(x+15,y+20); path.lineTo(x+24,y+14.5); path.close(); c.drawPath(path,fill=1,stroke=0)
  else:
   # Crisp code icon, drawn as vectors to match the dark repository button.
   c.setLineWidth(1.2)
   for a,b,d in [(18,13,18),(22,27,22)]:
    p=c.beginPath(); p.moveTo(x+a,y+19); p.lineTo(x+b,y+14.5); p.lineTo(x+d,y+10); c.drawPath(p)
  c.setFillColor(HexColor(fg)); c.setFont('Helvetica-Bold',9)
  c.drawString(x+33,y+11,label)
  c.linkURL(url,(x,y,x+width,y+bh),relative=0,thickness=0)
  x+=width+gap
 if idx!=7:
  c.setFillColor(HexColor('#9a9da5')); c.setFont('Helvetica-Bold',9)
  c.drawRightString(930,h-227,f'{idx+1:02}')
 c.showPage()
c.save(); mem.seek(0); overlays=PdfReader(mem)
for n,idx in enumerate(projects):
 page=w.pages[idx]
 if idx==16 and '/Annots' in page: del page['/Annots']
 page.merge_page(overlays.pages[n])
with out.open('wb') as f:w.write(f)
check=PdfReader(out)
assert len(check.pages)==21
assert not check.get_fields()
for idx,links in projects.items():
 actual=[str(a.get_object().get('/A',{}).get('/URI','')) for a in check.pages[idx].get('/Annots',[])]
 assert actual==[url for _,url in links],actual
final=pdfium.PdfDocument(str(out))
for idx in projects: final[idx].render(scale=1.4).to_pil().save(base/f'header-{idx+1:02}.png')
print(out)
print('Verified 21 pages, 6 header links, no form fields; existing network link retained.')
