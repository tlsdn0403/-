from pathlib import Path
from io import BytesIO
import os
from PIL import Image, ImageChops, ImageDraw
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
import pypdfium2 as pdfium

base=Path(__file__).parent
target=Path('C:/Users/tlsdn/Desktop/Reports/output/pdf/Park-Shin-Woo_Portfolio_Final.pdf')
original=target.read_bytes()
r=PdfReader(BytesIO(original)); w=PdfWriter(); w.clone_document_from_reader(r)
reference=Image.open('C:/Users/tlsdn/AppData/Local/Temp/codex-clipboard-b46f1333-c035-431b-b9a7-8ee060969265.png').convert('RGB')
icon=reference.crop((43,15,76,47))
positions={2:725,7:832,16:618}
mem=BytesIO(); c=canvas.Canvas(mem,pagesize=(960,847.4766))
for idx,x in positions.items():
 h=float(r.pages[idx].mediabox.height); y=h-208
 c.setFillColor(white); c.setStrokeColor(HexColor('#d8dadd')); c.setLineWidth(1)
 c.roundRect(x,y,98,29,14,fill=1,stroke=1)
 c.drawImage(ImageReader(icon),x+12,y+6.5,width=17,height=16.5)
 c.setFillColor(HexColor('#24292e')); c.setFont('Helvetica-Bold',10.3)
 c.drawString(x+35,y+10.8,'GITHUB')
 c.showPage()
c.save(); mem.seek(0); overlay=PdfReader(mem)
for n,idx in enumerate(positions): w.pages[idx].merge_page(overlay.pages[n])
result=BytesIO(); w.write(result); changed=result.getvalue()
check=PdfReader(BytesIO(changed))
assert len(check.pages)==len(r.pages)==21
def uris(reader):
 return [[str(a.get_object().get('/A',{}).get('/URI','')) for a in p.get('/Annots',[])] for p in reader.pages]
assert uris(check)==uris(r)
before=pdfium.PdfDocument(original); after=pdfium.PdfDocument(changed)
for idx in range(21):
 a=before[idx].render(scale=1).to_pil().convert('RGB'); b=after[idx].render(scale=1).to_pil().convert('RGB')
 diff=ImageChops.difference(a,b)
 if idx in positions:
  x=positions[idx]; ImageDraw.Draw(diff).rectangle((x-2,177,x+100,210),fill=(0,0,0))
 assert diff.getbbox() is None,('Unexpected change',idx+1,diff.getbbox())
before.close(); after.close()
temp=base/'final_github_checked.pdf'; temp.write_bytes(changed); os.replace(temp,target)
doc=pdfium.PdfDocument(str(target))
for idx in positions:
 im=doc[idx].render(scale=2).to_pil(); im.crop((1200,310,1880,430)).save(base/f'github-only-{idx+1:02}.png')
print('Updated existing Final PDF. Only the 3 GitHub button regions changed; all links retained.')
