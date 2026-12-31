import csv, zipfile
from datetime import date, datetime
from pathlib import Path
from openpyxl import load_workbook
from .domain import KEYS, PROJECT_KEYS, ValidationError, validate

STAGE_KEYS=('name','due','share')
LIMIT=10_000_000

def check_xlsx(path):
    if path.stat().st_size>LIMIT: raise ValidationError(['XLSX: file too large'])
    try:
        with zipfile.ZipFile(path) as z:
            if sum(x.file_size for x in z.infolist())>50_000_000: raise ValidationError(['XLSX: uncompressed data exceeds limit'])
            if any('vbaProject' in x.filename or 'externalLinks/' in x.filename for x in z.infolist()): raise ValidationError(['XLSX: macros/external links unsupported'])
    except zipfile.BadZipFile as e: raise ValidationError(['Invalid XLSX archive']) from e

def raw(cell,where):
    if cell.data_type in ('f','e'): raise ValidationError([f'{where}: formula/error not permitted in input fields'])
    v=cell.value
    return v.date().isoformat() if isinstance(v,datetime) else v.isoformat() if isinstance(v,date) else v

def rows(ws,keys,start,header,end=None):
    actual=tuple(ws.cell(header,i).value for i in range(1,len(keys)+1))
    if actual!=keys: raise ValidationError([f'{ws.title}: expected columns {", ".join(keys)}'])
    if ws.max_row>510: raise ValidationError([f'{ws.title}: too many rows'])
    out=[]
    for r in range(start,min(ws.max_row,end or ws.max_row)+1):
        values={k:raw(ws.cell(r,i),f'{ws.title} row {r}.{k}') for i,k in enumerate(keys,1)}
        if any(v is not None and str(v).strip() for v in values.values()): out.append((r,values))
    return out

def read_workbook(path):
    path=Path(path); check_xlsx(path)
    try: wb=load_workbook(path,read_only=False,data_only=False,keep_links=False)
    except Exception as e: raise ValidationError(['Cannot open workbook: invalid format']) from e
    try:
        p=wb['Project']; d={}
        for r in range(4,4+len(PROJECT_KEYS)):
            key=raw(p.cell(r,1),f'Project row {r}.key')
            if key not in PROJECT_KEYS or key in d: raise ValidationError([f'Project row {r}: unknown/duplicate key'])
            d[key]=raw(p.cell(r,3),f'Project row {r}.{key}')
        return validate(d,rows(wb['BOQ'],KEYS,6,4),rows(wb['Schedule'],STAGE_KEYS,6,4,35))
    except KeyError as e: raise ValidationError([f'Missing required sheet: {e}']) from e
    finally: wb.close()

def import_boq(path):
    path=Path(path)
    if path.stat().st_size>LIMIT: raise ValidationError(['BOQ import: file too large'])
    if path.suffix.lower()=='.csv':
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if tuple(reader.fieldnames or ())!=KEYS: raise ValidationError(['CSV: expected exact header '+','.join(KEYS)])
            result=[]
            for i,r in enumerate(reader,2):
                if None in r or any(v is None for v in r.values()): raise ValidationError([f'CSV row {i}: incorrect number of columns'])
                if any(str(v).strip() for v in r.values()): result.append((i,r))
                if len(result)>500: raise ValidationError(['BOQ: maximum 500 items'])
            return result
    if path.suffix.lower()=='.xlsx':
        check_xlsx(path)
        try: wb=load_workbook(path,data_only=False,keep_links=False)
        except Exception as e: raise ValidationError(['Cannot open BOQ XLSX']) from e
        try: return rows(wb['BOQ'] if 'BOQ' in wb.sheetnames else wb.active,KEYS,2,1)
        finally: wb.close()
    raise ValidationError(['Only CSV and XLSX supported'])
