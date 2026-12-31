import csv
from decimal import Decimal as D
from pathlib import Path
import pytest
from openpyxl import Workbook, load_workbook
from pypdf import PdfReader
from contractor_estimate.demo import demo
from contractor_estimate.domain import KEYS, ValidationError, validate
from contractor_estimate.io import read_workbook, import_boq
from contractor_estimate.workbook import export_workbook
from contractor_estimate.pdf import generate
from contractor_estimate.cli import main

def reference(**overrides):
    p=demo().project.copy(); p.update(overrides)
    item=dict(zip(KEYS,['TEST-01','Reference','One synthetic item','pcs','10','50','30','20']))
    stages=[(i,dict(name=f'Stage {i}',due='2027-02-01',share=s)) for i,s in enumerate([30,40,30],1)]
    return p,item,stages

def test_reference():
    p,i,s=reference(); est=validate(p,[(2,i)],s)
    assert est.totals=={'cost':D('1000.00'),'before':D('1250.00'),'net':D('1125.00'),'tax':D('225.00'),'gross':D('1350.00'),'profit':D('125.00'),'margin_pct':D('11.11')}
    assert [a for _,a in est.payments]==[D('405.00'),D('540.00'),D('405.00')]

@pytest.mark.parametrize('bad',[{'quantity':-1},{'quantity':'NaN'},{'material_unit_cost':''},{'labor_unit_cost':'abc'},{'description':''},{'quantity':True}])
def test_invalid(bad):
    p,i,s=reference();i.update(bad)
    with pytest.raises(ValidationError,match='BOQ row 2'):validate(p,[(2,i)],s)

def test_duplicate():
    p,i,s=reference()
    with pytest.raises(ValidationError,match='duplicate'):validate(p,[(2,i),(3,i)],s)

def test_stage_validation():
    p,i,s=reference();s[0][1]['share']=10
    with pytest.raises(ValidationError,match='100%'):validate(p,[(2,i)],s)

def test_rounding():
    p,i,s=reference(markup_pct=0,discount_pct=0,tax_pct=0);i.update(quantity=1,material_unit_cost='100.01',labor_unit_cost=0,other_unit_cost=0)
    est=validate(p,[(2,i)],s)
    assert est.totals['gross']==D('100.01')
    assert sum(a for _,a in est.payments)==D('100.01')

def test_zero_margin():
    p,i,s=reference(discount_pct=100);est=validate(p,[(2,i)],s);assert est.totals['margin_pct'] is None

@pytest.mark.parametrize('lang,cur',[('EN','USD'),('PL','PLN'),('EN','EUR')])
def test_workbook_roundtrip(tmp_path,lang,cur):
    a=demo(lang,cur); path=tmp_path/'estimate.xlsx';export_workbook(a,path);b=read_workbook(path)
    assert a.totals==b.totals and a.project==b.project
    w=load_workbook(path);assert w['BOQ']['K6'].data_type=='f';assert 'BOQ' in w['Proposal']['F24'].value or w['Proposal']['F24'].value is None;w['BOQ']['E6']=2;w.save(path);w.close();assert read_workbook(path).totals['gross']!=a.totals['gross']

def test_import_equivalence(tmp_path):
    p,i,s=reference();csv_path=tmp_path/'boq.csv';x=tmp_path/'boq.xlsx'
    with csv_path.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=KEYS);w.writeheader();w.writerow(i)
    w=Workbook();w.active.append(KEYS);w.active.append(list(i.values()));w.save(x)
    assert validate(p,import_boq(csv_path),s).totals==validate(p,import_boq(x),s).totals
    original=csv_path.read_bytes();template=tmp_path/'template.xlsx';export_workbook(demo(),template);new=tmp_path/'import.xlsx';assert main(['import-boq',str(csv_path),'--template',str(template),'--output',str(new)])==0;assert csv_path.read_bytes()==original and len(read_workbook(new).items)==1
    assert main(['import-boq',str(csv_path),'--template',str(template),'--output',str(template)])==2

def test_formula_input_rejected(tmp_path):
    p=tmp_path/'estimate.xlsx';export_workbook(demo(),p);w=load_workbook(p);w['BOQ']['E6']='=1+1';w.save(p);w.close()
    with pytest.raises(ValidationError,match='formula'):read_workbook(p)

@pytest.mark.parametrize('lang,currency',[('PL','PLN'),('EN','EUR')])
def test_pdf_separation(tmp_path,lang,currency):
    est=demo(lang,currency);public=tmp_path/'proposal.pdf';private=tmp_path/'internal.pdf';generate(est,public);generate(est,private,True)
    p=PdfReader(public);q=PdfReader(private);assert 3<=len(p.pages)<=5
    a=' '.join(page.extract_text() for page in p.pages);b=' '.join(page.extract_text() for page in q.pages)
    banned=['Direct cost','Markup','Margin','Profit','Koszt własny','Narzut','Marża','Zysk kalkulacyjny']
    assert all(term not in a for term in banned);assert ('Marża' if lang=='PL' else 'Margin') in b
    assert currency in a and currency in b
    assert ('Wyłączenia' if lang=='PL' else 'Exclusions') in a
    assert all(x.item_id in a for x in est.items)

def test_long_pdf(tmp_path):
    p=demo().project;records=[(r,dict(zip(KEYS,[f'ITEM-{r:03}','Finishes','Synthetic item','m²',1,5,5,0]))) for r in range(1,81)];stages=[(1,dict(name='Final',due='2027-02-01',share=100))];est=validate(p,records,stages);path=tmp_path/'long.pdf';generate(est,path);a=' '.join(page.extract_text() for page in PdfReader(path).pages);assert all(f'ITEM-{r:03}' in a for r in range(1,81))

def test_excel_text_is_literal(tmp_path):
    p,i,s=reference();i['description']='=1+1';est=validate(p,[(1,i)],s);x=tmp_path/'safe.xlsx';export_workbook(est,x);w=load_workbook(x);assert w['BOQ']['C6'].data_type=='s';assert w['BOQ']['C6'].value=='=1+1';w.close()
