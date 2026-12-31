from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date
import re

D = Decimal
CENT = D('0.01')
ZERO = D(0)
KEYS = ('item_id','category','description','unit','quantity','material_unit_cost','labor_unit_cost','other_unit_cost')
PROJECT_KEYS = ('estimate_id','revision','language','currency','date','contractor','contractor_address','client','project_name','location','valid_until','markup_pct','discount_pct','tax_pct','scope','exclusions','terms','brand_color')

class ValidationError(ValueError):
    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__('\n'.join(self.errors))

def money(x): return x.quantize(CENT, rounding=ROUND_HALF_UP)
def number(x, where, errors, lo=ZERO, hi=D('1000000000'), places=4):
    try:
        if isinstance(x, bool) or x is None or str(x).strip() == '': raise ValueError()
        v = D(str(x).strip())
        if not v.is_finite() or not lo <= v <= hi or v != v.quantize(D(1).scaleb(-places)): raise ValueError()
        return v
    except (InvalidOperation, ValueError):
        errors.append(f'{where}: invalid number ({lo}–{hi}; max {places} decimals)')
        return ZERO

def string(x,where,errors,limit=250):
    if x is None or not str(x).strip():
        errors.append(f'{where}: required'); return ''
    s=str(x).strip()
    if len(s)>limit or any(ord(c)<32 and c not in '\n\t' for c in s): errors.append(f'{where}: invalid text (max {limit} chars)')
    return s

@dataclass(frozen=True)
class Item:
    item_id:str; category:str; description:str; unit:str; quantity:D; material_unit_cost:D; labor_unit_cost:D; other_unit_cost:D
@dataclass(frozen=True)
class Stage:
    name:str; due:str; share:D
@dataclass(frozen=True)
class Line:
    item:Item; cost:D; before:D; net:D; tax:D; gross:D
    @property
    def profit(self): return self.net-self.cost

@dataclass(frozen=True)
class Estimate:
    project:dict; items:tuple[Item,...]; stages:tuple[Stage,...]
    @property
    def lines(self):
        p=self.project; m=p['markup_pct']/100; r=p['discount_pct']/100; t=p['tax_pct']/100
        result=[]
        for item in self.items:
            cost=money(item.quantity*(item.material_unit_cost+item.labor_unit_cost+item.other_unit_cost))
            before=money(cost*(1+m)); net=money(before*(1-r)); tax=money(net*t)
            result.append(Line(item,cost,before,net,tax,net+tax))
        return tuple(result)
    @property
    def totals(self):
        lines=self.lines; v={k:sum((getattr(line,k) for line in lines),ZERO) for k in ('cost','before','net','tax','gross','profit')}
        v['margin_pct']=money(v['profit']/v['net']*100) if v['net'] else None
        return v
    @property
    def payments(self):
        gross=self.totals['gross']; result=[]; sofar=ZERO
        for i,s in enumerate(self.stages):
            amount=gross-sofar if i==len(self.stages)-1 else money(gross*s.share/100)
            result.append((s,amount)); sofar+=amount
        return tuple(result)

def validate(project, records, stages):
    errors=[]; p={}; items=[]; ids=set(); result_stages=[]
    for key in PROJECT_KEYS:
        if key in ('markup_pct','discount_pct','tax_pct'):
            p[key]=number(project.get(key),f'Project.{key}',errors,hi=D(1000) if key=='markup_pct' else D(100),places=2)
        else: p[key]=string(project.get(key),f'Project.{key}',errors,limit=2400 if key in ('scope','exclusions','terms') else 250)
    if not re.fullmatch(r'#[0-9A-Fa-f]{6}',p['brand_color']): errors.append('Project.brand_color: expected hex #RRGGBB')
    if p['language'] not in ('PL','EN'): errors.append('Project.language: PL or EN required')
    if p['currency'] not in ('PLN','EUR','USD'): errors.append('Project.currency: PLN, EUR or USD required')
    for field in ('date','valid_until'):
        try: date.fromisoformat(p[field])
        except ValueError: errors.append(f'Project.{field}: ISO date YYYY-MM-DD required')
    if p['valid_until'] < p['date']: errors.append('Project.valid_until: earlier than date')
    if not records: errors.append('BOQ: at least one item required')
    if len(records)>500: errors.append('BOQ: maximum 500 items')
    for row,raw in records:
        vals={k:string(raw.get(k),f'BOQ row {row}.{k}',errors,limit=400 if k=='description' else 80) for k in KEYS[:4]}
        if vals['item_id'] in ids: errors.append(f'BOQ row {row}.item_id: duplicate {vals["item_id"]}')
        ids.add(vals['item_id'])
        for k in KEYS[4:]: vals[k]=number(raw.get(k),f'BOQ row {row}.{k}',errors,lo=D('0.0001') if k=='quantity' else ZERO)
        items.append(Item(**vals))
    if not stages: errors.append('Schedule: at least one milestone required')
    if len(stages)>30: errors.append('Schedule: maximum 30 milestones')
    for row,raw in stages:
        name=string(raw.get('name'),f'Schedule row {row}.name',errors)
        due=string(raw.get('due'),f'Schedule row {row}.due',errors)
        try: date.fromisoformat(due)
        except ValueError: errors.append(f'Schedule row {row}.due: invalid ISO date')
        share=number(raw.get('share'),f'Schedule row {row}.share',errors,hi=D(100),places=2)
        result_stages.append(Stage(name,due,share))
    if sum((s.share for s in result_stages),ZERO)!=100: errors.append('Schedule.share: total must be exactly 100%')
    if errors: raise ValidationError(errors)
    est=Estimate(p,tuple(items),tuple(result_stages))
    # With many tiny payment shares, sequential rounding can exceed gross.
    if any(v<0 for _,v in est.payments): raise ValidationError(['Schedule.share: rounding creates negative final payment; revise shares'])
    return est
