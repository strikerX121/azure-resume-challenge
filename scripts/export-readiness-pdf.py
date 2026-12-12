"""Export the approved master only. Requires reportlab==5.1.3.
Run: python scripts/export-readiness-pdf.py
Never reads or writes either CV alias. Uses bundled Vera fonts, no network.
"""
from pathlib import Path
from hashlib import sha256
from html import escape
import json
import re
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether, PageBreak, HRFlowable
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / 'src/content/resources/copilot-staff-readiness.md'
OUTPUT = ROOT / 'public/resources/ai-copilot-staff-readiness-checklist.pdf'
text = MASTER.read_text(encoding='utf-8').replace('\r\n', '\n')
assert sha256(text.encode()).hexdigest() == '1ede5186da941cd6c8151a9969e1cc77c1d9c5f5929c354e7fc56a2a5ea4a4d6', 'Approved master changed; review required'
fonts = Path(reportlab.__file__).parent / 'fonts'
for name, filename in [('Vera', 'Vera.ttf'), ('VeraBold', 'VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(fonts / filename)))
pdfmetrics.registerFontFamily('Vera', normal='Vera', bold='VeraBold', italic='Vera', boldItalic='VeraBold')
styles = {
    'body': ParagraphStyle('body', fontName='Vera', fontSize=10.5, leading=15.5, textColor=HexColor('#202833'), spaceAfter=9),
    'field': ParagraphStyle('field', fontName='Vera', fontSize=10.5, leading=14, textColor=HexColor('#202833'), spaceAfter=4),
    'title': ParagraphStyle('title', fontName='VeraBold', fontSize=23, leading=29, textColor=HexColor('#182738'), spaceAfter=20),
    'h2': ParagraphStyle('h2', fontName='VeraBold', fontSize=15, leading=20, spaceBefore=17, spaceAfter=10, keepWithNext=True, textColor=HexColor('#182738')),
    'h3': ParagraphStyle('h3', fontName='VeraBold', fontSize=11, leading=16, spaceBefore=9, spaceAfter=5, keepWithNext=True, textColor=HexColor('#182738')),
}
def inline(line):
    safe = re.sub(r'https://[^\s<]+', lambda m: '<a href="'+m[0]+'" color="#154b75"><font size="9"><u>'+m[0]+'</u></font></a>', escape(line))
    return re.sub(r'\[M\d(?:, M\d)*\]', lambda m: '<nobr>'+m[0]+'</nobr>', safe)
flow = []
worksheet = False
exercise_start = None
for block in text.strip().split('\n\n'):
    heading = re.fullmatch(r'(#{1,3}) (.+)', block)
    if heading:
        if re.match(r'^[A-F]\. ', heading[2]):
            flow.append(PageBreak())
        if heading[2] == 'Decision worksheet':
            flow.append(PageBreak())
            worksheet = True
        elif heading[2] == 'Want help deciding what to address first?':
            flow.append(PageBreak())
            worksheet = False
        flow.append(Paragraph(inline(heading[2]), styles['title' if len(heading[1]) == 1 else 'h2']))
        continue
    lines = block.splitlines()
    if lines[0].startswith('19. '):
        exercise_start = len(flow)
    elif lines[0].startswith('20. ') and exercise_start is not None:
        flow[exercise_start:] = [KeepTogether(flow[exercise_start:])]
    if '____' in block:
        fields = []
        for line in lines:
            for field in re.split(r'  +', line):
                fields.extend([Paragraph(inline(field), styles['field']), Spacer(1, 8), HRFlowable(width='100%', thickness=0.4, color=HexColor('#8995a1')), Spacer(1, 3)])
        flow.append(KeepTogether(fields))
    elif worksheet and lines[0] == 'Choose one:':
        flow.append(KeepTogether([Paragraph('<br/>'.join(map(inline, lines)), styles['body'])]))
    elif re.match(r'^\d+\. [^_]', lines[0]) and not lines[0].startswith('1. Gap:'):
        check = [Paragraph(inline(lines[0]), styles['h3']), Paragraph('<br/>'.join(map(inline, lines[1:])), styles['body'])]
        if lines[0].startswith('19. '):
            flow.extend(check)  # The full practice exercise is grouped once above.
        else:
            flow.append(KeepTogether([*check]))
    else:
        paragraph = Paragraph('<br/>'.join(inline(line) for line in lines), styles['body'])
        flow.append(KeepTogether([paragraph]) if lines[0].startswith('Safety gate:') else paragraph)

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Vera', 8)
    canvas.setFillColor(HexColor('#536171'))
    canvas.drawString(54, 30, 'AI & Copilot Staff Readiness Checklist | December 12, 2026')
    canvas.drawRightString(A4[0]-54, 30, str(doc.page))
    canvas.restoreState()
OUTPUT.parent.mkdir(exist_ok=True)
doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=48, leftMargin=48, topMargin=46, bottomMargin=54, title='The AI & Copilot Staff Readiness Checklist', author='Antonio Cumberbatch', invariant=1, pageCompression=1)
doc.build(flow, onFirstPage=footer, onLaterPages=footer)
metadata = {'file': OUTPUT.name, 'sha256': sha256(OUTPUT.read_bytes()).hexdigest(), 'bytes': OUTPUT.stat().st_size, 'master_sha256': sha256(text.encode()).hexdigest(), 'pages': doc.page, 'generator': 'reportlab ' + reportlab.Version}
(ROOT/'src/data/readiness-pdf.json').write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
print(json.dumps(metadata, indent=2))
