from pathlib import Path
from decimal import Decimal
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.pagebreak import Break
from openpyxl.workbook.properties import CalcProperties
from .domain import KEYS, PROJECT_KEYS
from .io import STAGE_KEYS

NAVY='17304A'; TEAL='147D78'; PALE='EAF4F6'; INK='182D40'; INPUT='155B9D'; WHITE='FFFFFF'; GREY='DDE5EB'
NUM='#,##0.00;[Red](#,##0.00);"-"'
MAX_ROWS=500; FIRST=6; LAST=FIRST+MAX_ROWS-1
P={k:4+i for i,k in enumerate(PROJECT_KEYS)}
LANG=f'Project!$C${P["language"]}'
CUR=f'Project!$C${P["currency"]}'
def label(en,pl): return f'=IF({LANG}="PL","{pl.replace(chr(34),chr(34)*2)}","{en.replace(chr(34),chr(34)*2)}")'
def literal(cell,v):
    if isinstance(v,Decimal): v=float(v)
    cell.value=v
    if isinstance(v,str): cell.data_type='s'
    return cell

def editable(cell,v=None):
    literal(cell,v); cell.font=Font(name='Calibri',size=10,color=INPUT);cell.fill=PatternFill('solid',fgColor=PALE);cell.alignment=Alignment(vertical='center',wrap_text=True)
    return cell

def calc(cell,v,fmt=None):
    cell.value=v; cell.font=Font(name='Calibri',size=10,color=INK); cell.alignment=Alignment(vertical='center',wrap_text=True)
    if fmt: cell.number_format=fmt
    return cell

def band(ws,r,values):
    for i,val in enumerate(values,1):
        c=ws.cell(r,i);c.value=val;c.fill=PatternFill('solid',fgColor=NAVY);c.font=Font(name='Calibri',bold=True,color=WHITE,size=10);c.alignment=Alignment(wrap_text=True,vertical='center')
    ws.row_dimensions[r].height=30

def setup(ws,title,subtitle,widths):
    ws.sheet_view.showGridLines=False;ws.freeze_panes='A6';ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.merge_cells(start_row=1,start_column=1,end_row=1,end_column=len(widths));c=ws.cell(1,1,title);c.font=Font(name='Calibri',size=18,bold=True,color=WHITE);c.fill=PatternFill('solid',fgColor=NAVY);ws.row_dimensions[1].height=34
    ws.merge_cells(start_row=2,start_column=1,end_row=2,end_column=len(widths));ws.cell(2,1,subtitle).font=Font(name='Calibri',size=11,color=TEAL,italic=True);ws.row_dimensions[2].height=22
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.page_setup.orientation='landscape';ws.page_setup.paperSize=ws.PAPERSIZE_A4;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
    ws.sheet_properties.outlinePr.summaryRight=False

