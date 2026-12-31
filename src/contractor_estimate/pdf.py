from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, LongTable, KeepTogether

NAVY=colors.HexColor('#17304A'); TEAL=colors.HexColor('#147D78'); GREY=colors.HexColor('#DDE5EB'); PALE=colors.HexColor('#EAF4F6'); INK=colors.HexColor('#182D40')
FONTS=Path(__file__).parent/'fonts'
def register():
    if 'DejaVu' not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont('DejaVu',str(FONTS/'DejaVuSans.ttf')));pdfmetrics.registerFont(TTFont('DejaVu-Bold',str(FONTS/'DejaVuSans-Bold.ttf')))
        pdfmetrics.registerFontFamily('DejaVu',normal='DejaVu',bold='DejaVu-Bold')

def generate(est,path,internal=False,logo=None):
    register(); p=est.project;pl=p['language']=='PL'; l=lambda e,t:t if pl else e; currency=p['currency']; totals=est.totals; accent=colors.HexColor(p['brand_color'])
    # Keep headings high contrast even with a light custom accent.
    logo_reader=None
    if logo is not None:
        logo=Path(logo)
        if logo.suffix.lower() not in ('.png','.jpg','.jpeg') or logo.stat().st_size>2_000_000: raise ValueError('Logo: PNG/JPEG, maximum 2 MB')
        with Image.open(logo) as im:
            if im.width*im.height>4_000_000: raise ValueError('Logo: maximum 4 megapixels')
            im.verify()
        logo_reader=ImageReader(str(logo))
    def fmt(x):
        s=f'{x:,.2f}'
        return s.replace(',',' ').replace('.',',') if pl else s
    def amount(x):return fmt(x)+' '+currency
    normal=ParagraphStyle('normal',fontName='DejaVu',fontSize=9.6,leading=14,textColor=INK,spaceAfter=5)
    small=ParagraphStyle('small',parent=normal,fontSize=8,leading=11,spaceAfter=0)
    right=ParagraphStyle('right',parent=small,alignment=TA_RIGHT)
    header=ParagraphStyle('header',parent=small,fontName='DejaVu-Bold',textColor=colors.white)
    heading=ParagraphStyle('heading',parent=normal,fontName='DejaVu-Bold',fontSize=22,leading=27,spaceBefore=10,spaceAfter=12,textColor=NAVY)
    sub=ParagraphStyle('sub',parent=normal,fontName='DejaVu-Bold',fontSize=12,leading=16,spaceBefore=10,spaceAfter=7,textColor=TEAL)
    badge=ParagraphStyle('badge',parent=sub,fontSize=10,textColor=TEAL)
    def para(x,style=normal):return Paragraph(escape(str(x)).replace('\n','<br/>'),style)
    def table(headers,rows,widths,numeric=()):
        arr=[[para(h,header) for h in headers]]+[[para(v,right if i in numeric else small) for i,v in enumerate(row)] for row in rows]
        tbl=LongTable(arr,colWidths=[w*mm for w in widths],repeatRows=1,hAlign='LEFT');tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),1,TEAL)]));return tbl
    story=[]
    title=l('INTERNAL COST REPORT','RAPORT KOSZTÓW WEWNĘTRZNYCH') if internal else l('CONTRACTOR ESTIMATE','OFERTA WYKONAWCY')
    status=l('INTERNAL • DO NOT SHARE','WEWNĘTRZNE • NIE UDOSTĘPNIAĆ') if internal else l('CUSTOMER COPY','DLA INWESTORA')
    story += [para(status,badge),para(title,heading),para(p['project_name'],sub),para(p['contractor']),Spacer(1,8*mm)]
    meta=[(l('Estimate / revision','Oferta / rewizja'),p['estimate_id']+' / '+p['revision']),(l('Prepared','Data'),p['date']),(l('Valid until','Ważność'),p['valid_until']),(l('Contractor address','Adres wykonawcy'),p['contractor_address']),(l('Client','Inwestor'),p['client']),(l('Location','Lokalizacja'),p['location']),(l('Currency','Waluta'),currency)]
    story.append(table([l('Project details','Dane projektu'),l('Value','Wartość')],meta,[52,116]));story.append(Spacer(1,12*mm))
    summary=[(l('Net sales','Wartość netto'),amount(totals['net'])),(l('Tax','Podatek'),amount(totals['tax'])),(l('Gross offer','Wartość brutto'),amount(totals['gross']))]
    if internal: summary=[(l('Direct cost','Koszt własny'),amount(totals['cost'])),(l('Markup','Narzut'),fmt(p['markup_pct'])+'%'),(l('Discount','Rabat'),fmt(p['discount_pct'])+'%'),(l('Profit','Zysk kalkulacyjny'),amount(totals['profit'])),(l('Margin','Marża'),fmt(totals['margin_pct'])+'%' if totals['margin_pct'] is not None else 'N/A')]+summary
    story.append(table([l('Financial summary','Podsumowanie finansowe'),currency],summary,[108,60],(1,)));story.append(Spacer(1,7*mm));story.append(para(l('Demo data only • not a contractual document.','Wyłącznie dane syntetyczne • bez skutków prawnych.'),small))
    story += [PageBreak(),para(l('Detailed works','Szczegóły prac'),heading),para(l('Scope of works','Zakres robót'),sub),para(p['scope'])]
    if internal:
        rows=[(x.item.item_id,x.item.description,f'{x.item.quantity:g} {x.item.unit}',fmt(x.cost),fmt(x.net),fmt(x.profit)) for x in est.lines]; headers=[l('ID','ID'),l('Description','Opis'),l('Qty','Ilość'),l('Cost','Koszt'),l('Net','Netto'),l('Profit','Zysk')]; widths=[18,56,22,24,24,24]
    else:
        rows=[(x.item.item_id,x.item.category,x.item.description,f'{x.item.quantity:g} {x.item.unit}',fmt(x.net)) for x in est.lines]; headers=['ID',l('Category','Kategoria'),l('Description','Opis'),l('Qty','Ilość'),l('Net','Netto')]; widths=[19,35,62,24,28]
    story.append(table(headers,rows,widths,tuple(range(3,len(headers)))));story.append(Spacer(1,4*mm));story.append(para(l('Total net: ','Razem netto: ')+amount(totals['net']),sub))
    story += [PageBreak(),para(l('Project milestones','Etapy projektu'),heading),para(l('Schedule & payment plan','Harmonogram i plan płatności'),sub),table([l('Stage','Etap'),l('Due','Termin'),l('Share','Udział'),l('Payment','Płatność')],[(s.name,s.due,fmt(s.share)+'%',amount(a)) for s,a in est.payments],[63,34,25,46],(2,3)),Spacer(1,7*mm),para(l('Total gross: ','Razem brutto: ')+amount(totals['gross']),sub)]
    if internal:
        cats={}
        for x in est.lines:
            z=cats.setdefault(x.item.category,[0,0,0]);z[0]+=x.cost;z[1]+=x.net;z[2]+=x.profit
        story += [para(l('Category profitability','Rentowność kategorii'),sub),table([l('Category','Kategoria'),l('Cost','Koszt'),l('Net','Netto'),l('Profit','Zysk')],[(n,*map(fmt,v)) for n,v in cats.items()],[66,34,34,34],(1,2,3))]
        if totals['profit']<0 or totals['net']==0:story.append(para(l('WARNING: negative profit or zero net sale.','UWAGA: ujemny zysk lub zerowa sprzedaż.')))
    story += ([PageBreak()] if internal else [Spacer(1,12*mm)]) + [para(l('Terms & exclusions','Warunki i wyłączenia'),heading),para(l('Scope and assumptions','Zakres i założenia'),sub),para(p['scope']),para(l('Exclusions','Wyłączenia'),sub),para(p['exclusions']),para(l('Commercial terms','Warunki handlowe'),sub),para(p['terms']),Spacer(1,8*mm),para(l('Validity: ','Ważność: ')+p['valid_until'],sub)]
    if internal:story.append(para(l('Do not distribute outside the estimating team. Values are calculated from unrounded source inputs and rounded per line.','Nie przekazywać poza zespół kosztorysujący. Kwoty zaokrąglane na poziomie pozycji.')))
    def frame(c,d):
        W,H=A4;c.setFillColor(NAVY);c.rect(0,H-8*mm,W,8*mm,fill=1,stroke=0);c.setFillColor(accent);c.rect(0,H-8*mm,35*mm,8*mm,fill=1,stroke=0);c.setFont('DejaVu-Bold',8);c.setFillColor(NAVY);c.drawString(21*mm,H-16*mm,(p['contractor'][:45]+'  /  ESTIMATE STUDIO').upper());
        if logo_reader:
            iw,ih=logo_reader.getSize();scale=min(26*mm/iw,9*mm/ih);c.drawImage(logo_reader,W-21*mm-iw*scale,H-19*mm,iw*scale,ih*scale,mask='auto');
        c.setStrokeColor(GREY);c.line(21*mm,19*mm,W-21*mm,19*mm);c.setFont('DejaVu',7);c.drawString(21*mm,13*mm,status+'  |  '+p['estimate_id'][:35]);c.drawRightString(W-21*mm,13*mm,str(d.page))
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    doc=SimpleDocTemplate(str(path),pagesize=A4,leftMargin=21*mm,rightMargin=21*mm,topMargin=26*mm,bottomMargin=25*mm,title=title,author='Contractor Estimate Generator')
    doc.build(story,onFirstPage=frame,onLaterPages=frame)
