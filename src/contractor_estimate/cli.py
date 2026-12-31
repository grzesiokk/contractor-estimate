import argparse, csv, re, sys
from pathlib import Path
from .demo import demo
from .domain import KEYS, ValidationError, validate
from .io import import_boq, read_workbook
from .workbook import export_workbook
from .pdf import generate

def output_reports(est,out,logo=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    safe=re.sub(r'[^A-Za-z0-9_-]+','_',est.project['estimate_id']).strip('_')[:70] or 'estimate'
    lang=est.project['language'].lower(); paths=[out/f'{kind}_{safe}_{lang}.pdf' for kind in ('proposal','internal')]
    for path,internal in zip(paths,[False,True]): generate(est,path,internal,logo)
    for path in paths:print(path)

def main(argv=None):
    ap=argparse.ArgumentParser(description='Offline bilingual contractor estimate generator')
    sub=ap.add_subparsers(dest='command',required=True)
    d=sub.add_parser('demo');d.add_argument('--lang',choices=['PL','EN'],default='EN');d.add_argument('--currency',choices=['USD','EUR','PLN'],default='USD');d.add_argument('--out',type=Path,default=Path('output'))
    v=sub.add_parser('validate');v.add_argument('workbook',type=Path)
    r=sub.add_parser('render');r.add_argument('workbook',type=Path);r.add_argument('--out',type=Path,default=Path('output'));r.add_argument('--logo',type=Path)
    i=sub.add_parser('import-boq');i.add_argument('boq',type=Path);i.add_argument('--template',type=Path,required=True);i.add_argument('--output',type=Path,required=True)
    args=ap.parse_args(argv)
    try:
        if args.command=='demo':
            est=demo(args.lang,args.currency); args.out.mkdir(parents=True,exist_ok=True);export_workbook(est,args.out/'estimate.xlsx')
            with (args.out/'boq.csv').open('w',encoding='utf-8',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=KEYS);writer.writeheader();writer.writerows({k:getattr(item,k) for k in KEYS} for item in est.items)
            from openpyxl import Workbook
            raw=Workbook();raw.active.title='BOQ';raw.active.append(KEYS)
            for item in est.items: raw.active.append([float(getattr(item,k)) if k in KEYS[4:] else getattr(item,k) for k in KEYS])
            raw.save(args.out/'boq.xlsx');raw.close()
            output_reports(est,args.out)
        elif args.command=='import-boq':
            if args.output.resolve() in (args.boq.resolve(),args.template.resolve()) or args.output.exists():raise ValidationError(['Output must be a new file, not input or existing file'])
            if args.output.suffix.lower()!='.xlsx':raise ValidationError(['Output must have .xlsx suffix'])
            old=read_workbook(args.template);est=validate(old.project,import_boq(args.boq),[(n,vars(s)) for n,s in enumerate(old.stages,1)]);export_workbook(est,args.output);print(args.output)
        else:
            est=read_workbook(args.workbook);print(f'VALID: {len(est.items)} items | {est.totals["gross"]} {est.project["currency"]}')
            if args.command=='render':output_reports(est,args.out,args.logo)
    except (ValidationError,OSError,UnicodeError,ValueError) as e:
        print(f'ERROR: {e}',file=sys.stderr);return 2
    return 0

if __name__=='__main__':raise SystemExit(main())