def export_workbook(est,path):
    wb=Workbook();wb.remove(wb.active);wb.calculation=CalcProperties(calcMode='auto',fullCalcOnLoad=True,forceFullCalc=True)
    for n in ('Instructions','Project','BOQ','Pricing','Schedule','Proposal','Internal'):wb.create_sheet(n)
    w=wb['Instructions'];setup(w,label('ESTIMATE WORKBOOK','KOSZTORYS'),label('Start here • synthetic example','Zacznij tutaj • dane syntetyczne'),[110,12]);
    texts=[('01  Blue cells are editable. Select language and currency in Project.','01  Niebieskie pola są edytowalne. Wybierz język i walutę w Project.'),('02  Add BOQ rows within 6–505. Do not edit stable key row 4.','02  Dodawaj pozycje BOQ w wierszach 6–505. Nie zmieniaj kluczy w wierszu 4.'),('03  Pricing and Schedule are calculated. Shares are percentages 0–100.','03  Pricing i Schedule obliczają wartości. Udziały podawaj jako procenty 0–100.'),('04  Export only Proposal sheet, never send the whole workbook. Adjust print area after adding rows, or use Python PDF.','04  Eksportuj tylko arkusz Proposal. Po dodaniu pozycji dostosuj zakres wydruku lub użyj generatora PDF.'),('05  Use the CLI for validated imports and separate full PDF reports. Blank input rows are skipped.','05  Użyj CLI do walidowanego importu i dwóch pełnych raportów PDF. Puste wiersze są pomijane.')]
    for r,(e,p) in enumerate(texts,4):w.merge_cells(start_row=r,start_column=1,end_row=r,end_column=2);calc(w.cell(r,1),label(e,p));w.row_dimensions[r].height=32
    w=wb['Project'];setup(w,label('PROJECT SETTINGS','USTAWIENIA PROJEKTU'),label('Editable source fields','Dane wejściowe'),[24,32,74]);band(w,3,['key',label('Field','Pole'),label('Value','Wartość')]);
    trans=['Numer oferty','Rewizja','Język','Waluta','Data','Wykonawca','Adres wykonawcy','Inwestor','Projekt','Lokalizacja','Ważność','Narzut %','Rabat %','Podatek %','Zakres','Wyłączenia','Warunki','Kolor marki']
    for k,pl in zip(PROJECT_KEYS,trans):r=P[k];literal(w.cell(r,1),k);calc(w.cell(r,2),label(k.replace('_',' ').capitalize(),pl));editable(w.cell(r,3),est.project[k]);w.row_dimensions[r].height=45 if k in ('scope','exclusions','terms') else 23
    for k,formula in [('language','"EN,PL"'),('currency','"USD,EUR,PLN"')]:
        dv=DataValidation(type='list',formula1=formula,allow_blank=False);dv.error='Choose a supported value';dv.showErrorMessage=True;w.add_data_validation(dv);dv.add(w.cell(P[k],3))
    for k,hi in [('markup_pct',1000),('discount_pct',100),('tax_pct',100)]:
        dv=DataValidation(type='decimal',operator='between',formula1=0,formula2=hi,allow_blank=False);dv.showErrorMessage=True;w.add_data_validation(dv);dv.add(w.cell(P[k],3))
    w=wb['BOQ'];setup(w,label('BILL OF QUANTITIES','PRZEDMIAR ROBÓT'),label('Input columns A–H • calculations I–M','Dane A–H • kalkulacje I–M'),[16,24,44,12,12,16,16,16,16,16,16,16,16]);
    for i,k in enumerate(KEYS,1):literal(w.cell(4,i),k)
    w.row_dimensions[4].hidden=True
    heads=['ID','Category','Description','Unit','Quantity','Materials/unit','Labour/unit','Other/unit','Direct cost','Before discount','Net sale','Tax','Gross sale'];pls=['ID','Kategoria','Opis','Jednostka','Ilość','Materiały/jedn.','Robocizna/jedn.','Inne/jedn.','Koszt własny','Przed rabatem','Sprzedaż netto','Podatek','Brutto'];band(w,5,[label(e,p) for e,p in zip(heads,pls)])
    for r in range(FIRST,LAST+1):
        item=est.items[r-FIRST] if r-FIRST<len(est.items) else None
        for i,k in enumerate(KEYS,1):c=editable(w.cell(r,i),getattr(item,k) if item else None);c.number_format='0.0000' if i>=6 else '0.####' if i==5 else 'General'
        for col,f in zip('IJKLM',[f'ROUND(E{r}*SUM(F{r}:H{r}),2)',f'ROUND(I{r}*(1+Project!$C${P["markup_pct"]}/100),2)',f'ROUND(J{r}*(1-Project!$C${P["discount_pct"]}/100),2)',f'ROUND(K{r}*Project!$C${P["tax_pct"]}/100,2)',f'K{r}+L{r}']):calc(w[f'{col}{r}'],f'=IF(A{r}="","",{f})',NUM)
    w.auto_filter.ref=f'A5:M{LAST}';w.print_title_rows='5:5';w.print_area=f'A1:M{FIRST+len(est.items)-1}'
    for rng,lo in [(f'E6:E{LAST}',0.0001),(f'F6:H{LAST}',0)]:
        dv=DataValidation(type='decimal',operator='between',formula1=lo,formula2=1000000000,allow_blank=True);dv.showErrorMessage=True;w.add_data_validation(dv);dv.add(rng)
    w=wb['Pricing'];setup(w,label('PRICE SUMMARY','PODSUMOWANIE CENY'),label('Internal calculations • currency from Project','Wewnętrzne kalkulacje • waluta z Project'),[32,24,30]);band(w,4,[label('Metric','Wskaźnik'),label('Amount','Wartość'),label('Currency','Waluta')]);
    for r,(e,p,f) in enumerate([('Direct cost','Koszt własny',f'SUM(BOQ!I6:I{LAST})'),('Before discount','Przed rabatem',f'SUM(BOQ!J6:J{LAST})'),('Net sales','Netto',f'SUM(BOQ!K6:K{LAST})'),('Tax','Podatek',f'SUM(BOQ!L6:L{LAST})'),('Gross sales','Brutto',f'SUM(BOQ!M6:M{LAST})'),('Profit','Zysk kalkulacyjny','B7-B5'),('Margin','Marża','IF(B7=0,"",B10/B7)')],5):calc(w.cell(r,1),label(e,p));calc(w.cell(r,2),'='+f,'0.00%' if r==11 else NUM);calc(w.cell(r,3),'='+CUR if r!=11 else '=IF(B7=0,"N/A", "")')
    for col in 'ABC':
        w[f'{col}9'].fill=PatternFill('solid',fgColor=TEAL);w[f'{col}9'].font=Font(name='Calibri',size=11,color=WHITE,bold=True)
    band(w,14,[label('Category','Kategoria'),label('Net sales','Netto'),label('Cost','Koszty')]);
    for r,cat in enumerate(dict.fromkeys(x.category for x in est.items),15):editable(w.cell(r,1),cat);calc(w.cell(r,2),f'=SUMIF(BOQ!B6:B{LAST},A{r},BOQ!K6:K{LAST})',NUM);calc(w.cell(r,3),f'=SUMIF(BOQ!B6:B{LAST},A{r},BOQ!I6:I{LAST})',NUM)
    w=wb['Schedule'];setup(w,label('MILESTONES','ETAPY'),label('Shares must total 100%','Udziały razem 100%'),[44,20,20,22]);
    for i,k in enumerate(STAGE_KEYS,1):literal(w.cell(4,i),k)
    w.row_dimensions[4].hidden=True;band(w,5,[label('Stage','Etap'),label('Due','Termin'),label('Share %','Udział %'),label('Payment','Płatność')]);
    for r in range(6,36):
        s=est.stages[r-6] if r-6<len(est.stages) else None
        for i,k in enumerate(STAGE_KEYS,1):editable(w.cell(r,i),getattr(s,k) if s else None)
        prev='0' if r==6 else f'SUM(D6:D{r-1})';calc(w.cell(r,4),f'=IF(A{r}="","",IF(COUNTA(A{r+1}:A35)=0,Pricing!$B$9-{prev},ROUND(Pricing!$B$9*C{r}/100,2)))' if r<35 else f'=IF(A{r}="","",Pricing!$B$9-{prev})',NUM)
    calc(w['B37'],label('Total share','Suma udziałów'));calc(w['C37'],'=SUM(C6:C35)');calc(w['D37'],'=SUM(D6:D35)',NUM);calc(w['A38'],'=IF(ABS(C37-100)<0.000001,"OK","ERROR: shares must total 100%")')
    w=wb['Proposal'];setup(w,label('CONTRACTOR ESTIMATE','OFERTA WYKONAWCY'),label('CUSTOMER COPY • export only this sheet','DLA INWESTORA • eksportuj tylko ten arkusz'),[16,25,48,13,12,20]);w.page_setup.orientation='portrait';
    for r,k in enumerate(('estimate_id','project_name','contractor','contractor_address','client','location','date','valid_until','currency','scope','exclusions','terms'),4):calc(w.cell(r,1),label(k.replace('_',' ').capitalize(),trans[PROJECT_KEYS.index(k)]));w.merge_cells(start_row=r,start_column=2,end_row=r,end_column=6);calc(w.cell(r,2),f'=Project!C{P[k]}');w.row_dimensions[r].height=40 if k in ('scope','exclusions','terms') else 22
    calc(w['A16'],label('NET / TAX / GROSS','NETTO / PODATEK / BRUTTO'));calc(w['B16'],'=Pricing!B7',NUM);calc(w['C16'],'=Pricing!B8',NUM);calc(w['D16'],'=Pricing!B9',NUM);calc(w['E16'],'='+CUR)
    w.row_dimensions[16].height=34
    band(w,18,[label('Stage','Etap'),label('Due','Termin'),label('Share %','Udział %'),label('Payment','Płatność'),'',''])
    for r in range(19,19+len(est.stages)):
        z=r-13
        for i,col in enumerate('ABCD',1):calc(w.cell(r,i),f'=Schedule!{col}{z}',NUM if i==4 else None)
    header=20+len(est.stages)
    band(w,header,[label(e,p) for e,p in zip(['ID','Category','Description','Unit','Quantity','Net price'],['ID','Kategoria','Opis','Jednostka','Ilość','Netto'])])
    for r in range(header+1,header+1+MAX_ROWS):
        z=r-header+5
        for i,col in enumerate('ABCDEK',1):calc(w.cell(r,i),f'=IF(BOQ!A{z}="","",BOQ!{col}{z})',NUM if i==6 else None)
    w.print_area=f'A1:F{header+len(est.items)}';w.print_title_rows=f'{header}:{header}'
    w=wb['Internal'];setup(w,label('INTERNAL • DO NOT SHARE','WEWNĘTRZNE • NIE UDOSTĘPNIAĆ'),label('Commercial controls','Kontrola kalkulacji'),[32,24,30]);band(w,4,[label('Metric','Wskaźnik'),label('Amount','Wartość'),label('Currency','Waluta')]);
    for r in range(5,12):
        for i,col in enumerate('ABC',1):calc(w.cell(r,i),f'=Pricing!{col}{r}',NUM if i==2 and r!=11 else '0.00%' if i==2 else None)
    calc(w['A14'],label('Schedule total %','Suma udziałów %'));calc(w['B14'],'=Schedule!C37');calc(w['A15'],label('Payment check','Kontrola płatności'));calc(w['B15'],'=IF(ABS(Schedule!D37-Pricing!B9)<0.005,"OK","ERROR")')
    wb.active=0;Path(path).parent.mkdir(parents=True,exist_ok=True);wb.save(path);wb.close()
