from pathlib import Path
from io import BytesIO
from PIL import Image
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader

BASE=Path(__file__).parent
SRC=Path('C:/Users/tlsdn/Desktop/2026-Shader-Programing/output/pdf/Park-Shin-Woo_Portfolio.pdf')
OUT=Path('C:/Users/tlsdn/Desktop/Reports/output/pdf/Park-Shin-Woo_Portfolio_Revised.pdf')
pdfmetrics.registerFont(TTFont('MG','C:/Windows/Fonts/malgun.ttf'))
pdfmetrics.registerFont(TTFont('MGB','C:/Windows/Fonts/malgunbd.ttf'))
pdfmetrics.registerFontFamily('MG',normal='MG',bold='MGB',italic='MG',boldItalic='MGB')
reader=PdfReader(SRC); doc=pdfium.PdfDocument(str(SRC))
W,H=map(float,(reader.pages[3].mediabox.width,reader.pages[3].mediabox.height))
purple='#6350ee'; ink='#26303a'
buf=BytesIO(); c=canvas.Canvas(buf,pagesize=(W,H))

# Rebuild the index image without the obsolete project note.
im=doc[1].render(scale=2).to_pil().convert('RGB')
# Copy an empty band of the same grid background, aligned to the grid period.
im.paste(im.crop((0,1256,1920,1344)),(0,1160))
c.drawImage(ImageReader(im),0,0,width=W,height=H)
c.showPage()

def rect(x,y,w,h,fill,stroke=None,r=0):
    c.setFillColor(fill); c.setStrokeColor(stroke or fill)
    if r: c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=bool(stroke))
    else: c.rect(x,H-y-h,w,h,fill=1,stroke=bool(stroke))
def text(x,y,t,size=11,bold=False,color=ink):
    c.setFont('MGB' if bold else 'MG',size); c.setFillColor(color); c.drawString(x,H-y-size,t)
def para(x,y,t,w,size=11,leading=17,color=ink,bold=False):
    s=ParagraphStyle('body',fontName='MGB' if bold else 'MG',fontSize=size,leading=leading,textColor=color,wordWrap='CJK')
    p=Paragraph(t,s); _,height=p.wrap(w,1000); p.drawOn(c,x,H-y-height); return height

rect(0,154,W,540,'#fafafa')
text(32,179,'PROJECT 01 / PAGE 02',10,True,purple)
text(32,199,'팀원과의 소통방법',27,True,purple)
text(909,183,'04',10,True,'#9a9da5')
rect(32,251,896,2.5,'#252525')
para(32,261,'조장으로서 개발 일정을 함께 조율하고, 매주 보고서에 구현 결과·문제와 원인·다음 작업을 정리해 공유했습니다.',890,11.5,18,bold=True)

# Preserve the original schedule as evidence and give the concrete exchanges room.
rect(32,300,285,351,'#ffffff','#dedee5',8)
text(48,313,'일정과 작업 기록',15,True,purple)
original=doc[3].render(scale=2).to_pil().convert('RGB')
schedule=original.crop((110,720,900,1200))
c.drawImage(ImageReader(schedule),48,H-353-161,width=253,height=161)
para(49,528,'계획서에서 기능별 개발 일정을 확인하고,<br/>주차별 보고서의 완료 항목과 다음 작업을<br/>기준으로 우선순위와 병합 일정을 조율했습니다.',250,10.5,17)
para(49,603,'공유 기준<br/><b>이번 주 한 일 → 문제·수정 → 다음 주 할 일</b>',250,10,16,color='#625e78')

cards=[
('01  구현 결과와 해결이 필요한 문제',
 '좀비 신체 분리·기어가기, 트럭 탑승·기관총 등 담당 기능의 구현 결과를 기록했습니다. 피격 본 이름이 None으로 나오는 현상과 메시 늘어짐은 원인·수정 방법을 남기고, 미해결 항목은 다음 주 작업으로 이어갔습니다.'),
('02  에셋·화면 구성과 작업 우선순위',
 '회의에서 트럭·좀비·맵 에셋을 선정하고, 맵 구성과 인벤토리 UI에 대한 의견을 나눴습니다. 잘린 신체 부위를 바닥에 남길 필요성은 팀 논의 항목으로 정리했으며, 개발 일정을 검토해 먼저 진행할 작업을 정했습니다.'),
('03  병합 일정과 실행 후 피드백',
 '맵을 main에 합칠 시점과 전체 코드·서버 병합 및 테스트를 조율했습니다. 이후 서로의 작업물을 확인하며 서버 동기화와 버그를 점검하고, 중간발표 목표와 각자 맡을 다음 작업을 정리했습니다.'),
]
for i,(title,body) in enumerate(cards):
    y=300+i*120
    rect(331,y,597,111,'#ffffff','#dedee5',8)
    text(347,y+12,title,13,True,purple)
    para(347,y+38,body,565,10.7,16)
text(333,665,'기록 근거: 주차별 보고서 3·5·6·11·18~20주차의 회의 내용 및 작업 기록',8.5,False,'#787c88')
c.showPage(); c.save(); buf.seek(0)
replacements=PdfReader(buf)
writer=PdfWriter(); writer.clone_document_from_reader(reader)
for idx,new in [(1,replacements.pages[0]),(3,replacements.pages[1])]:
    page=writer.pages[idx]
    page.replace_contents(new.get_contents())
    page[NameObject('/Resources')]=new['/Resources'].clone(writer)
writer.add_metadata({'/Title':'박신우 클라이언트 포트폴리오','/Author':'박신우'})
with OUT.open('wb') as f: writer.write(f)
final=pdfium.PdfDocument(str(OUT))
for i in [1,3]: final[i].render(scale=1.5).to_pil().save(BASE/f'revised-{i+1:02}.png')
print(OUT)
print('pages:',len(final),'links:',sum(len(p.get('/Annots',[])) for p in PdfReader(OUT).pages))
