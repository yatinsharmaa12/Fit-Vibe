from pathlib import Path
import re, html
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted, KeepTogether, Flowable
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'output/pdf/FitVibe-Interview-Prep-Guide.pdf'
for name,file in [('Body','Arial.ttf'),('BodyBold','Arial Bold.ttf'),('BodyItalic','Arial Italic.ttf')]:
 pdfmetrics.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+file))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='BodyItalic',boldItalic='BodyBold')
INK=colors.HexColor('#172019'); MUTED=colors.HexColor('#647067'); YELLOW=colors.HexColor('#efc934'); PALE=colors.HexColor('#faf6df'); LINE=colors.HexColor('#dfe5de')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='B',fontName='Body',fontSize=10,leading=13.4,textColor=INK,spaceAfter=6))
styles.add(ParagraphStyle(name='H',fontName='BodyBold',fontSize=21,leading=25,spaceAfter=13,textColor=INK))
styles.add(ParagraphStyle(name='Sub',fontName='BodyBold',fontSize=11.3,leading=14.5,spaceBefore=8,spaceAfter=5,textColor=INK,keepWithNext=True))
styles.add(ParagraphStyle(name='SmallB',fontName='Body',fontSize=8,leading=11,textColor=MUTED,spaceAfter=6))
styles.add(ParagraphStyle(name='Tag',fontName='BodyBold',fontSize=8.5,leading=12,textColor=MUTED,spaceAfter=10))
styles.add(ParagraphStyle(name='Callout',fontName='Body',fontSize=9.6,leading=13,textColor=INK,borderPadding=8,backColor=PALE,spaceBefore=8,spaceAfter=10))
styles.add(ParagraphStyle(name='Cell',fontName='Body',fontSize=8.5,leading=11.5,textColor=INK))
styles.add(ParagraphStyle(name='CellH',fontName='BodyBold',fontSize=8.5,leading=11.5,textColor=colors.white))
styles.add(ParagraphStyle(name='CodeBlock',fontName='Courier',fontSize=7.8,leading=10.4,backColor=colors.HexColor('#f2f5f1'),borderPadding=10,spaceBefore=6,spaceAfter=10))

def normalize(s):
 return s.replace('\u2014',' - ').replace('\u2013','-').replace('\u2011','-').replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2026','...')
def inline(s):
 s=html.escape(normalize(s))
 s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
 if s.startswith('https://'): s=f'<link href="{s}" color="#345c8b">{s}</link>'
 return s

def p(s,style='B'): return Paragraph(inline(s),styles[style])

class Diagram(Flowable):
 def __init__(self,kind): Flowable.__init__(self);self.kind=kind;self.width=487;self.height=143 if kind!='states' else 90
 def draw(self):
  c=self.canv
  c.scale(1,0.78 if self.kind!='states' else 0.9)
  if self.kind=='states':
   labels=[('START','Find valid start'),('READY','Leave start'),('MOVING','Reach middle'),('MIDDLE','Return + checks')]
   for i,(a,b) in enumerate(labels): self.box(i*123,33,112,49,a,b)
   for i in range(3): self.arrow(i*123+112,58,(i+1)*123,58)
   c.setFont('Body',8);c.setFillColor(MUTED);c.drawString(0,12,'Accepted rep resets to READY. Invalid attempts reset according to the failure.')
  else:
   rows={
   'current':[[('CAMERA','Frames remain local'),('MOVENET','17 landmarks'),('REP RULES','Count + feedback')],[('BROWSER SYNC','Exercise + reps + ID'),('NEXT.JS API','Auth + validation'),('MONGODB','Durable records')],[('GOOGLE / SMTP','Identity + email'),('REDIS','Cache + rate limits'),('READ VIEWS','Rank + rewards')]],
   'improved':[[('SETUP','Camera + calibration'),('QUALITY GATE','Confidence + visibility'),('INFERENCE','Versioned pose model')],[('FILTER','Stable landmarks'),('FEATURES','Angles + movement'),('STATE MACHINE','Dwell + range + time')],[('FEEDBACK','Reason + next action'),('LOCAL OUTBOX','Stable pending batches'),('SERVER','Validate + persist')]],
   'durable':[[('CLIENT OUTBOX','Stable ID + sequence'),('INGESTION','Auth + policy checks'),('TRANSACTION','Event + ledger + totals')],[('DB OUTBOX','Commit with changes'),('RETRY WORKER','Idempotent handlers'),('PROJECTIONS','Challenges + ranks')],[('RECONCILIATION','Detect missing effects'),('MONGODB','Authoritative state'),('REDIS / EMAIL','Derived or external')]]}[self.kind]
   for row,items in enumerate(rows):
    y=131-row*60
    for col,(a,b) in enumerate(items): self.box(col*166,y,153,46,a,b)
    if row < 2 or self.kind == 'improved':
     for col in range(2): self.arrow(col*166+153,y+23,(col+1)*166,y+23)
   c.setFillColor(MUTED);c.setFont('BodyItalic',7.5);c.drawString(0,0,'CURRENT topology' if self.kind=='current' else 'PROPOSED design - not implemented')
 def box(self,x,y,w,h,a,b):
  c=self.canv;c.setFillColor(colors.HexColor('#f2f5f1'));c.setStrokeColor(LINE);c.roundRect(x,y,w,h,6,fill=1,stroke=1)
  c.setFillColor(YELLOW);c.rect(x+10,y+h-12,18,3,fill=1,stroke=0)
  c.setFillColor(INK);c.setFont('BodyBold',8.1);c.drawString(x+10,y+22,a)
  c.setFillColor(MUTED);c.setFont('Body',7.4);c.drawString(x+10,y+9,b)
 def arrow(self,x,y,x2,y2):
  c=self.canv;c.setStrokeColor(MUTED);c.setLineWidth(.6);c.line(x+2,y,x2-3,y2);c.line(x2-6,y2+2,x2-3,y2);c.line(x2-6,y2-2,x2-3,y2)

