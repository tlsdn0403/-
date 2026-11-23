from pathlib import Path
from io import BytesIO
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white
import pypdfium2 as pdfium

BASE=Path(__file__).parent
src=Path('C:/Users/tlsdn/Desktop/Reports/output/pdf/Park-Shin-Woo_Portfolio_Revised.pdf')
out=src.with_name('Park-Shin-Woo_Portfolio_Revised_Links.pdf')
pdfmetrics.registerFont(TTFont('MG','C:/Windows/Fonts/malgun.ttf'))
pdfmetrics.registerFont(TTFont('MGB','C:/Windows/Fonts/malgunbd.ttf'))
projects={
 2:('graduation',['','','']),
 7:('shader',['https://github.com/tlsdn0403/2026-Shader-Programing','','']),
 13:('network',['https://github.com/tlsdn0403/NGP_Project','','']),
 16:('flickdom',['https://github.com/AACHANJINAA/FlickDom','https://www.youtube.com/watch?v=ddM9ggItGwQ','https://fantastic-pothos-5ab193.netlify.app/'])
}
r=PdfReader(src); writer=PdfWriter(); writer.clone_document_from_reader(r)
mem=BytesIO(); c=canvas.Canvas(mem,pagesize=(960,847.4766))
expected={}
for idx,(project,urls) in projects.items():
 h=float(r.pages[idx].mediabox.height)
 if project=='shader':
  c.setFillColor(white); c.rect(29,h-703,330,42,fill=1,stroke=0)
 c.setFillColor(HexColor('#f7f6ff')); c.roundRect(30,h-810,900,96,6,fill=1,stroke=0)
 c.setFillColor(HexColor('#6350ee')); c.setFont('MGB',10)
 c.drawString(43,h-735,'프로젝트 링크')
 c.setFont('MG',8); c.setFillColor(HexColor('#777489'))
 c.drawString(125,h-735,'주소가 있는 항목은 제목을 클릭하면 열립니다. 빈 칸에는 주소를 입력할 수 있습니다.')
 for k,(label,url) in enumerate(zip(['GitHub','YouTube','Game Play' if project=='flickdom' else 'Download'],urls)):
  x=43+k*296; y=h-790; name=project+'_'+['github','youtube','download'][k]
  c.setFont('MGB',10); c.setFillColor(HexColor('#5143c3')); c.drawString(x,h-757,label+('  >' if url else ''))
  if url: c.linkURL(url,(x,h-760,x+100,h-746),relative=0,thickness=0)
  else:
   c.setFont('MG',8); c.setFillColor(HexColor('#858292')); c.drawString(x+75,h-757,'주소 입력')
  c.acroForm.textfield(name=name,tooltip=project+' '+label+' URL',x=x,y=y,width=282,height=24,
    value=url,fontName='Helvetica',fontSize=7.5,borderStyle='solid',borderWidth=.6,
    borderColor=HexColor('#d8d3f5'),fillColor=white,textColor=HexColor('#333344'),forceBorder=True,maxlen=1000)
  expected[name]=url
 c.showPage()
c.save(); mem.seek(0)
overlay=PdfReader(mem)
for n,idx in enumerate(projects): writer.pages[idx].merge_page(overlay.pages[n])
# merge_page keeps the widgets; register them as canonical fields as well.
writer.reattach_fields()
with out.open('wb') as f: writer.write(f)
check=PdfReader(out); fields=check.get_fields()
assert set(expected)==set(fields),(set(expected),set(fields))
for key,value in expected.items(): assert str(fields[key].get('/V',''))==value
widgets=[]
for page in check.pages:
 for ref in page.get('/Annots',[]):
  a=ref.get_object()
  if a.get('/Subtype')=='/Widget':
   assert a.get('/AP',{}).get('/N') is not None
   assert str(a.get('/V',''))==expected[a['/T']]
   widgets.append(a)
assert len(widgets)==12
doc=pdfium.PdfDocument(str(out))
doc.init_forms()
for idx in projects: doc[idx].render(scale=1.2).to_pil().save(BASE/f'links-{idx+1:02}.png')
print(out)
print('Verified:',len(check.pages),'pages;',len(fields),'editable URL fields;',sum(len(p.get('/Annots',[])) for p in check.pages),'annotations')
