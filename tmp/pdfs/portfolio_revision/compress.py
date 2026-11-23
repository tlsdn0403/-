from pathlib import Path
from pypdf import PdfReader, PdfWriter
from PIL import Image, ImageOps, ImageDraw
import pypdfium2 as pdfium
import json

base=Path(__file__).parent
source=Path('C:/Users/tlsdn/Desktop/Reports/제출용 자료/박신우 포트폴리오.pdf')
output=source.with_name('박신우 포트폴리오_5MB이하.pdf')
r=PdfReader(source)
def links(reader):
 return [[str(a.get_object().get('/A',{}).get('/URI','')) for a in p.get('/Annots',[])] for p in reader.pages]
for width,quality in [(1920,85),(1800,80),(1680,78)]:
 w=PdfWriter(); w.clone_document_from_reader(r)
 done=set()
 for page in w.pages:
  for image in page.images:
   key=image.indirect_reference.idnum
   if key in done: continue
   done.add(key)
   im=image.image
   if im.width<500: continue
   im=im.convert('RGB')
   if im.width>width:
    im=im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS)
   image.replace(im,quality=quality,optimize=True,subsampling=0)
 for page in w.pages: page.compress_content_streams()
 w.compress_identical_objects(remove_identicals=True,remove_orphans=True)
 with output.open('wb') as f:w.write(f)
 print(width,quality,output.stat().st_size,flush=True)
 if output.stat().st_size<4_900_000:break
assert output.stat().st_size<5_000_000
check=PdfReader(output)
assert len(check.pages)==len(r.pages)==21
assert links(check)==links(r)
assert check.pages[3].extract_text()==r.pages[3].extract_text()
doc=pdfium.PdfDocument(str(output))
sheet=Image.new('RGB',(1000,((len(doc)+1)//2)*300),'#ddd'); draw=ImageDraw.Draw(sheet)
for i in range(len(doc)):
 im=doc[i].render(scale=.65).to_pil().convert('RGB')
 thumb=ImageOps.contain(im,(490,275)); sheet.paste(thumb,((i%2)*500,(i//2)*300+22))
 draw.text(((i%2)*500+8,(i//2)*300+5),str(i+1),fill='black')
sheet.save(base/'compressed-contact.jpg',quality=90)
for i in [3,11,12]: doc[i].render(scale=1.3).to_pil().save(base/f'compressed-{i+1:02}.png')
print(json.dumps({'source':source.stat().st_size,'output':output.stat().st_size,'pages':len(doc),'links':sum(len(p.get('/Annots',[])) for p in check.pages)},ensure_ascii=False))