class Doc(SimpleDocTemplate):
 def afterFlowable(self,flowable):
  if isinstance(flowable,Paragraph) and getattr(flowable,'chapter',False):
   title=flowable.getPlainText();key='section-'+str(self.seq.nextf('chapter'))
   self.canv.bookmarkPage(key);self.canv.addOutlineEntry(title,key,0,False)
   if not title.startswith('Appendix B'): self.notify('TOCEntry',(0,title,self.page,key))

def page(canvas,doc):
 canvas.saveState();w,h=A4
 if doc.page>1:
  canvas.setFillColor(MUTED);canvas.setFont('Body',8);canvas.drawString(54,h-31,'FITVIBE / INTERVIEW PREP GUIDE')
  canvas.setStrokeColor(LINE);canvas.line(54,h-42,w-54,h-42)
  canvas.setFont('Body',7.5);canvas.drawString(54,26,'Code-grounded study edition | 29 October 2026')
  canvas.drawRightString(w-54,26,str(doc.page))
 canvas.restoreState()

def chapter(title,part):
 story.extend([PageBreak(),p(part,'Tag')]);head=p(title,'H');head.chapter=True;story.append(head)

story=[]
story.extend([Spacer(1,55),p('FITVIBE / ENGINEERING STUDY EDITION','Tag'),Spacer(1,28)])
story.append(Paragraph('Make every<br/>answer count.',ParagraphStyle('CoverTitle',fontName='BodyBold',fontSize=47,leading=52,textColor=INK)))
story.extend([Spacer(1,20),p('The complete interview preparation guide','H'),p('Architecture. Code. Tradeoffs. Failure cases.','Sub'),Spacer(1,20)])
story.append(p('Prepared for Yatin Sharma. A detailed companion to the FitVibe repository, written in simple language and designed for step-by-step study.'))
story.extend([Spacer(1,22),p('44 chapters  /  126 interview questions  /  4 architecture diagrams','Sub'),p('Worked examples, exact exercise thresholds, annotated code excerpts, a prioritized roadmap and a seven-day study plan.'),Spacer(1,24),p('CURRENT implementation is separated from PROPOSED improvements throughout. This is a study guide, not a claim of production certification or measured fitness accuracy.','Callout'),Spacer(1,20),p('SOURCE SNAPSHOT 532afbb\n29 OCTOBER 2026','Tag')])
story.extend([PageBreak(),p('CONTENTS','Tag'),p('Your route through the system','H'),p('Start with the pitch, then follow the camera-to-database path. Use the PDF bookmarks or click a section below to jump directly to it.')])
toc=TableOfContents();toc.levelStyles=[ParagraphStyle('TOCEntry',fontName='Body',fontSize=9.2,leading=13.4,spaceBefore=2,textColor=INK,leftIndent=0,firstLineIndent=0,rightIndent=24)];story.append(toc)
source=normalize((ROOT/'output/pdf/source/guide.md').read_text())
allrefs=[]
sections=re.split(r'^# ',source,flags=re.M)[1:]
for section in sections:
 lines=section.splitlines();title=lines.pop(0).strip();part='FITVIBE';refs=[]
 for line in lines:
  if line.startswith('@part '): part=line[6:]
  if line.startswith('@refs '): refs=[x.strip() for x in line[6:].split(';')];allrefs.extend(refs)
 chapter(title,part)
 i=0
 while i<len(lines):
  line=lines[i].strip();i+=1
  if not line or line.startswith('@part ') or line.startswith('@refs '):continue
  if line.startswith('@diagram '):story.extend([Diagram(line.split()[1]),Spacer(1,12)]);continue
  if line.startswith('## '):story.append(p(line[3:],'Sub'));continue
  if line.startswith('```'):
   code=[]
   while i<len(lines) and not lines[i].startswith('```'): code.append(lines[i]);i+=1
   i+=1;story.append(Preformatted('\n'.join(code),styles['CodeBlock'],maxLineLength=88,splitChars=' ,'));continue
  if line.startswith('|'):
   rows=[line]
   while i<len(lines) and lines[i].strip().startswith('|'):rows.append(lines[i].strip());i+=1
   parsed=[[x.strip() for x in r.strip('|').split('|')] for r in rows]
   n=len(parsed[0]);widths=([105,382] if n==2 else [125,175,187] if n==3 else [106,115,110,64,92])
   data=[[p(x,'CellH' if ri==0 else 'Cell') for x in row] for ri,row in enumerate(parsed)]
   table=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
   table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),INK),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f6f2')]),('LINEBELOW',(0,0),(-1,-1),.4,LINE)]))
   story.extend([table,Spacer(1,10)]);continue
  if line.startswith('> '):story.append(p(line[2:],'Callout'));continue
  if line.startswith('- '):story.append(p('• '+line[2:]));continue
  story.append(p(line))
 if refs:
  story.extend([Spacer(1,5),p('Code: '+' · '.join(refs),'SmallB')])

chapter('Appendix A | Code navigation index','REFERENCE')
story.append(p('Paths are relative to the repository root. Locations reflect the reviewed snapshot; use symbol search after later edits.'))
for path in dict.fromkeys(allrefs):
 file=ROOT/path
 if not file.exists():continue
 text=file.read_text(); symbols=[]
 for n,line in enumerate(text.splitlines(),1):
  match=re.search(r'(?:export\s+)?(?:async\s+)?function\s+(\w+)|export\s+const\s+(\w+)|(?:const|let)\s+(\w+Schema)\s*=',line)
  if match: symbols.append(f'{next(x for x in match.groups() if x)} (L{n})')
 story.append(p('**'+path+'**','SmallB'));story.append(p('; '.join(symbols[:8]) if symbols else 'Read the configuration or component from line 1.','SmallB'));story.append(Spacer(1,3))

excerpts=[
('1. Lazy model loading','lib/pose-engine.ts',1,24,'The shared promise caches module loading. It does not persist a detector or a workout. A rejected promise is cleared so later attempts can try again.'),
('2. Confidence-gated angles','lib/pose.ts',9,37,'The angle uses B as its vertex. getAngle requires all three confidence scores. It returns null to mean unavailable, which is different from an angle of zero.'),
('3. Final repetition checks','lib/exercise-counter.ts',177,202,'A complete state sequence still has to pass duration and observed range. Notice the timer and extrema are part of state; a single pose cannot establish these.'),
('4. Client batch submission','hooks/useExerciseCounter.ts',319,360,'Find crypto.randomUUID inside the request construction. This is why retry identity must be created earlier and persisted with the pending payload. Also note that custom poses are not in EXERCISE_MAP.'),
('5. Workout persistence boundary','app/api/user/update/route.ts',70,104,'The event insert and account increment are separate operations. Notice the plural tokens update versus the singular token schema. A duplicate event returns before totals or challenge evaluation.'),
('6. Conditional challenge award','lib/challenge-progress.ts',31,51,'The completion marker and token increment live in one update on one document. The filter is essential: it prevents a second successful completion claim for the same embedded challenge.'),
('7. Purchase debit and record','app/api/user/purchase/route.ts',45,83,'The conditional debit protects against negative spending through this path. It does not roll back when the following Purchase.create fails. A transaction and stable purchase request identity close that gap.'),
('8. OTP verification and consumption','lib/otp.ts',26,58,'Expiry is checked in application code even though a TTL index exists. Successful consumption uses deletedCount. Failed-attempt accounting still spans multiple operations and needs concurrency tests.')]
for title,path,start,end,note in excerpts:
 chapter('Appendix B | '+title,'ANNOTATED SOURCE')
 story.append(p(path+' | reviewed lines '+str(start)+'-'+str(end),'SmallB'))
 code=(ROOT/path).read_text().splitlines(); selected=code[start-1:min(end,len(code))]
 numbered=[]
 import textwrap
 for idx,line in enumerate(selected,start):
  wrapped=textwrap.wrap(normalize(line),width=86,replace_whitespace=False,drop_whitespace=False) or ['']
  numbered.append(f'{idx:>3}  {wrapped[0]}'); numbered.extend('     '+x for x in wrapped[1:])
 story.append(Preformatted('\n'.join(numbered),styles['CodeBlock']))
 story.append(p('WHAT TO NOTICE','Sub'));story.append(p(note));story.append(p('Practice explaining the input, the side effect, the failure boundary and the test you would write.','Callout'))

doc=Doc(str(OUT),pagesize=A4,rightMargin=54,leftMargin=54,topMargin=57,bottomMargin=44,title='FitVibe - Interview Prep Guide',author='Prepared for Yatin Sharma',subject='Architecture, code walkthroughs, technology choices and interview questions')
doc.multiBuild(story,onFirstPage=page,onLaterPages=page)
r=PdfReader(str(OUT)); print('PDF:',OUT);print('Pages:',len(r.pages));print('Words in authored guide:',len(source.split()));print('Size:',OUT.stat().st_size)
